from datetime import datetime, timedelta, timezone


def get_demo_courses():
    return [
        {
            "external_id": "101",
            "course_name": "Introduction to Data Science",
            "course_code": "CS337"
        },
        {
            "external_id": "102",
            "course_name": "Data Structures",
            "course_code": "CS252"
        },
        {
            "external_id": "103",
            "course_name": "Linear Algebra",
            "course_code": "MT221"
        },
        {
            "external_id": "104",
            "course_name": "Software Engineering",
            "course_code": "SE242"
        },
        {
            "external_id": "105",
            "course_name": "Computer Organization",
            "course_code": "CS210"
        }
    ]


def get_demo_assignments(course_id: str):
    now = datetime.now(timezone.utc)

    assignments = [
        {
            "external_id": "201",
            "course_id": "101",
            "title": "NumPy and Pandas Assignment",
            "description": "Practice arrays and dataframes.",
            "due_date": now + timedelta(days=2),
            "status": "pending"
        },
        {
            "external_id": "202",
            "course_id": "102",
            "title": "Stack and Queue Assignment",
            "description": "Implement stacks and queues.",
            "due_date": now + timedelta(days=3),
            "status": "pending"
        },
        {
            "external_id": "203",
            "course_id": "103",
            "title": "Matrix Operations",
            "description": "Practice matrix calculations.",
            "due_date": now + timedelta(days=4),
            "status": "submitted"
        }
    ]

    return [
        item for item in assignments
        if item["course_id"] == course_id
    ]


def get_demo_quizzes(course_id: str):
    now = datetime.now(timezone.utc)

    quizzes = [
        {
            "external_id": "301",
            "course_id": "101",
            "title": "Data Science Quiz",
            "due_date": now + timedelta(days=1),
            "status": "pending",
            "time_limit_minutes": 30,
            "attempts_allowed": 1
        },
        {
            "external_id": "302",
            "course_id": "105",
            "title": "Binary and Hexadecimal Quiz",
            "due_date": now + timedelta(days=5),
            "status": "pending",
            "time_limit_minutes": 20,
            "attempts_allowed": 2
        }
    ]

    return [
        item for item in quizzes
        if item["course_id"] == course_id
    ]