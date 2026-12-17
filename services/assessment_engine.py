"""Self-discovery & 10-skill practical assessment engine.

Evaluates:
1. Discover Yourself: Interests, hobbies, natural abilities, personality preferences, problem-solving style.
2. Skill Assessment & Prove Your Skills: All 10 core skills across practical challenges:
   Creativity, Logical thinking, Communication, Leadership, Problem-solving,
   Technical abilities, Analytical thinking, Business thinking, Artistic abilities, Practical skills.
"""
import json
import re

INTEREST_CATEGORIES = {
    "technical": {
        "label": "Technical",
        "icon": "bi-cpu",
        "color": "#2563EB",
        "blurb": "You enjoy computers, digital tools, apps, and understanding how systems work.",
    },
    "creative": {
        "label": "Creative",
        "icon": "bi-palette",
        "color": "#7C3AED",
        "blurb": "You enjoy imagination, visual design, storytelling, music, and original ideas.",
    },
    "analytical": {
        "label": "Analytical",
        "icon": "bi-graph-up-arrow",
        "color": "#0D9488",
        "blurb": "You enjoy puzzles, patterns, data, and uncovering the real reason behind things.",
    },
    "communication": {
        "label": "Communication",
        "icon": "bi-chat-dots",
        "color": "#EA580C",
        "blurb": "You enjoy explaining ideas, speaking, writing, listening, and connecting with people.",
    },
    "business": {
        "label": "Business",
        "icon": "bi-briefcase",
        "color": "#D97706",
        "blurb": "You enjoy organizing, planning ventures, understanding value, and leading teams.",
    },
    "scientific": {
        "label": "Scientific",
        "icon": "bi-binoculars",
        "color": "#16A34A",
        "blurb": "You enjoy experiments, nature, health, and discovering how the world operates.",
    },
    "practical": {
        "label": "Practical & Hands-on",
        "icon": "bi-tools",
        "color": "#DC2626",
        "blurb": "You learn best by building, repairing, prototyping, and working in the real world.",
    },
}

SKILLS = {
    "creativity":      {"label": "Creativity",          "icon": "bi-lightbulb"},
    "logical":         {"label": "Logical thinking",    "icon": "bi-diagram-3"},
    "communication":   {"label": "Communication",       "icon": "bi-chat-quote"},
    "leadership":      {"label": "Leadership",          "icon": "bi-people"},
    "problem_solving": {"label": "Problem-solving",     "icon": "bi-bullseye"},
    "technical":       {"label": "Technical abilities", "icon": "bi-code-slash"},
    "analytical":      {"label": "Analytical thinking", "icon": "bi-bar-chart"},
    "business":        {"label": "Business thinking",   "icon": "bi-cash-coin"},
    "artistic":        {"label": "Artistic abilities",  "icon": "bi-brush"},
    "practical":       {"label": "Practical skills",    "icon": "bi-wrench-adjustable"},
}

SKILL_TIPS = {
    "creativity": "Carry a small notebook and sketch or write 5 fresh ideas daily for an everyday annoyance.",
    "logical": "Solve one pattern puzzle, chess tactic, or step-by-step deduction riddle for 10 minutes a day.",
    "communication": "Read a short story or article and explain its core idea to a friend in 3 clear sentences.",
    "leadership": "Volunteer to coordinate one small group activity—assign roles clearly and support teammates.",
    "problem_solving": "Before jumping to fix a problem, list 2 possible root causes and test the simplest one first.",
    "technical": "Build a tiny automation, circuit simulation, or beginner Python script to see logic come alive.",
    "analytical": "Compare two real choices using a quick pros-cons table with actual numbers or evidence.",
    "business": "Pick any local stall or app and map out: who pays, what it costs, and why customers return.",
    "artistic": "Observe posters, apps, or photos you admire and ask why their colors, spacing, and balance work.",
    "practical": "Learn one hands-on skill this month—safe household repairs, cooking, gardening, or prototyping.",
}

HOBBY_OPTIONS = [
    "Coding & building apps",
    "Drawing, sketching & design",
    "Photography & video editing",
    "Writing stories or journals",
    "Solving puzzles & strategy games",
    "Fixing gadgets or building models",
    "Organizing events & leading clubs",
    "Gardening, nature & animals",
    "Sports, fitness & outdoor games",
    "Public speaking & debating",
    "Cooking, baking or crafting",
    "Exploring business & money ideas",
]

CURIOSITY_AREAS = [
    "Technology & AI",
    "Design, Art & Media",
    "Numbers, Logic & Data",
    "Science, Health & Nature",
    "Speaking, Writing & Teaching",
    "Business, Markets & Leadership",
    "Building, Machines & Hands-on Craft",
    "Sports, Service & Society",
]

STAGE_OPTIONS = [
    "School Student (Grades 8-10)",
    "High School / Pre-University",
    "College / Undergraduate",
    "Self-Learner / Exploring Options",
]

# Legacy alias kept so any imported reference still works cleanly
SUBJECTS = CURIOSITY_AREAS
CLASS_OPTIONS = STAGE_OPTIONS

PERSONALITY_AXES = [
    {
        "key": "work_energy",
        "prompt": "When starting a new project, where do you feel most energized?",
        "options": [
            ("solo", "Working quietly on my own deep focus"),
            ("balanced", "A mix of solo focus and bouncing ideas with a friend"),
            ("team", "Working actively inside a lively team"),
        ],
    },
    {
        "key": "approach",
        "prompt": "How do you naturally organize your work?",
        "options": [
            ("structured", "Clear checklist, steps, and timeline before starting"),
            ("adaptive", "Rough plan first, adjusting as I learn"),
            ("spontaneous", "Jump in, experiment, and shape the plan along the way"),
        ],
    },
    {
        "key": "focus",
        "prompt": "What excites you more in an activity?",
        "options": [
            ("vision", "Imagining the big picture and new possibilities"),
            ("craft", "Crafting the fine details until everything works smoothly"),
            ("impact", "Seeing real people benefit from what was made"),
        ],
    },
    {
        "key": "decision",
        "prompt": "When making an important choice, what do you trust first?",
        "options": [
            ("logic", "Facts, patterns, and logical reasoning"),
            ("intuition", "Gut instinct, creativity, and what feels right"),
            ("people", "How it affects people and team harmony"),
        ],
    },
]

PROBLEM_SOLVING_STYLES = {
    "Analytical & Logical": {
        "icon": "bi-cpu",
        "blurb": "You break complex situations into clear rules, causes, and testable facts.",
        "options": ["Step-by-step root cause", "Compare data & facts"],
    },
    "Creative Explorer": {
        "icon": "bi-stars",
        "blurb": "You look beyond obvious answers to invent fresh angles, visuals, and concepts.",
        "options": ["Brainstorm wild alternatives", "Sketch or reframe visually"],
    },
    "Experimental Builder": {
        "icon": "bi-hammer",
        "blurb": "You learn fastest by prototyping, testing with your hands, and iterating quickly.",
        "options": ["Build a quick rough model", "Test and tweak immediately"],
    },
    "People-First Collaborator": {
        "icon": "bi-people",
        "blurb": "You listen deeply, align different viewpoints, and solve problems through communication.",
        "options": ["Talk to people affected", "Bring teammates together"],
    },
    "Action-Oriented Leader": {
        "icon": "bi-flag",
        "blurb": "You organize resources, prioritize under pressure, and drive ideas into reality.",
        "options": ["Prioritize & delegate roles", "Turn constraints into a plan"],
    },
}

LIKERT = [
    (1, "Not at all"),
    (2, "A little"),
    (3, "Somewhat"),
    (4, "Quite a lot"),
    (5, "Very much"),
]


# ---------------------------------------------------------------- interests
def score_interests(questions, answers):
    """questions: rows with id/category. answers: {question_id: 1..5}. Returns {category: 0..100}."""
    totals = {c: [0, 0] for c in INTEREST_CATEGORIES}
    for q in questions:
        cat = q["category"]
        if cat in totals:
            totals[cat][0] += answers[q["id"]]
            totals[cat][1] += 1
    scores = {}
    for cat, (total, count) in totals.items():
        mean = total / count if count else 1
        scores[cat] = round((mean - 1) / 4 * 100)
    return scores


def interest_level(pct):
    return "High" if pct >= 70 else "Medium" if pct >= 45 else "Low"


def skill_level(pct):
    return "Strong" if pct >= 75 else "Developing" if pct >= 45 else "Emerging"


def top_interests(scores, n=3):
    return sorted(scores.items(), key=lambda kv: -kv[1])[:n]


def infer_problem_solving_style(selected_style, personality, interests):
    """Validate explicit problem-solving style or infer one from personality + interests."""
    if selected_style in PROBLEM_SOLVING_STYLES:
        return selected_style
    decision = (personality or {}).get("decision")
    focus = (personality or {}).get("focus")
    if decision == "people":
        return "People-First Collaborator"
    if focus == "vision" or (interests or {}).get("creative", 0) >= 75:
        return "Creative Explorer"
    if (interests or {}).get("practical", 0) >= 70:
        return "Experimental Builder"
    if (interests or {}).get("business", 0) >= 70:
        return "Action-Oriented Leader"
    return "Analytical & Logical"


# --------------------------------------------------------------- challenges
_BULLET = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s*")


def parse_ideas(text):
    """Split free text into distinct ideas (one per line or separated by ;)."""
    seen, ideas = set(), []
    for raw in re.split(r"[\n;]+", text or ""):
        item = _BULLET.sub("", raw).strip()
        key = item.lower()
        if len(item) >= 4 and any(ch.isalpha() for ch in item) and key not in seen:
            seen.add(key)
            ideas.append(item[:140])
    return ideas[:10]


def _score_written_communication(ch, answer):
    """Rubric evaluator for practical communication/leadership writing tasks."""
    text = (answer or "").strip()
    words = re.findall(r"[A-Za-z0-9\u0C00-\u0C7F]+", text)
    n_words = len(words)
    lower = text.lower()

    if n_words < 6:
        return {
            "score": 0.2 if n_words > 0 else 0.0,
            "is_correct": False,
            "feedback": "Your response is very brief. Aim for 20-50 clear words stating the situation, empathy/respect, and a concrete next step.",
        }

    # Rubric checks: length/completeness + respectful/collaborative tone + actionable solution
    pts = 0.0
    strengths_hit = []
    if n_words >= 15:
        pts += 0.35
        strengths_hit.append("clear detail")
    elif n_words >= 8:
        pts += 0.2

    empathy_words = ("understand", "appreciate", "please", "thank", "sorry", "team", "help", "together", "listen", "sorry", "respect", "feel")
    if any(w in lower for w in empathy_words):
        pts += 0.35
        strengths_hit.append("constructive & respectful tone")

    action_words = ("can", "will", "let's", "suggest", "plan", "step", "schedule", "check", "solve", "share", "option", "meet", "by ")
    if any(w in lower for w in action_words):
        pts += 0.30
        strengths_hit.append("actionable next step")

    score = min(1.0, round(pts, 2))
    if score >= 0.75:
        fb = f"Strong practical response! You showed {', '.join(strengths_hit)}."
    else:
        missing = []
        if "constructive & respectful tone" not in strengths_hit:
            missing.append("acknowledging the other person's point of view")
        if "actionable next step" not in strengths_hit:
            missing.append("proposing one clear next step")
        if n_words < 15:
            missing.append("adding a bit more context")
        fb = f"Good start ({round(score * 100)}%). Improve by {' and '.join(missing) or 'adding clearer structure'}."
    return {"score": score, "is_correct": score >= 0.65, "feedback": fb}


def _score_numeric(ch, answer):
    """Evaluate open numeric practical problems (allows Rs., %, commas)."""
    cleaned = re.sub(r"[^0-9.\-]", "", str(answer or ""))
    if not cleaned:
        return {"score": 0.0, "is_correct": False, "feedback": ch["explanation"]}
    try:
        val = float(cleaned)
        target = float(ch["correct_index"])  # stored in correct_index for numeric challenges
        ok = abs(val - target) <= max(0.5, abs(target) * 0.02)
        return {"score": 1.0 if ok else 0.0, "is_correct": ok, "feedback": ch["explanation"]}
    except (TypeError, ValueError):
        return {"score": 0.0, "is_correct": False, "feedback": ch["explanation"]}


def score_challenge(ch, answer):
    """Return {'score': 0..1, 'is_correct': bool, 'feedback': str} for one challenge row."""
    ctype = ch["challenge_type"]
    if ctype == "ideas":
        ideas = parse_ideas(answer)
        n = len(ideas)
        multi_word = sum(1 for item in ideas if len(item.split()) >= 3)
        base = min(n, 4) / 4 * 0.8
        depth_bonus = 0.2 if multi_word >= 2 else (0.1 if multi_word == 1 else 0.0)
        score = round(min(1.0, base + depth_bonus), 2) if n > 0 else 0.0
        if n == 0:
            feedback = "No ideas were written yet. Even 2 rough, specific ideas are a great start."
        elif n < 3:
            feedback = f"You shared {n} idea{'s' if n != 1 else ''}. Push for 4+ varied ideas with short explanations for full marks."
        else:
            feedback = f"Great divergent thinking! You generated {n} distinct ideas ({multi_word} well-explained)."
        return {"score": score, "is_correct": score >= 0.65, "feedback": feedback}

    if ctype == "written":
        return _score_written_communication(ch, answer)

    if ctype == "numeric":
        return _score_numeric(ch, answer)

    try:
        picked = int(answer)
    except (TypeError, ValueError):
        picked = -1
    ok = picked == ch["correct_index"]
    return {"score": 1.0 if ok else 0.0, "is_correct": ok, "feedback": ch["explanation"]}


def summarize_skills(challenges, results):
    """challenges: rows; results: {challenge_id: row}. Returns ordered {skill: {...}} or None."""
    if not results:
        return None
    buckets = {}
    for ch in challenges:
        res = results.get(ch["id"])
        if res is None:
            continue
        sk = ch["skill_type"]
        if sk not in SKILLS:
            continue
        b = buckets.setdefault(sk, {"scores": [], "right": 0, "demonstrated": []})
        b["scores"].append(res["score"])
        b["right"] += 1 if res["is_correct"] else 0
        if res["score"] >= 0.6 and ch["skills_demonstrated"]:
            b["demonstrated"].append(ch["skills_demonstrated"])
    out = {}
    for skill in SKILLS:
        if skill not in buckets:
            continue
        b = buckets[skill]
        pct = round(sum(b["scores"]) / len(b["scores"]) * 100)
        out[skill] = {
            "key": skill,
            "label": SKILLS[skill]["label"],
            "icon": SKILLS[skill]["icon"],
            "score": pct,
            "level": skill_level(pct),
            "right": b["right"],
            "total": len(b["scores"]),
            "demonstrated": b["demonstrated"],
        }
    return out or None


def strengths_and_growth(interests, skills, talents=None):
    strengths, growth = [], []
    if skills:
        for k, v in sorted(skills.items(), key=lambda kv: -kv[1]["score"]):
            if v["score"] >= 70 and len(strengths) < 4:
                strengths.append({"title": v["label"], "detail": f"Proved {v['level'].lower()} performance ({v['score']}%) in practical tasks."})
        for k, v in sorted(skills.items(), key=lambda kv: kv[1]["score"]):
            if v["score"] < 65 and len(growth) < 4:
                growth.append({"title": v["label"], "detail": SKILL_TIPS.get(k, "Practice with short weekly challenges.")})
    if talents:
        for t in talents[:2]:
            if len(strengths) < 6:
                strengths.append({"title": f"Hidden talent: {t['title']}", "detail": t["evidence"]})
    if interests:
        for k, v in top_interests(interests, 2):
            if v >= 60 and len(strengths) < 6:
                strengths.append({
                    "title": f"{INTEREST_CATEGORIES[k]['label']} interest",
                    "detail": f"{v}% — {INTEREST_CATEGORIES[k]['blurb']}",
                })
    return strengths, growth


# ----------------------------------------------------------------- snapshot
def get_snapshot(db, user_id):
    """Collect everything known about a student into one structured dict."""
    profile = db.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user_id,)).fetchone()
    latest = db.execute(
        "SELECT * FROM assessment_results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    interests = json.loads(latest["scores_json"]) if latest else None

    challenges = db.execute("SELECT * FROM skill_challenges ORDER BY position").fetchall()
    rows = db.execute("SELECT * FROM challenge_results WHERE user_id = ?", (user_id,)).fetchall()
    results = {r["challenge_id"]: r for r in rows}
    skills = summarize_skills(challenges, results)

    from services.talent_engine import summarize_talents
    talent_rows = db.execute("SELECT * FROM talent_results WHERE user_id = ? ORDER BY id", (user_id,)).fetchall()
    talents = summarize_talents(talent_rows)

    subjects = [s for s in (profile["favourite_subjects"] if profile else "").split("|") if s]
    hobbies = [h for h in (profile["hobbies"] if profile else "").split("|") if h]
    personality = {}
    if profile and profile["personality_json"]:
        try:
            personality = json.loads(profile["personality_json"])
        except (TypeError, ValueError):
            personality = {}
    problem_style = profile["problem_solving_style"] if profile else ""
    preferred_lang = (profile["preferred_language"] if profile else "en") or "en"

    saved_rows = db.execute("SELECT career_key FROM saved_careers WHERE user_id = ? ORDER BY created_at DESC", (user_id,)).fetchall()
    saved_keys = [r["career_key"] for r in saved_rows]

    return {
        "profile": profile,
        "interests": interests,
        "skills": skills,
        "talents": talents,
        "subjects": subjects,
        "hobbies": hobbies,
        "personality": personality,
        "problem_style": problem_style,
        "preferred_lang": preferred_lang,
        "saved_keys": saved_keys,
        "assessment": latest,
        "challenges": challenges,
        "results": results,
    }


def features_from(snapshot):
    """Feature dictionary consumed by the recommendation engine."""
    return {
        "interests": snapshot["interests"] or {},
        "skills": {k: v["score"] for k, v in (snapshot["skills"] or {}).items()},
        "subjects": snapshot["subjects"],
        "hobbies": snapshot.get("hobbies") or [],
        "talents": [t["badge"] for t in (snapshot.get("talents") or {}).get("discovered", [])],
        "problem_style": snapshot.get("problem_style") or "",
    }
