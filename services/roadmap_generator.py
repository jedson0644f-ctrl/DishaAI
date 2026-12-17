"""Personal Development Roadmap & Career Exploration Roadmap builder."""
from .assessment_engine import INTEREST_CATEGORIES, SKILL_TIPS, SKILLS, skill_level, top_interests
from .career_data import CAREER_INDEX


def build_roadmap(career, skills, talents=None):
    """Build a career-specific opportunity blueprint + actionable step-by-step roadmap."""
    focus = []
    for sk, weight in sorted(career["skills"].items(), key=lambda kv: -kv[1]):
        if sk not in SKILLS:
            continue
        if weight >= 1.5:
            score = skills[sk]["score"] if skills and sk in skills else None
            focus.append({
                "key": sk,
                "label": SKILLS[sk]["label"],
                "icon": SKILLS[sk]["icon"],
                "score": score,
                "level": skill_level(score) if score is not None else None,
            })

    steps = [
        {
            "id": "explore-1",
            "phase": "Explore the Field",
            "text": f"Learn what a {career['name']} actually does day-to-day: {career['what_they_do'][0]}",
        },
        {
            "id": "explore-2",
            "phase": "Explore the Field",
            "text": f"Check out a free beginner resource: {career['learning_resources'][0]}.",
        },
        {
            "id": "explore-3",
            "phase": "Explore the Field",
            "text": "Talk to or follow 1 real practitioner in this field and note 3 surprises about their daily work.",
        },
    ]

    added = 0
    for f in focus:
        if added < 3 and (f["score"] is None or f["score"] < 70):
            steps.append({
                "id": f"skill-{f['key']}",
                "phase": "Build Core Abilities",
                "text": f"Strengthen {f['label'].lower()}: {SKILL_TIPS[f['key']]}",
            })
            added += 1

    for i, project in enumerate(career["projects"], 1):
        steps.append({
            "id": f"build-{i}",
            "phase": "Prove Your Skills",
            "text": f"Complete mini-project #{i}: {project}.",
        })

    steps.append({
        "id": "opp-1",
        "phase": "Unlock Opportunities",
        "text": f"Research starter entry & certification path: {career['certifications'][0]}.",
    })
    steps.append({
        "id": "opp-2",
        "phase": "Unlock Opportunities",
        "text": f"Explore early hands-on exposure: {career['internships'][0]}.",
    })

    discovered_badges = {t["badge"] for t in (talents or {}).get("discovered", [])}
    matched_talents = [t for t in career.get("talents", []) if t in discovered_badges]

    return {
        "key": career["key"],
        "name": career["name"],
        "category": career["category"],
        "icon": career["icon"],
        "summary": career["summary"],
        "tagline": career["tagline"],
        "what_they_do": career["what_they_do"],
        "required_abilities": career["required_abilities"],
        "skills_to_learn": career["skills_to_learn"],
        "how_to_enter": career["how_to_enter"],
        "learning_resources": career["learning_resources"],
        "certifications": career["certifications"],
        "internships": career["internships"],
        "job_opportunities": career["job_opportunities"],
        "entrepreneurship": career["entrepreneurship"],
        "future_growth": career["future_growth"],
        "projects": career["projects"],
        "focus_skills": focus,
        "matched_talents": matched_talents,
        "steps": steps,
    }


def build_personal_roadmap(snapshot, recs):
    """Generate a personalized Personal Development Roadmap based on student's abilities, talents, and top matches."""
    interests = snapshot.get("interests") or {}
    skills = snapshot.get("skills") or {}
    talents = (snapshot.get("talents") or {}).get("discovered", [])
    hobbies = snapshot.get("hobbies") or []
    problem_style = snapshot.get("problem_style") or "Curious Explorer"

    steps = []

    # Phase 1: Self-Discovery & Strengths
    if interests:
        top_cat = top_interests(interests, 1)[0][0]
        cat_label = INTEREST_CATEGORIES[top_cat]["label"]
        steps.append({
            "id": "pd-discover-1",
            "phase": "1. Harness Your Natural Strengths",
            "text": f"Double down on your top {cat_label} interest ({interests[top_cat]}%): spend 30 minutes twice a week exploring a real-world problem in this space.",
        })
    else:
        steps.append({
            "id": "pd-discover-1",
            "phase": "1. Harness Your Natural Strengths",
            "text": "Complete the 'Discover Yourself' profile so your roadmap maps directly to your interests and hobbies.",
        })

    if talents:
        top_t = talents[0]
        steps.append({
            "id": "pd-discover-2",
            "phase": "1. Harness Your Natural Strengths",
            "text": f"Put your '{top_t['title']}' hidden talent to work on a real team or community project this week.",
        })
    else:
        steps.append({
            "id": "pd-discover-2",
            "phase": "1. Harness Your Natural Strengths",
            "text": "Complete at least 3 interactive activities in the Hidden Talent Lab to uncover abilities you might overlook.",
        })

    if hobbies:
        steps.append({
            "id": "pd-discover-3",
            "phase": "1. Harness Your Natural Strengths",
            "text": f"Turn your hobby ({hobbies[0]}) into a documented mini-portfolio item—share one creation or experiment with peers.",
        })

    # Phase 2: Skill Growth across the 10 core abilities
    if skills:
        weakest = sorted(skills.items(), key=lambda kv: kv[1]["score"])[:3]
        for sk_key, sk_info in weakest:
            steps.append({
                "id": f"pd-skill-{sk_key}",
                "phase": "2. Level Up Key Skills",
                "text": f"Boost {sk_info['label']} (currently {sk_info['score']}%): {SKILL_TIPS[sk_key]}",
            })
        strongest = sorted(skills.items(), key=lambda kv: -kv[1]["score"])[0]
        steps.append({
            "id": f"pd-mentor-{strongest[0]}",
            "phase": "2. Level Up Key Skills",
            "text": f"Use your strongest proved skill—{strongest[1]['label']} ({strongest[1]['score']}%)—to help a classmate or lead a small group activity.",
        })
    else:
        steps.append({
            "id": "pd-skill-start",
            "phase": "2. Level Up Key Skills",
            "text": "Take the 10-skill 'Prove Your Skills' challenges to measure your Creativity, Logic, Leadership, Technical & Practical abilities.",
        })

    # Phase 3: Proof-of-Skill Mini-Projects from top matches
    if recs:
        for i, rec in enumerate(recs[:2], 1):
            c = CAREER_INDEX.get(rec["key"])
            if c and c.get("projects"):
                steps.append({
                    "id": f"pd-proj-{c['key']}",
                    "phase": "3. Prove Your Potential (Mini-Projects)",
                    "text": f"[{c['name']}] {c['projects'][0]}.",
                })
    else:
        steps.append({
            "id": "pd-proj-any",
            "phase": "3. Prove Your Potential (Mini-Projects)",
            "text": "Pick one real-world career from the Career Explorer and complete its first beginner mini-project.",
        })

    # Phase 4: Real-World Opportunities & Exposure
    if recs:
        top_c = CAREER_INDEX.get(recs[0]["key"])
        if top_c:
            steps.append({
                "id": "pd-opp-res",
                "phase": "4. Explore Real-World Opportunities",
                "text": f"Start a free learning resource for {top_c['name']}: {top_c['learning_resources'][0]}.",
            })
            steps.append({
                "id": "pd-opp-int",
                "phase": "4. Explore Real-World Opportunities",
                "text": f"Research an internship, certification, or micro-venture idea: {top_c['internships'][0]}.",
            })
    steps.append({
        "id": "pd-opp-chat",
        "phase": "4. Explore Real-World Opportunities",
        "text": "Ask the AI Career Assistant (in English or Telugu) to compare your top 2 matched careers and plan your next 30 days.",
    })

    return {
        "problem_style": problem_style,
        "talents": [t["title"] for t in talents[:3]],
        "top_careers": [r["name"] for r in recs[:3]],
        "steps": steps,
    }


def build_learning_plan(skills, recs, limit=4):
    """Pick the highest-leverage skills worth practising for the student's top career matches."""
    if not skills or not recs:
        return []
    needed = {}
    for r in recs[:5]:
        career = CAREER_INDEX.get(r["key"])
        if not career:
            continue
        for sk, w in career["skills"].items():
            if w >= 1.5 and sk in skills:
                needed.setdefault(sk, []).append(career["name"])
    plan = []
    for sk in sorted(needed, key=lambda s: (skills[s]["score"], -len(needed[s]))):
        if skills[sk]["score"] < 78:
            plan.append({
                "title": f"Strengthen {SKILLS[sk]['label'].lower()}",
                "detail": SKILL_TIPS[sk],
                "helps": ", ".join(needed[sk][:3]),
            })
    return plan[:limit]
