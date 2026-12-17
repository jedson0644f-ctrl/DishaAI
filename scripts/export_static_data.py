"""Export the public DISHA assessment and career catalogue for static hosting."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from database.seed_data import CHALLENGES, QUESTIONS
from services.assessment_engine import (
    CURIOSITY_AREAS,
    HOBBY_OPTIONS,
    INTEREST_CATEGORIES,
    LIKERT,
    PERSONALITY_AXES,
    PROBLEM_SOLVING_STYLES,
    SKILLS,
)
from services.career_data import CAREERS, CATEGORY_ORDER
from services.talent_engine import ACTIVITIES, TALENT_BADGES


def export():
    questions = [
        {"category": category, "text": text}
        for category, items in QUESTIONS.items()
        for text in items
    ]
    challenges = [
        {
            "id": index,
            "skill": item["skill"],
            "title": item["title"],
            "context": item["context"],
            "prompt": item["prompt"],
            "type": item["type"],
            "options": item["options"],
            "correct": item["correct"],
            "explanation": item["explanation"],
            "demonstrates": item["demonstrates"],
        }
        for index, item in enumerate(CHALLENGES, start=1)
    ]
    payload = {
        "categories": CATEGORY_ORDER,
        "careers": CAREERS,
        "interests": INTEREST_CATEGORIES,
        "skills": SKILLS,
        "skill_tips": {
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
        },
        "hobbies": HOBBY_OPTIONS,
        "curiosity_areas": CURIOSITY_AREAS,
        "personality_axes": PERSONALITY_AXES,
        "problem_styles": PROBLEM_SOLVING_STYLES,
        "likert": LIKERT,
        "questions": questions,
        "challenges": challenges,
        "activities": ACTIVITIES,
        "talent_badges": TALENT_BADGES,
    }
    output = ROOT / "static" / "data" / "app-data.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Exported public static content to", output.relative_to(ROOT))


if __name__ == "__main__":
    export()
