"""Discover Yourself: Interests, hobbies, natural abilities, personality & problem-solving styles."""
import json

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from database.db import get_db
from routes.auth import login_required
from services.assessment_engine import (
    HOBBY_OPTIONS,
    INTEREST_CATEGORIES,
    LIKERT,
    PERSONALITY_AXES,
    PROBLEM_SOLVING_STYLES,
    get_snapshot,
    infer_problem_solving_style,
    interest_level,
    score_interests,
    top_interests,
)
from services.recommendation_engine import generate_and_store

assessment_bp = Blueprint("assessment", __name__, url_prefix="/assessment")
PER_PAGE = 7


def _personality_summary(personality):
    labels = []
    for ax in PERSONALITY_AXES:
        val = (personality or {}).get(ax["key"])
        for opt_val, opt_label in ax["options"]:
            if opt_val == val:
                labels.append(opt_label)
                break
    return labels


@assessment_bp.route("/")
@login_required
def index():
    db = get_db()
    snap = get_snapshot(db, g.user["id"])
    latest = snap["assessment"]
    if latest and not request.args.get("retake"):
        scores = snap["interests"]
        rows = [
            {
                "key": k,
                "label": INTEREST_CATEGORIES[k]["label"],
                "icon": INTEREST_CATEGORIES[k]["icon"],
                "blurb": INTEREST_CATEGORIES[k]["blurb"],
                "score": v,
                "level": interest_level(v),
            }
            for k, v in sorted(scores.items(), key=lambda kv: -kv[1])
        ]
        chart = {
            "labels": [INTEREST_CATEGORIES[k]["label"] for k in INTEREST_CATEGORIES],
            "values": [scores[k] for k in INTEREST_CATEGORIES],
        }
        style_key = snap["problem_style"] or infer_problem_solving_style("", snap["personality"], scores)
        style_meta = PROBLEM_SOLVING_STYLES.get(style_key, {})
        return render_template(
            "assessment.html",
            result=rows,
            chart=chart,
            taken=latest["created_at"],
            hobbies=snap["hobbies"],
            personality_labels=_personality_summary(snap["personality"]),
            style_name=style_key,
            style_meta=style_meta,
        )

    questions = db.execute("SELECT * FROM assessment_questions ORDER BY position").fetchall()
    pages = [questions[i:i + PER_PAGE] for i in range(0, len(questions), PER_PAGE)]
    return render_template(
        "assessment.html",
        result=None,
        pages=pages,
        per_page=PER_PAGE,
        likert=LIKERT,
        total=len(questions),
        hobby_options=HOBBY_OPTIONS,
        selected_hobbies=snap["hobbies"],
        personality_axes=PERSONALITY_AXES,
        selected_personality=snap["personality"],
        problem_styles=PROBLEM_SOLVING_STYLES,
        selected_style=snap["problem_style"],
    )


@assessment_bp.route("/submit", methods=["POST"])
@login_required
def submit():
    db = get_db()
    questions = db.execute("SELECT id, category FROM assessment_questions ORDER BY position").fetchall()
    answers = {}
    for q in questions:
        try:
            val = int(request.form.get(f"q_{q['id']}", ""))
        except ValueError:
            val = 0
        if not 1 <= val <= 5:
            flash("Please answer every interest question before finishing.", "danger")
            return redirect(url_for("assessment.index", retake=1))
        answers[q["id"]] = val

    # Hobbies (selected pills + optional custom hobby)
    hobbies = [h for h in request.form.getlist("hobbies") if h in HOBBY_OPTIONS]
    custom_hobby = request.form.get("custom_hobby", "").strip()[:60]
    if custom_hobby and custom_hobby not in hobbies and "<" not in custom_hobby and ">" not in custom_hobby:
        hobbies.append(custom_hobby)

    # Personality preferences
    personality = {}
    for ax in PERSONALITY_AXES:
        valid_opts = {o[0] for o in ax["options"]}
        chosen = request.form.get(f"pers_{ax['key']}", "")
        if chosen in valid_opts:
            personality[ax["key"]] = chosen

    scores = score_interests(questions, answers)
    top = ",".join(k for k, _ in top_interests(scores, 3))
    problem_style = infer_problem_solving_style(request.form.get("problem_style", ""), personality, scores)

    db.execute(
        "INSERT INTO assessment_results (user_id, answers_json, scores_json, top_categories) VALUES (?,?,?,?)",
        (g.user["id"], json.dumps(answers), json.dumps(scores), top),
    )
    db.execute(
        """UPDATE student_profiles
           SET hobbies = ?, personality_json = ?, problem_solving_style = ?
           WHERE user_id = ?""",
        ("|".join(hobbies[:8]), json.dumps(personality), problem_style, g.user["id"]),
    )
    db.commit()
    generate_and_store(db, g.user["id"])
    flash("Your Self-Discovery profile is ready! Next, explore the Hidden Talent Lab.", "success")
    return redirect(url_for("assessment.index"))
