"""Hidden Talent Identification Engine.

Uses interactive mini-activities (not questionnaires) to surface natural abilities
students may not yet recognize in themselves:
1. Pattern & Systems Spotter
2. Unexpected Connections Lab (Lateral Innovation)
3. Hidden Signals & Empathy Decoder
4. Resource & Strategy Mini-Simulation
5. Real-World Root-Cause Detective
"""
import json
import re

TALENT_BADGES = {
    "Pattern Finder": {
        "icon": "bi-grid-3x3-gap",
        "color": "#2563EB",
        "headline": "You spot structure and hidden rules quickly where others see random noise.",
    },
    "Systems Detective": {
        "icon": "bi-diagram-3",
        "color": "#0D9488",
        "headline": "You naturally trace how multiple moving parts affect one another.",
    },
    "Lateral Innovator": {
        "icon": "bi-stars",
        "color": "#7C3AED",
        "headline": "You combine unrelated ideas into original, practical solutions.",
    },
    "Visual Composer": {
        "icon": "bi-palette2",
        "color": "#DB2777",
        "headline": "You think visually and notice balance, layout, and creative expression.",
    },
    "Empathetic Communicator": {
        "icon": "bi-heart-pulse",
        "color": "#EA580C",
        "headline": "You read unspoken feelings accurately and respond in ways that build trust.",
    },
    "Story Architect": {
        "icon": "bi-journal-richtext",
        "color": "#D97706",
        "headline": "You frame ideas in human stories that motivate and clarify.",
    },
    "Strategic Planner": {
        "icon": "bi-compass",
        "color": "#1D4ED8",
        "headline": "You allocate limited time, money, and people smartly toward a clear goal.",
    },
    "Action Leader": {
        "icon": "bi-flag",
        "color": "#059669",
        "headline": "You step up during uncertainty and coordinate teams to get things done.",
    },
    "Root-Cause Troubleshooter": {
        "icon": "bi-search",
        "color": "#B45309",
        "headline": "Instead of guessing, you isolate clues systematically to fix the real cause.",
    },
    "Practical Builder": {
        "icon": "bi-tools",
        "color": "#DC2626",
        "headline": "You translate ideas into tangible, real-world fixes that actually work.",
    },
}


ACTIVITIES = [
    {
        "key": "pattern_spotter",
        "title": "Pattern & Systems Spotter",
        "badge_pair": ("Pattern Finder", "Systems Detective"),
        "duration": "2 min",
        "icon": "bi-grid-3x3-gap",
        "intro": "Spot the hidden rule behind visual sequences and interconnected systems.",
        "puzzles": [
            {
                "id": "p1",
                "prompt": "Look at the transformation rule:  [A2 -> B4] , [C6 -> D12] , [E10 -> ?]",
                "options": ["F12", "F20", "G20", "E20"],
                "correct": 1,
                "hint": "Notice both the letter shift (+1) and the number operation (x2).",
            },
            {
                "id": "p2",
                "prompt": "In a town, when bus fares drop, more students travel; when buses crowd, delays increase; delays make riders switch back to bikes. What happens 2 weeks after cutting fares without adding buses?",
                "options": [
                    "Bus speed doubles automatically",
                    "Overcrowding slows buses and some riders shift to bikes",
                    "Nobody rides bikes ever again",
                    "Bus fuel costs drop to zero",
                ],
                "correct": 1,
                "hint": "System feedback loops balance out when capacity does not grow.",
            },
            {
                "id": "p3",
                "prompt": "Grid logic: Row 1 has (2, 5, 7). Row 2 has (4, 9, 13). Row 3 has (6, 11, ?). Which number completes Row 3?",
                "options": ["15", "17", "19", "16"],
                "correct": 1,
                "hint": "Each third cell equals the sum of the first two cells in its row.",
            },
        ],
    },
    {
        "key": "lateral_inventor",
        "title": "Unexpected Connections Lab",
        "badge_pair": ("Lateral Innovator", "Visual Composer"),
        "duration": "3 min",
        "icon": "bi-stars",
        "intro": "Combine two unrelated objects to invent practical ideas people did not know they needed.",
        "pair_prompt": "Combine: [A Solar Lantern] + [A School Backpack]. Write 2 or more clever, practical uses or features (one per line).",
        "bridge_prompt": "Which 1-word concept best connects ALL three words:  OCEAN  |  BOTTLE  |  EMAIL ?",
        "bridge_options": ["Message", "Glass", "Water", "Keyboard"],
        "bridge_correct": 0,
    },
    {
        "key": "empathy_decoder",
        "title": "Hidden Signals & Empathy Decoder",
        "badge_pair": ("Empathetic Communicator", "Story Architect"),
        "duration": "2 min",
        "icon": "bi-chat-heart",
        "intro": "Read between the lines of a tense real-world message and choose the highest-trust response.",
        "scenario": (
            "Your teammate Arjun texts the night before your team's demo:\n"
            "\"Forget it, you guys present without my slides. Everyone else's part looks way better anyway. "
            "I don't think I'm cut out for this.\""
        ),
        "q1_prompt": "What is the hidden core issue behind Arjun's message?",
        "q1_options": [
            "He is lazy and wants to skip work.",
            "He feels insecure comparing his work and fears letting the team down.",
            "He hates presentations and wants to quit the team permanently.",
            "His phone battery died.",
        ],
        "q1_correct": 1,
        "q2_prompt": "Which reply builds confidence AND keeps the demo on track?",
        "q2_options": [
            "\"Okay fine, send us your file and stay home tomorrow.\"",
            "\"Stop overreacting, your slides aren't even that important.\"",
            "\"Hey Arjun, your research is actually the backbone of our talk. Let's hop on a 10-min call—I'll help polish the layout together so you feel great presenting it.\"",
            "\"Let's ask the teacher to remove your name from the project.\"",
        ],
        "q2_correct": 2,
    },
    {
        "key": "resource_strategist",
        "title": "60-Second Resource Strategist",
        "badge_pair": ("Strategic Planner", "Action Leader"),
        "duration": "2 min",
        "icon": "bi-compass",
        "intro": "Make smart trade-offs with limited budget, time, and team talents.",
        "scenario": (
            "You are organizing a free Saturday Tech & Art Mini-Camp for 30 younger kids.\n"
            "Budget: Rs. 1,500 | Time left: 24 hours.\n"
            "Team: Meera (great at drawing), Karthik (fast with spreadsheets/budgets), Sana (warm speaker)."
        ),
        "q1_prompt": "How should you assign roles for maximum impact?",
        "q1_options": [
            "Have everyone make posters together for 4 hours.",
            "Sana welcomes & guides kids, Meera runs the creative activity table, Karthik tracks supplies & check-in list.",
            "Do everything yourself so nothing goes wrong.",
            "Let everyone pick randomly on the morning of the camp.",
        ],
        "q1_correct": 1,
        "q2_prompt": "An unexpected rain forces you indoors with only 1 small room. What is the smartest pivot?",
        "q2_options": [
            "Cancel the camp immediately and go home.",
            "Split 30 kids into 3 rotating 20-minute mini-stations (Art, Puzzles, Storytelling) so the room stays lively and uncrowded.",
            "Crowd all 30 kids into one lecture for 2 hours.",
            "Spend the whole Rs. 1,500 renting a big hall without checking attendance.",
        ],
        "q2_correct": 1,
    },
    {
        "key": "root_cause_detective",
        "title": "Real-World Root-Cause Detective",
        "badge_pair": ("Root-Cause Troubleshooter", "Practical Builder"),
        "duration": "2 min",
        "icon": "bi-search",
        "intro": "Inspect real-world clues like a field engineer to uncover why a system fails only at a specific time.",
        "clues": [
            "Clue 1: A solar-powered village water kiosk runs smoothly from 7 AM to 1 PM every day.",
            "Clue 2: Between 1:30 PM and 3:30 PM, the pump shuts off automatically—even though the sun is bright.",
            "Clue 3: A tall mango tree west of the kiosk casts shade directly over half of the solar panel starting at 1:15 PM, dropping voltage below the inverter cutoff.",
        ],
        "q1_prompt": "What is the true root cause of the 2 PM shutdown?",
        "q1_options": [
            "The water tank runs empty every afternoon.",
            "Afternoon tree shade drops panel voltage below the inverter minimum.",
            "Solar panels stop working whenever the air gets warm.",
            "The morning water pressure is too high.",
        ],
        "q1_correct": 1,
        "q2_prompt": "Which low-cost, practical fix prevents it permanently?",
        "q2_options": [
            "Replace the whole pump with a diesel generator.",
            "Relocate/tilt the solar panel to an unshaded spot or safely trim the shading branch + add a small buffer battery.",
            "Tell villagers not to drink water after 1 PM.",
            "Paint the solar panel white.",
        ],
        "q2_correct": 1,
    },
]

ACTIVITY_INDEX = {a["key"]: a for a in ACTIVITIES}


def evaluate_activity(key, payload):
    """Score one Hidden Talent Lab activity and return (score_0_1, talent_tags, evidence)."""
    act = ACTIVITY_INDEX.get(key)
    if not act:
        raise ValueError(f"Unknown activity: {key}")

    if key == "pattern_spotter":
        right = 0
        for p in act["puzzles"]:
            if str(payload.get(p["id"], "")) == str(p["correct"]):
                right += 1
        score = round(right / len(act["puzzles"]), 2)
        tags = []
        if right >= 2:
            tags = ["Pattern Finder", "Systems Detective"]
            evidence = f"Solved {right}/{len(act['puzzles'])} multi-step pattern & feedback-loop puzzles accurately."
        elif right == 1:
            tags = ["Pattern Finder"]
            evidence = "Spotted 1 hidden sequence rule; practicing systems puzzles will sharpen this further."
        else:
            evidence = "Completed the pattern lab; try tracing one rule at a time to build pattern confidence."
        return score, tags, evidence

    if key == "lateral_inventor":
        ideas_text = str(payload.get("ideas", "")).strip()
        lines = [ln.strip() for ln in re.split(r"[\n;]+", ideas_text) if len(ln.strip()) >= 6]
        bridge_ok = str(payload.get("bridge", "")) == str(act["bridge_correct"])
        idea_score = min(len(lines), 3) / 3 * 0.7
        bridge_score = 0.3 if bridge_ok else 0.0
        score = round(idea_score + bridge_score, 2)
        tags = []
        if len(lines) >= 2:
            tags.append("Lateral Innovator")
        if bridge_ok or len(lines) >= 3:
            tags.append("Visual Composer")
        if tags:
            evidence = f"Combined unrelated concepts into {len(lines)} original idea(s)" + (" and solved the conceptual bridge." if bridge_ok else ".")
        else:
            evidence = "Experimented with combining everyday objects; try pushing for 3 wild ideas next time."
        return score, tags, evidence

    if key in ("empathy_decoder", "resource_strategist", "root_cause_detective"):
        q1_ok = str(payload.get("q1", "")) == str(act["q1_correct"])
        q2_ok = str(payload.get("q2", "")) == str(act["q2_correct"])
        score = round(((1 if q1_ok else 0) + (1 if q2_ok else 0)) / 2, 2)
        primary, secondary = act["badge_pair"]
        tags = []
        if q1_ok:
            tags.append(primary)
        if q2_ok:
            tags.append(secondary)
        if score == 1.0:
            evidence = f"Nailed both diagnosis and action in '{act['title']}'."
        elif score >= 0.5:
            evidence = f"Showed strong instinct in '{act['title']}' ({tags[0]})."
        else:
            evidence = f"Completed '{act['title']}'—reviewing the feedback clues reveals the hidden dynamic."
        return score, tags, evidence

    return 0.0, [], ""


def summarize_talents(rows):
    """Aggregate DB talent_results rows into structured talent discoveries."""
    if not rows:
        return None
    completed = {}
    badge_hits = {}
    total_score = 0.0

    for r in rows:
        tags = json.loads(r["talent_tags_json"] or "[]")
        pct = round(r["score"] * 100)
        total_score += pct
        completed[r["activity_key"]] = {
            "activity_key": r["activity_key"],
            "title": ACTIVITY_INDEX.get(r["activity_key"], {}).get("title", r["activity_key"]),
            "score": pct,
            "tags": tags,
            "evidence": r["evidence"],
        }
        for tag in tags:
            entry = badge_hits.setdefault(tag, {"count": 0, "scores": [], "evidences": []})
            entry["count"] += 1
            entry["scores"].append(pct)
            if r["evidence"]:
                entry["evidences"].append(r["evidence"])

    discovered = []
    for tag, info in sorted(badge_hits.items(), key=lambda kv: (-sum(kv[1]["scores"]), -kv[1]["count"])):
        meta = TALENT_BADGES.get(tag, {"icon": "bi-stars", "color": "#2563EB", "headline": ""})
        confidence = round(sum(info["scores"]) / len(info["scores"]))
        discovered.append({
            "badge": tag,
            "title": tag,
            "icon": meta["icon"],
            "color": meta["color"],
            "headline": meta["headline"],
            "confidence": confidence,
            "evidence": info["evidences"][0] if info["evidences"] else meta["headline"],
        })

    avg_score = round(total_score / len(rows))
    return {
        "completed": completed,
        "completed_count": len(completed),
        "total_activities": len(ACTIVITIES),
        "avg_score": avg_score,
        "discovered": discovered,
    }
