import os
import sqlite3
from datetime import datetime

from flask import Blueprint, current_app, g, jsonify, request, session


profile_routes = Blueprint("profiles", __name__)


def get_db():
    if "profile_db" not in g:
        g.profile_db = sqlite3.connect(
            current_app.config["PROFILE_DATABASE"]
        )
        g.profile_db.row_factory = sqlite3.Row

    return g.profile_db


def close_db(_error=None):
    database = g.pop("profile_db", None)

    if database is not None:
        database.close()


def init_database():
    database = get_db()

    database.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS profiles (
            user_id TEXT PRIMARY KEY,
            day TEXT,
            start_time TEXT,
            end_time TEXT,
            subject TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS guardian_students (
            guardian_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            PRIMARY KEY (guardian_id, student_id),
            FOREIGN KEY (guardian_id) REFERENCES users(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        );
        """
    )

    # Existing accounts and guardian relationships are assumed because
    # creating accounts and linking guardians are outside this issue.
    database.executemany(
        """
        INSERT OR IGNORE INTO users (id, name, role)
        VALUES (?, ?, ?)
        """,
        [
            ("STU-1042", "Maya Chen", "student"),
            ("GUARD-101", "Rosa Chen", "guardian"),
            ("GUARD-202", "Devon Lee", "guardian"),
            ("TUT-208", "Alex Rivera", "tutor"),
        ],
    )

    database.executemany(
        """
        INSERT OR IGNORE INTO profiles
            (user_id, day, start_time, end_time, subject)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            ("STU-1042", "Tuesday", "4:00 PM", "6:00 PM", "Algebra"),
            ("TUT-208", "Wednesday", "3:00 PM", "5:00 PM", "Calculus"),
        ],
    )

    database.execute(
        """
        INSERT OR IGNORE INTO guardian_students
            (guardian_id, student_id)
        VALUES (?, ?)
        """,
        ("GUARD-101", "STU-1042"),
    )

    database.commit()


def signed_in_user():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return get_db().execute(
        "SELECT id, name, role FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def can_manage_profile(user, target):
    if user["id"] == target["id"]:
        return True

    if user["role"] != "guardian" or target["role"] != "student":
        return False

    link = get_db().execute(
        """
        SELECT 1
        FROM guardian_students
        WHERE guardian_id = ? AND student_id = ?
        """,
        (user["id"], target["id"]),
    ).fetchone()

    return link is not None


def parse_time(value):
    return datetime.strptime(value.strip(), "%I:%M %p")


def get_profile_record(user_id):
    return get_db().execute(
        """
        SELECT
            users.id,
            users.name,
            users.role,
            profiles.day,
            profiles.start_time,
            profiles.end_time,
            profiles.subject
        FROM users
        LEFT JOIN profiles ON profiles.user_id = users.id
        WHERE users.id = ?
        """,
        (user_id,),
    ).fetchone()


def profile_response(profile):
    availability = None

    if (
        profile["day"]
        and profile["start_time"]
        and profile["end_time"]
    ):
        availability = (
            f'{profile["day"]}, '
            f'{profile["start_time"]}–{profile["end_time"]}'
        )

    result = {
        "id": profile["id"],
        "name": profile["name"],
        "role": profile["role"],
        "availability": availability,
    }

    if profile["role"] == "tutor":
        result["teaching_subject"] = profile["subject"]
    else:
        result["subject"] = profile["subject"]

    return result


@profile_routes.get("/settings/profile")
def own_profile():
    user = signed_in_user()

    if user is None:
        return jsonify({"error": "Sign in required"}), 401

    return view_profile(user["id"])


@profile_routes.get("/profiles/<target_id>")
def view_profile(target_id):
    user = signed_in_user()

    if user is None:
        return jsonify({"error": "Sign in required"}), 401

    target = get_profile_record(target_id)

    if target is None:
        return jsonify({"error": "Profile not found"}), 404

    if not can_manage_profile(user, target):
        return jsonify({
            "error": "You do not have access to this profile"
        }), 403

    return jsonify({
        "profile": profile_response(target),
        "can_edit": True,
    })


@profile_routes.patch("/profiles/<target_id>")
def edit_profile(target_id):
    user = signed_in_user()

    if user is None:
        return jsonify({"error": "Sign in required"}), 401

    target = get_profile_record(target_id)

    if target is None:
        return jsonify({"error": "Profile not found"}), 404

    if not can_manage_profile(user, target):
        return jsonify({
            "error": "You do not have access to this profile"
        }), 403

    data = request.get_json(silent=True) or {}

    day = data.get("day", target["day"])
    start_time = data.get("start_time", target["start_time"])
    end_time = data.get("end_time", target["end_time"])

    subject_key = (
        "teaching_subject"
        if target["role"] == "tutor"
        else "subject"
    )
    subject = data.get(subject_key, target["subject"])

    try:
        parsed_start = parse_time(start_time)
        parsed_end = parse_time(end_time)
    except (AttributeError, TypeError, ValueError):
        return jsonify({"error": "Enter a valid start and end time"}), 400

    # Validate before updating, so invalid input cannot erase saved data.
    if parsed_end <= parsed_start:
        return jsonify({
            "error": "End time must be after start time"
        }), 400

    database = get_db()
    database.execute(
        """
        INSERT INTO profiles
            (user_id, day, start_time, end_time, subject)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            day = excluded.day,
            start_time = excluded.start_time,
            end_time = excluded.end_time,
            subject = excluded.subject
        """,
        (target_id, day, start_time, end_time, subject),
    )
    database.commit()

    updated_profile = get_profile_record(target_id)

    return jsonify({
        "message": "Changes saved",
        "profile": profile_response(updated_profile),
    }), 200


def initialize_profiles(app):
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.setdefault(
        "PROFILE_DATABASE",
        os.path.join(app.instance_path, "profiles.sqlite3"),
    )

    app.register_blueprint(profile_routes)
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_database()
