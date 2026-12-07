from app import app

def test_home_page_shows_tutor_search_form():
    response = app.test_client().get("/")

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert 'id="tutor-search-form"' in page
    assert 'name="subject"' in page
    assert 'name="day"' in page
    assert 'name="time"' in page

def test_subject_day_and_time_search_returns_exact_match():
    response = app.test_client().get(
        "/tutors?subject=Mathematics&day=Monday&time=4%3A00+PM"
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "tutors": ["Ana — Mathematics — Monday — 4:00 PM"]
    }

def test_missing_subject_returns_json_error():
    response = app.test_client().get("/tutors?subject=&day=Monday&time=4%3A00+PM")

    assert response.status_code == 400
    assert response.get_json() == {"error": "Enter a subject"}

def test_no_matching_tutors_returns_json_message():
    response = app.test_client().get(
        "/tutors?subject=History&day=Monday&time=4%3A00+PM"
    )

    assert response.status_code == 200
    assert response.get_json() == {
         "message": "No tutors found for History on Monday at 4:00 PM",
         "tutors": []
    }

def test_subject_and_day_dropdowns_are_rendered():
    response = app.test_client().get("/")
    page = response.get_data(as_text=True)

    assert '<select id="subject"' in page
    assert '<select id="day"' in page
    for subject in ("Math", "Science", "Language", "History", "Economics", "Art"):
        assert f'<option value="{subject}">{subject}</option>' in page
    for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
        assert f'<option value="{day}">{day}</option>' in page

def test_tutor_profile_and_session_creation_work():
    client = app.test_client()

    tutor_response = client.post("/profiles", json={
        "role": "tutor",
        "username": "test_tutor",
        "name": "Test Tutor",
        "subjects": "Math",
        "experience": 4,
        "price": 35,
        "time_availability": "16:00",
    })
    assert tutor_response.status_code == 201

    session_response = client.post("/sessions", json={
        "tutor_username": "test_tutor",
        "subject": "Math",
        "date": "2027-01-04",
        "time": "16:00",
        "price": 35,
    })
    assert session_response.status_code == 201

    search_response = client.get("/tutors?subject=Math&day=Monday&time=4%3A00+PM")
    assert search_response.status_code == 200
    assert "test_tutor" in search_response.get_json()["tutors"][0]
