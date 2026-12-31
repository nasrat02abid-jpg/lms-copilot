from datetime import datetime, timedelta


def get_demo_activities():
    now = datetime.now()

    samples = [
        (
            "FL-26-CS337-CA",
            "Demo Data Science Assignment",
            "assignment",
            1
        ),
        (
            "FL-26-CS252-CE",
            "Demo Data Structures Quiz",
            "quiz",
            2
        ),
        (
            "FL-26-MT221-CE",
            "Demo Linear Algebra Assignment",
            "assignment",
            3
        ),
        (
            "FL-26-CS210-CE",
            "Demo COAL Quiz",
            "quiz",
            4
        ),
        (
            "FL-26-SE242-CB",
            "Demo Software Engineering Assignment",
            "assignment",
            5
        )
    ]

    activities = []

    for course, title, kind, days in samples:
        due = now + timedelta(days=days)

        activities.append({
            "course": course,
            "title": title,
            "type": kind,
            "due_date": due.strftime(
                "%A, %d %B %Y, %I:%M %p"
            ),
            "status": "Not submitted",
            "url": "",
            "is_demo": True
        })

    return activities
