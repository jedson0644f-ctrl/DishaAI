"""Personalized multi-factor career matching engine.

Combines:
- Practical 10-skill challenge scores (40%)
- Self-discovery interest profile (35%)
- Discovered hidden talents from interactive labs (15%)
- Problem-solving style & hobbies/curiosity overlap (10%)

Weights automatically rebalance when parts are not completed yet.
"""
import json
import logging

from .assessment_engine import INTEREST_CATEGORIES, SKILLS, features_from, get_snapshot, skill_level
from .career_data import CAREER_INDEX, CAREERS

log = logging.getLogger(__name__)

W_INTEREST, W_SKILL, W_TALENT, W_STYLE = 0.35, 0.40, 0.15, 0.10


def tier_for(score):
    return "Strong match" if score >= 72 else "Good match" if score >= 56 else "Worth exploring"


def _clamp(x):
    return max(0.0, min(1.0, x))


def _weighted(weights, values):
    total = sum(weights.values())
    return sum(w * values.get(k, 0) for k, w in weights.items()) / total if total else 0


class BaseRecommender:
    name = "base"

    def recommend(self, features):
        raise NotImplementedError


class RuleBasedRecommender(BaseRecommender):
    name = "disha-matcher-v2"

    def recommend(self, features):
        interests = features.get("interests") or {}
        skills = features.get("skills") or {}
        talents = set(features.get("talents") or [])
        problem_style = features.get("problem_style") or ""
        hobbies = " ".join(features.get("hobbies") or []).lower()
        subjects = " ".join(features.get("subjects") or []).lower()
        personal_text = f"{hobbies} {subjects}"

        i_abs = {k: v / 100 for k, v in interests.items()}
        mean = sum(i_abs.values()) / len(i_abs) if i_abs else 0
        i_adj = {k: _clamp(0.6 * v + 0.4 * (0.5 + (v - mean) * 1.5)) for k, v in i_abs.items()}
        s_frac = {k: v / 100 for k, v in skills.items()}

        ranked = []
        for career in CAREERS:
            parts = []
            if interests:
                parts.append((W_INTEREST, _weighted(career["interests"], i_adj)))
            if skills:
                parts.append((W_SKILL, _weighted(career["skills"], s_frac)))
            if talents:
                overlap_t = len(talents & set(career.get("talents", [])))
                parts.append((W_TALENT, min(1.0, overlap_t / 2)))
            if problem_style or personal_text.strip():
                style_hit = 1.0 if problem_style in career.get("styles", []) else 0.35
                # check subtle keyword affinity with hobbies/curiosity
                kw_pool = f"{career['category']} {career['name']} {career['summary']}".lower().split()
                kw_hits = sum(1 for w in kw_pool if len(w) > 4 and w in personal_text)
                hobby_hit = min(1.0, 0.3 + kw_hits * 0.25) if personal_text.strip() else 0.5
                parts.append((W_STYLE, 0.65 * style_hit + 0.35 * hobby_hit))

            if not parts:
                continue

            raw = sum(w * v for w, v in parts) / sum(w for w, _ in parts)
            score = round(raw * 100)
            reasons = self._reasons(career, interests, skills, talents, problem_style)
            growth = self._growth(career, skills)
            ranked.append({
                "key": career["key"],
                "name": career["name"],
                "category": career["category"],
                "icon": career["icon"],
                "summary": career["summary"],
                "tagline": career["tagline"],
                "pathway": False,
                "score": score,
                "tier": tier_for(score),
                "reasons": reasons,
                "growth": growth,
                "unexpected": self._is_unexpected(career, personal_text),
            })

        ranked.sort(key=lambda r: -r["score"])
        return ranked

    @staticmethod
    def _is_unexpected(career, personal_text):
        if not personal_text.strip():
            return False
        cat_words = [w for w in career["category"].lower().split() if len(w) > 3]
        return not any(w in personal_text for w in cat_words)

    @staticmethod
    def _reasons(career, interests, skills, talents, problem_style):
        reasons = []
        if skills:
            top_sk = sorted(career["skills"].items(), key=lambda kv: -(kv[1] * skills.get(kv[0], 0)))[:2]
            for sk, _w in top_sk:
                pct = skills.get(sk)
                if pct is not None and pct >= 55 and sk in SKILLS:
                    reasons.append(
                        f"Your proved {SKILLS[sk]['label'].lower()} ({pct}%, {skill_level(pct).lower()}) directly powers this role."
                    )
        matched_talents = [t for t in career.get("talents", []) if t in talents]
        if matched_talents:
            reasons.append(
                f"Your Hidden Talent Lab surfaced '{matched_talents[0]}'—a natural advantage here."
            )
        if interests:
            top_in = sorted(career["interests"].items(), key=lambda kv: -(kv[1] * interests.get(kv[0], 0)))[:2]
            for cat, _w in top_in:
                pct = interests.get(cat, 0)
                if pct >= 55 and cat in INTEREST_CATEGORIES:
                    reasons.append(
                        f"Matches your {INTEREST_CATEGORIES[cat]['label'].lower()} interest ({pct}%)."
                    )
        if problem_style and problem_style in career.get("styles", []):
            reasons.append(f"Fits your '{problem_style}' problem-solving style.")

        if not reasons:
            reasons.append("A strong discovery option aligned with your overall curiosity profile.")
        if not skills:
            reasons.append("Complete the practical skill challenges to sharpen this match.")
        if not talents:
            reasons.append("Try the Hidden Talent Lab to uncover extra natural strengths for this path.")
        return reasons[:4]

    @staticmethod
    def _growth(career, skills):
        out = []
        for sk, w in sorted(career["skills"].items(), key=lambda kv: -kv[1]):
            if w >= 2 and skills and sk in skills and skills.get(sk, 0) < 60:
                out.append(f"Develop {SKILLS[sk]['label'].lower()} ({skills[sk]}% -> 75%+).")
        return out[:2]


class MLRecommender(BaseRecommender):
    """Placeholder hook for plugging in a trained scikit-learn/PyTorch model later."""
    name = "ml-placeholder"

    def recommend(self, features):
        raise NotImplementedError("No trained model is installed yet.")


def get_recommender(kind="rules"):
    if kind == "ml":
        try:
            rec = MLRecommender()
            rec.recommend({})
            return rec
        except NotImplementedError:
            log.warning("ML recommender requested but no model installed; falling back to rule engine.")
    return RuleBasedRecommender()


def rank_all(features, kind="rules"):
    return get_recommender(kind).recommend(features)


def pick_top(ranked, max_careers=8, per_category=2):
    """Select a diverse shortlist across different domains so students discover new possibilities."""
    picks, counts = [], {}
    for r in ranked:
        cat = r["category"]
        if len(picks) < max_careers and counts.get(cat, 0) < per_category:
            picks.append(r)
            counts[cat] = counts.get(cat, 0) + 1
    return picks


def category_overview(ranked):
    """Top fit score in each major domain for the dashboard radar/bar chart."""
    groups = {}
    for r in ranked:
        groups.setdefault(r["category"], []).append(r["score"])
    scored = {cat: max(v) for cat, v in groups.items()}
    # Return top 8 categories sorted descending so the chart stays crisp and readable
    return dict(sorted(scored.items(), key=lambda kv: -kv[1])[:8])


def generate_and_store(db, user_id, kind="rules"):
    snap = get_snapshot(db, user_id)
    if not snap["interests"] and not snap["skills"] and not snap["talents"]:
        return []
    picks = pick_top(rank_all(features_from(snap), kind))
    db.execute("DELETE FROM career_recommendations WHERE user_id = ?", (user_id,))
    for i, r in enumerate(picks, 1):
        db.execute(
            """INSERT INTO career_recommendations (user_id, career_key, category, match_score, reasons_json, rank_order)
               VALUES (?,?,?,?,?,?)""",
            (
                user_id,
                r["key"],
                r["category"],
                r["score"],
                json.dumps({
                    "reasons": r["reasons"],
                    "growth": r["growth"],
                    "tier": r["tier"],
                    "unexpected": r.get("unexpected", False),
                }),
                i,
            ),
        )
    db.commit()
    return picks


def load_recommendations(db, user_id):
    rows = db.execute("SELECT * FROM career_recommendations WHERE user_id = ? ORDER BY rank_order", (user_id,)).fetchall()
    out = []
    for row in rows:
        career = CAREER_INDEX.get(row["career_key"])
        if not career:
            continue
        extra = json.loads(row["reasons_json"] or "{}")
        out.append({
            "key": career["key"],
            "name": career["name"],
            "category": career["category"],
            "icon": career["icon"],
            "summary": career["summary"],
            "tagline": career["tagline"],
            "pathway": False,
            "score": round(row["match_score"]),
            "tier": extra.get("tier", tier_for(row["match_score"])),
            "reasons": extra.get("reasons", []),
            "growth": extra.get("growth", []),
            "unexpected": extra.get("unexpected", False),
        })
    return out
