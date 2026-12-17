"""Real-World Career Explorer, Career Opportunity Discovery, Saved Careers & Roadmaps."""
import json

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for

from database.db import get_db
from routes.auth import login_required
from services.assessment_engine import features_from, get_snapshot
from services.career_data import CAREER_INDEX, CAREERS, CATEGORY_ORDER
from services.recommendation_engine import generate_and_store, load_recommendations, rank_all
from services.roadmap_generator import build_personal_roadmap, build_roadmap

career_bp = Blueprint("career", __name__)


@career_bp.route("/careers")
@login_required
def careers():
    db = get_db()
    uid = g.user["id"]
    snap = get_snapshot(db, uid)
    recs = load_recommendations(db, uid)
    if not recs and (snap["interests"] or snap["skills"] or snap["talents"]):
        generate_and_store(db, uid)
        recs = load_recommendations(db, uid)

    cat = request.args.get("category", "").strip()
    query = request.args.get("q", "").strip().lower()
    catalogue = []
    for c in CAREERS:
        if cat and c["category"] != cat:
            continue
        if query:
            hay = f"{c['name']} {c['category']} {c['summary']} {' '.join(c['job_opportunities'])}".lower()
            if query not in hay:
                continue
        catalogue.append(c)

    return render_template(
        "careers.html",
        recs=recs,
        catalogue=catalogue,
        categories=CATEGORY_ORDER,
        active=cat,
        query=request.args.get("q", "").strip(),
        saved_keys=set(snap["saved_keys"]),
        has_interests=bool(snap["interests"]),
        has_skills=bool(snap["skills"]),
        has_talents=bool(snap["talents"]),
    )


@career_bp.route("/careers/<key>")
@career_bp.route("/roadmap/<key>")
@login_required
def roadmap(key):
    career = CAREER_INDEX.get(key)
    if not career:
        abort(404)
    db = get_db()
    uid = g.user["id"]
    snap = get_snapshot(db, uid)
    data = build_roadmap(career, snap["skills"], snap["talents"])
    ids = [s["id"] for s in data["steps"]]
    row = db.execute("SELECT * FROM learning_roadmaps WHERE user_id = ? AND career_key = ?", (uid, key)).fetchone()
    done = [s for s in json.loads(row["completed_steps_json"]) if s in ids] if row else []
    if row:
        db.execute(
            "UPDATE learning_roadmaps SET roadmap_json = ?, completed_steps_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (json.dumps(data), json.dumps(done), row["id"]),
        )
    else:
        db.execute(
            "INSERT INTO learning_roadmaps (user_id, career_key, roadmap_json) VALUES (?,?,?)",
            (uid, key, json.dumps(data)),
        )
    db.commit()

    fit = None
    if snap["interests"] or snap["skills"] or snap["talents"]:
        fit = next((r for r in rank_all(features_from(snap)) if r["key"] == key), None)

    is_saved = key in snap["saved_keys"]
    return render_template(
        "roadmap.html",
        r=data,
        done=done,
        fit=fit,
        total=len(ids),
        is_saved=is_saved,
    )


@career_bp.route("/careers/<key>/save", methods=["POST"])
@login_required
def toggle_save(key):
    if key not in CAREER_INDEX:
        return jsonify(error="Career not found."), 404
    db = get_db()
    uid = g.user["id"]
    existing = db.execute("SELECT id FROM saved_careers WHERE user_id = ? AND career_key = ?", (uid, key)).fetchone()
    if existing:
        db.execute("DELETE FROM saved_careers WHERE id = ?", (existing["id"],))
        saved = False
    else:
        db.execute("INSERT INTO saved_careers (user_id, career_key) VALUES (?,?)", (uid, key))
        saved = True
    db.commit()
    total_saved = db.execute("SELECT COUNT(*) FROM saved_careers WHERE user_id = ?", (uid,)).fetchone()[0]
    if request.is_json:
        return jsonify(saved=saved, key=key, total_saved=total_saved)
    flash(("Saved " if saved else "Removed ") + CAREER_INDEX[key]["name"] + " in your opportunities.", "info")
    return redirect(request.referrer or url_for("career.roadmap", key=key))


@career_bp.route("/roadmap/<key>/toggle", methods=["POST"])
@login_required
def toggle(key):
    db = get_db()
    row = db.execute("SELECT * FROM learning_roadmaps WHERE user_id = ? AND career_key = ?", (g.user["id"], key)).fetchone()
    if not row:
        return jsonify(error="Open the career opportunity page first."), 404
    data = request.get_json(silent=True) or {}
    step = str(data.get("step_id", ""))
    ids = [s["id"] for s in json.loads(row["roadmap_json"])["steps"]]
    if step not in ids:
        return jsonify(error="Unknown step."), 400
    done = set(json.loads(row["completed_steps_json"]))
    done.add(step) if data.get("done") else done.discard(step)
    db.execute(
        "UPDATE learning_roadmaps SET completed_steps_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (json.dumps(sorted(done)), row["id"]),
    )
    db.commit()
    return jsonify(completed=len(done), total=len(ids), percent=round(len(done) / len(ids) * 100))


@career_bp.route("/my-roadmap")
@login_required
def personal_roadmap():
    db = get_db()
    uid = g.user["id"]
    snap = get_snapshot(db, uid)
    recs = load_recommendations(db, uid)
    if not recs and (snap["interests"] or snap["skills"] or snap["talents"]):
        generate_and_store(db, uid)
        recs = load_recommendations(db, uid)

    data = build_personal_roadmap(snap, recs)
    ids = [s["id"] for s in data["steps"]]
    row = db.execute("SELECT * FROM personal_roadmaps WHERE user_id = ?", (uid,)).fetchone()
    done = [s for s in json.loads(row["completed_steps_json"]) if s in ids] if row else []

    if row:
        db.execute(
            "UPDATE personal_roadmaps SET roadmap_json = ?, completed_steps_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (json.dumps(data), json.dumps(done), row["id"]),
        )
    else:
        db.execute(
            "INSERT INTO personal_roadmaps (user_id, roadmap_json, completed_steps_json) VALUES (?,?,?)",
            (uid, json.dumps(data), json.dumps(done)),
        )
    db.commit()
    return render_template("personal_roadmap.html", r=data, done=done, total=len(ids), recs=recs[:4])


@career_bp.route("/my-roadmap/toggle", methods=["POST"])
@login_required
def toggle_personal():
    db = get_db()
    row = db.execute("SELECT * FROM personal_roadmaps WHERE user_id = ?", (g.user["id"],)).fetchone()
    if not row:
        return jsonify(error="Open your personal roadmap first."), 404
    data = request.get_json(silent=True) or {}
    step = str(data.get("step_id", ""))
    ids = [s["id"] for s in json.loads(row["roadmap_json"])["steps"]]
    if step not in ids:
        return jsonify(error="Unknown step."), 400
    done = set(json.loads(row["completed_steps_json"]))
    done.add(step) if data.get("done") else done.discard(step)
    db.execute(
        "UPDATE personal_roadmaps SET completed_steps_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (json.dumps(sorted(done)), row["id"]),
    )
    db.commit()
    return jsonify(completed=len(done), total=len(ids), percent=round(len(done) / len(ids) * 100))
