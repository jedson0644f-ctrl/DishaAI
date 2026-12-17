"""Bilingual (English & Telugu) AI Career Assistant routes."""
from flask import Blueprint, current_app, g, jsonify, render_template, request

from database.db import get_db
from routes.auth import login_required
from services.ai_assistant import generate_reply
from services.assessment_engine import get_snapshot
from services.recommendation_engine import load_recommendations

assistant_bp = Blueprint("assistant", __name__, url_prefix="/assistant")


@assistant_bp.route("/")
@login_required
def index():
    db = get_db()
    uid = g.user["id"]
    snap = get_snapshot(db, uid)
    recs = load_recommendations(db, uid)
    messages = db.execute(
        "SELECT id, role, language, content, created_at FROM assistant_messages WHERE user_id = ? ORDER BY id",
        (uid,),
    ).fetchall()
    if not messages:
        welcome, wlang = generate_reply("hello", snap["preferred_lang"], snap, recs, "")
        db.execute(
            "INSERT INTO assistant_messages (user_id, role, language, content) VALUES (?,?,?,?)",
            (uid, "assistant", wlang, welcome),
        )
        db.commit()
        messages = db.execute(
            "SELECT id, role, language, content, created_at FROM assistant_messages WHERE user_id = ? ORDER BY id",
            (uid,),
        ).fetchall()

    return render_template(
        "assistant.html",
        messages=messages,
        preferred_lang=snap["preferred_lang"],
        top_careers=recs[:3],
    )


@assistant_bp.route("/chat", methods=["POST"])
@login_required
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:800]
    requested_lang = str(data.get("language", "auto")).strip()
    if requested_lang not in ("auto", "en", "te"):
        requested_lang = "auto"

    if not message:
        return jsonify(error="Please enter a question."), 400

    db = get_db()
    uid = g.user["id"]
    if requested_lang in ("en", "te"):
        db.execute("UPDATE student_profiles SET preferred_language = ? WHERE user_id = ?", (requested_lang, uid))

    snap = get_snapshot(db, uid)
    recs = load_recommendations(db, uid)
    api_key = current_app.config.get("GEMINI_API_KEY", "")
    reply, resolved_lang = generate_reply(message, requested_lang, snap, recs, api_key)

    db.execute(
        "INSERT INTO assistant_messages (user_id, role, language, content) VALUES (?,?,?,?)",
        (uid, "user", resolved_lang, message),
    )
    db.execute(
        "INSERT INTO assistant_messages (user_id, role, language, content) VALUES (?,?,?,?)",
        (uid, "assistant", resolved_lang, reply),
    )
    db.commit()
    return jsonify(reply=reply, language=resolved_lang)


@assistant_bp.route("/clear", methods=["POST"])
@login_required
def clear():
    db = get_db()
    db.execute("DELETE FROM assistant_messages WHERE user_id = ?", (g.user["id"],))
    db.commit()
    return jsonify(ok=True)
