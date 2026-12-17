"""Hidden Talent Identification Lab: interactive mini-activities."""
import json

from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for

from database.db import get_db
from routes.auth import login_required
from services.recommendation_engine import generate_and_store
from services.talent_engine import ACTIVITIES, ACTIVITY_INDEX, TALENT_BADGES, evaluate_activity, summarize_talents

talents_bp = Blueprint("talents", __name__, url_prefix="/talents")


@talents_bp.route("/")
@login_required
def index():
    db = get_db()
    rows = db.execute("SELECT * FROM talent_results WHERE user_id = ? ORDER BY id", (g.user["id"],)).fetchall()
    summary = summarize_talents(rows)
    completed = summary["completed"] if summary else {}
    return render_template(
        "talents.html",
        activities=ACTIVITIES,
        completed=completed,
        summary=summary,
        badges=TALENT_BADGES,
    )


@talents_bp.route("/submit/<key>", methods=["POST"])
@login_required
def submit(key):
    if key not in ACTIVITY_INDEX:
        return jsonify(error="Unknown activity."), 404

    payload = request.get_json(silent=True)
    is_json = payload is not None
    if payload is None:
        payload = request.form.to_dict()

    score, tags, evidence = evaluate_activity(key, payload)
    db = get_db()
    db.execute(
        """INSERT INTO talent_results (user_id, activity_key, answers_json, score, talent_tags_json, evidence)
           VALUES (?,?,?,?,?,?)
           ON CONFLICT(user_id, activity_key) DO UPDATE SET
               answers_json = excluded.answers_json,
               score = excluded.score,
               talent_tags_json = excluded.talent_tags_json,
               evidence = excluded.evidence,
               created_at = CURRENT_TIMESTAMP""",
        (g.user["id"], key, json.dumps(payload), score, json.dumps(tags), evidence),
    )
    db.commit()
    generate_and_store(db, g.user["id"])

    rows = db.execute("SELECT * FROM talent_results WHERE user_id = ? ORDER BY id", (g.user["id"],)).fetchall()
    summary = summarize_talents(rows)

    if is_json:
        return jsonify(
            activity_key=key,
            score=round(score * 100),
            tags=tags,
            evidence=evidence,
            summary=summary,
        )

    flash(f"Activity complete: {ACTIVITY_INDEX[key]['title']} ({round(score * 100)}%).", "success")
    return redirect(url_for("talents.index"))
