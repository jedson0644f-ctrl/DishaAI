"""SQLite access layer for DISHA AI."""
import os
import sqlite3

from flask import current_app, g

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'student',
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS student_profiles (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id               INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name             TEXT NOT NULL,
    age                   INTEGER NOT NULL,
    class_completed       TEXT NOT NULL,
    location              TEXT NOT NULL,
    favourite_subjects    TEXT NOT NULL DEFAULT '',
    hobbies               TEXT NOT NULL DEFAULT '',
    personality_json      TEXT NOT NULL DEFAULT '{}',
    problem_solving_style TEXT NOT NULL DEFAULT '',
    preferred_language    TEXT NOT NULL DEFAULT 'en',
    share_code            TEXT UNIQUE,
    share_enabled         INTEGER NOT NULL DEFAULT 0,
    share_expires_at      TEXT,
    created_at            TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS assessment_questions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    category      TEXT NOT NULL,
    question_text TEXT NOT NULL,
    position      INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS assessment_results (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    answers_json   TEXT NOT NULL,
    scores_json    TEXT NOT NULL,
    top_categories TEXT NOT NULL DEFAULT '',
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS skill_challenges (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_type          TEXT NOT NULL,
    title               TEXT NOT NULL,
    context             TEXT NOT NULL DEFAULT '',
    prompt              TEXT NOT NULL,
    challenge_type      TEXT NOT NULL DEFAULT 'mcq',
    options_json        TEXT NOT NULL DEFAULT '[]',
    correct_index       INTEGER,
    explanation         TEXT NOT NULL DEFAULT '',
    skills_demonstrated TEXT NOT NULL DEFAULT '',
    position            INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS challenge_results (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    challenge_id INTEGER NOT NULL REFERENCES skill_challenges(id) ON DELETE CASCADE,
    answer       TEXT NOT NULL DEFAULT '',
    score        REAL NOT NULL DEFAULT 0,
    is_correct   INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, challenge_id)
);

CREATE TABLE IF NOT EXISTS talent_results (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    activity_key     TEXT NOT NULL,
    answers_json     TEXT NOT NULL DEFAULT '{}',
    score            REAL NOT NULL DEFAULT 0,
    talent_tags_json TEXT NOT NULL DEFAULT '[]',
    evidence         TEXT NOT NULL DEFAULT '',
    created_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, activity_key)
);

CREATE TABLE IF NOT EXISTS career_recommendations (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    career_key   TEXT NOT NULL,
    category     TEXT NOT NULL,
    match_score  REAL NOT NULL,
    reasons_json TEXT NOT NULL DEFAULT '{}',
    rank_order   INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saved_careers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    career_key TEXT NOT NULL,
    notes      TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, career_key)
);

CREATE TABLE IF NOT EXISTS learning_roadmaps (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id              INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    career_key           TEXT NOT NULL,
    roadmap_json         TEXT NOT NULL,
    completed_steps_json TEXT NOT NULL DEFAULT '[]',
    created_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, career_key)
);

CREATE TABLE IF NOT EXISTS personal_roadmaps (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id              INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    roadmap_json         TEXT NOT NULL,
    completed_steps_json TEXT NOT NULL DEFAULT '[]',
    created_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS assistant_messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role       TEXT NOT NULL,
    language   TEXT NOT NULL DEFAULT 'en',
    content    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_assessment_user ON assessment_results(user_id);
CREATE INDEX IF NOT EXISTS idx_recs_user ON career_recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_talent_user ON talent_results(user_id);
CREATE INDEX IF NOT EXISTS idx_saved_user ON saved_careers(user_id);
CREATE INDEX IF NOT EXISTS idx_assistant_user ON assistant_messages(user_id);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _migrate_columns(db):
    """Safely add new columns if upgrading an older disha.db."""
    cols = {r["name"] for r in db.execute("PRAGMA table_info(student_profiles)").fetchall()}
    additions = [
        ("hobbies", "TEXT NOT NULL DEFAULT ''"),
        ("personality_json", "TEXT NOT NULL DEFAULT '{}'"),
        ("problem_solving_style", "TEXT NOT NULL DEFAULT ''"),
        ("preferred_language", "TEXT NOT NULL DEFAULT 'en'"),
    ]
    for col, ddl in additions:
        if col not in cols:
            db.execute(f"ALTER TABLE student_profiles ADD COLUMN {col} {ddl}")


def init_db(app, reset=False):
    """Create tables, migrate older schemas, and seed baseline + demo data."""
    path = app.config["DATABASE"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if reset and os.path.exists(path):
        os.remove(path)
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        _migrate_columns(db)
        from database.seed_data import seed_all  # imported here to avoid circular imports
        seed_all(db, app.config.get("SEED_DEMO_USERS", True))
        db.commit()
