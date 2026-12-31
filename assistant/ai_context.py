from datetime import datetime
from lms import parse_due_date


def build_academic_context(activities, source="unknown"):
    now = datetime.now()

    context = {
        "data_source": source,
        "generated_at": now.isoformat(),
        "total_activities": len(activities),
        "courses": [],
        "assignments": 0,
        "quizzes": 0,
        "submitted": 0,
        "urgent": 0,
        "due_soon": 0,
        "pending": 0,
        "overdue": 0,
        "next_activity": None,
        "activities": []
    }

    courses = set()
    upcoming = []

    for activity in activities:
        course = activity.get("course", "Unknown")
        kind = activity.get("type", "unknown")
        category = activity.get("category", "pending")

        courses.add(course)

        if kind == "assignment":
            context["assignments"] += 1

        elif kind == "quiz":
            context["quizzes"] += 1

        if category in (
            "submitted", "urgent", "due_soon",
            "pending", "overdue"
        ):
            context[category] += 1

        item = {
            "course": course,
            "title": activity.get("title"),
            "type": kind,
            "due_date": activity.get("due_date"),
            "category": category
        }

        context["activities"].append(item)

        due = parse_due_date(
            activity.get("due_date", "Not found")
        )

        if (
            category != "submitted"
            and due is not None
            and due >= now
        ):
            upcoming.append((due, item))

    context["courses"] = sorted(courses)

    if upcoming:
        context["next_activity"] = min(
            upcoming,
            key=lambda x: x[0]
        )[1]

    return context
