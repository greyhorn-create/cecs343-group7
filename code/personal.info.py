import check_input
from datetime import datetime


profiles = {}

def get_available_time():
    while True:
        time_input = input("Enter your available time (HH:MM, 08:00–17:00): ")

        try:
            available_time = datetime.strptime(time_input, "%H:%M").time()

            if datetime.strptime("08:00", "%H:%M").time() <= available_time <= datetime.strptime("17:00", "%H:%M").time():
                return available_time
            else:
                print("Please enter a time between 08:00 and 17:00.")
        except ValueError:
            print("Please enter a valid time in HH:MM format.")


def enter_profile():
    student_id = input("Enter your student ID: ").strip()

    # This inner dictionary stores the student's profile information.
    student_profile = {
        "name": input("Enter your full name: ").lower(),
        "subjects": input("Enter your subjects: "),
        "grade level": check_input.get_int_range("Enter your grade level: ",6,12), # for testing purposes i chose middle school - highschool
        "academic goals": input(
            "Enter your academic goals (press Enter to leave blank): "
        ),
        "areas of difficulty": input("Enter your areas of difficulty: "),
        "preferred learning methods": input(
            "Enter your preferred learning methods: "
        ),
        "tutoring objectives": input("Enter your tutoring objectives: "),
        "time availability": get_available_time(),
    }

    # Store the inner dictionary in the outer dictionary using the student ID.
    profiles[student_id] = student_profile
    print("\nYour profile data is stored.")

    return student_id


def view_profile(signed_in_student_id, profile_owner_id):
    # Only let a student view their own profile.
    if signed_in_student_id != profile_owner_id:
        print("Profile unavailable.")
        return

    if profile_owner_id not in profiles:
        print("Profile unavailable.")
        return

    student_profile = profiles[profile_owner_id]

    print("\nYour profile data is stored.")

    if student_profile["academic goals"] == "":
        print("No academic goals are listed.")

    print("\nStudent profile:")
    for field, answer in student_profile.items():
        if field == "time availability":
            continue
        if answer:
            print(f"{field.title()}: {answer}")
        elif field != "academic goals":
            print(f"{field.title()}: Not provided")
    print(
        f"Your chosen time: "
        f"{student_profile['time availability'].strftime('%H:%M')}"
    )


guardians= {}

def create_guardian_profile():
    while True:
        guardian_username = input(
            "/nCreate a guardian username: "
        ).strip().lower()

        if guardian_username not in guardians:
            break

        print("That username is already taken. Please choose another.")

    student_id = input("Enter the student's ID to link to: ").strip()

    if student_id not in profiles:
        print("Student profile not found.")
        return

    guardian_profile = {
        "name": input("Enter your name: ").strip().title(),
        "student ID": student_id
    }

    guardians[guardian_username] = guardian_profile
    print("Guardian profile created.")
    print(f"Linked student ID: {guardians[guardian_username]['student ID']}")

    return guardian_username
