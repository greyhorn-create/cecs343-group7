import importlib.util
import importlib.machinery
import sys
from datetime import datetime, timedelta
from pathlib import Path

from flask import Flask, jsonify, request, render_template

from tutor_matching import display_time, match_tutors


BASE_DIR = Path(__file__).resolve().parent

SUBJECTS = ["Math", "Science", "Language", "History", "Economics", "Art"]
DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def load_extensionless_module(module_name, filename):
    spec = importlib.util.spec_from_loader(
        module_name,
        importlib.machinery.SourceFileLoader(module_name, str(BASE_DIR / filename)),
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


check_input = load_extensionless_module("check_input", "check_input")

personal_info_spec = importlib.util.spec_from_file_location(
    "personal_info",
    BASE_DIR / "personal.info.py",
)
personal_info = importlib.util.module_from_spec(personal_info_spec)
sys.modules["personal_info"] = personal_info
personal_info_spec.loader.exec_module(personal_info)
sys.modules["personalinfo"] = personal_info

tutor_profiles = load_extensionless_module("tutorprofiles", "tutorprofiles")
tutor_sessions = load_extensionless_module("tutor_sessions", "tutor_sessions")

app = Flask(__name__)

# Sample tutor records make this slice usable without a database.
TUTORS = [
    {
        "name": "Ana",
        "subjects": ["Mathematics"],
        "days": ["Monday"],
        "times": ["4:00 PM"],
    },
    {
        "name": "Ben",
        "subjects": ["English"],
        "days": ["Monday"],
        "times": ["4:00 PM"],
    },
]


def form_or_json():
    return request.get_json(silent=True) or request.form


def required_text(data, field, label):
    value = str(data.get(field, "")).strip()
    if not value:
        raise ValueError(f"{label} is required")
    return value


def bounded_int(data, field, label, low, high):
    try:
        value = int(data.get(field))
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be an integer")
    if not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}")
    return value


def serialize_datetime_values(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "strftime"):
        if hasattr(value, "hour"):
            return value.strftime("%H:%M")
        return value.strftime("%m/%d/%Y")
    return value


@app.get("/")
def home():
    return render_template(
        "index.html",
        subjects=SUBJECTS,
        days=DAYS,
    )


@app.get("/tutors")
def find_tutors():
    subject = request.args.get("subject", "").strip()
    day = request.args.get("day", "").strip()
    time = request.args.get("time", "").strip()

    if not subject:
        return jsonify({"error": "Enter a subject"}), 400
    if not day:
        return jsonify({"error": "Select a day"}), 400
    if not time:
        return jsonify({"error": "Select a time"}), 400

    searchable_tutors = list(TUTORS)
    weekday_names = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    for tutor_username, sessions in tutor_sessions.sessions.items():
        for session in sessions:
            session_day = weekday_names[session["date"].weekday()]
            try:
                start_time = datetime.strptime(
                    str(session["time"]), "%H:%M"
                )
                end_time = (start_time + timedelta(hours=1)).strftime("%H:%M")
            except (TypeError, ValueError):
                continue
            searchable_tutors.append({
                "name": tutor_username,
                "subjects": [session["subject"]],
                "availability": [{
                    "day": session_day,
                    "start_time": start_time.strftime("%H:%M"),
                    "end_time": end_time,
                }],
            })

    matching_tutors = match_tutors(searchable_tutors, subject, day, time)
    if not matching_tutors:
        return jsonify({
            "message": f"No tutors found for {subject} on {day} at {time}",
            "tutors": [],
        })

    results = []
    for tutor in matching_tutors:
        matched_subject = next(
            value for value in tutor["subjects"]
            if value.strip().casefold() == subject.casefold()
        )
        if "availability" in tutor:
            matched_slot = next(
                slot for slot in tutor["availability"]
                if slot["day"].strip().casefold() == day.casefold()
            )
            results.append(
                f"{tutor['name']} — {matched_subject} — "
                f"{matched_slot['day']} — {display_time(matched_slot['start_time'])}"
            )
            continue
        matched_day = next(
            value for value in tutor["days"]
            if value.strip().casefold() == day.casefold()
        )
        matched_time = next(
            value for value in tutor["times"]
            if value.strip().casefold() == time.casefold()
        )
        results.append(
            f"{tutor['name']} — {matched_subject} — "
            f"{matched_day} — {matched_time}"
        )

    return jsonify({"tutors": results})


@app.post("/profiles")
def create_profile():
    data = form_or_json()
    role = required_text(data, "role", "Profile type").casefold()

    try:
        if role == "student":
            student_id = required_text(data, "student_id", "Student ID")
            if student_id in personal_info.profiles:
                return jsonify({"error": "That student ID is already in use"}), 409
            personal_info.profiles[student_id] = {
                "name": required_text(data, "name", "Name").lower(),
                "subjects": required_text(data, "subjects", "Subject"),
                "grade level": bounded_int(
                    data, "grade_level", "Grade level", 6, 12
                ),
                "academic goals": str(data.get("academic_goals", "")).strip(),
                "areas of difficulty": str(
                    data.get("areas_of_difficulty", "")
                ).strip(),
                "preferred learning methods": str(
                    data.get("preferred_learning_methods", "")
                ).strip(),
                "tutoring objectives": str(
                    data.get("tutoring_objectives", "")
                ).strip(),
                "time availability": data.get("time_availability", "").strip(),
            }
            return jsonify({
                "message": "Student profile created",
                "profile": {"student_id": student_id},
            }), 201

        if role == "guardian":
            username = required_text(data, "username", "Guardian username").lower()
            student_id = required_text(data, "student_id", "Student ID")
            if username in personal_info.guardians:
                return jsonify({"error": "That guardian username is already in use"}), 409
            if student_id not in personal_info.profiles:
                return jsonify({"error": "Student profile not found"}), 404
            personal_info.guardians[username] = {
                "name": required_text(data, "name", "Name").strip().title(),
                "student ID": student_id,
            }
            return jsonify({
                "message": "Guardian profile created",
                "profile": {"username": username},
            }), 201

        if role == "tutor":
            username = required_text(data, "username", "Tutor username").lower()
            if username in tutor_profiles.tutors:
                return jsonify({"error": "That tutor username is already in use"}), 409
            subjects = required_text(data, "subjects", "Subject")
            time_availability = required_text(
                data, "time_availability", "Time availability"
            )
            tutor_profiles.tutors[username] = {
                "name": required_text(data, "name", "Name").lower(),
                "subjects": subjects,
                "experience": bounded_int(
                    data, "experience", "Experience", 1, 10
                ),
                "price": bounded_int(data, "price", "Price", 15, 100),
                "time availability": time_availability,
            }
            return jsonify({
                "message": "Tutor profile created",
                "profile": {"username": username},
            }), 201

        return jsonify({"error": "Choose student, guardian, or tutor"}), 400
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@app.get("/profiles")
def list_profiles():
    return jsonify({
        "students": personal_info.profiles,
        "guardians": personal_info.guardians,
        "tutors": tutor_profiles.tutors,
    })


@app.post("/sessions")
def create_session():
    data = form_or_json()
    try:
        tutor_username = required_text(
            data, "tutor_username", "Tutor username"
        ).lower()
        if tutor_username not in tutor_profiles.tutors:
            return jsonify({"error": "Tutor profile not found"}), 404

        subject = required_text(data, "subject", "Subject")
        date_text = required_text(data, "date", "Date")
        time_text = required_text(data, "time", "Time")
        price = bounded_int(data, "price", "Price", 15, 100)

        try:
            session_date = datetime.strptime(date_text, "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Date must use YYYY-MM-DD format"}), 400

        try:
            datetime.strptime(time_text, "%H:%M")
        except ValueError:
            return jsonify({"error": "Time must use HH:MM format"}), 400

        session = {
            "subject": subject,
            "date": session_date,
            "time": time_text,
            "price": price,
        }
        tutor_sessions.sessions.setdefault(tutor_username, []).append(session)
        return jsonify({
            "message": "Session created",
            "session": {
                "tutor_username": tutor_username,
                "subject": subject,
                "date": session_date.strftime("%m/%d/%Y"),
                "time": time_text,
                "price": price,
            },
        }), 201
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@app.get("/sessions")
def list_sessions():
    subject = request.args.get("subject", "").strip().casefold()
    results = []
    for tutor_username, sessions in tutor_sessions.sessions.items():
        for session in sessions:
            if subject and session["subject"].strip().casefold() != subject:
                continue
            results.append({
                "tutor_username": tutor_username,
                "subject": session["subject"],
                "date": serialize_datetime_values(session["date"]),
                "time": serialize_datetime_values(session["time"]),
                "price": session["price"],
            })
    return jsonify({"sessions": results})


if __name__ == "__main__":
    app.run(debug=True)
