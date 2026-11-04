from datetime import datetime, timedelta


def estimate_study_minutes(item):
    activity_type = item.get(
        "type",
        "activity"
    )

    category = item.get(
        "category",
        "pending"
    )

    if activity_type == "quiz":
        minutes = 60

    elif activity_type == "assignment":
        minutes = 90

    else:
        minutes = 45

    if category == "overdue":
        minutes += 45

    elif category == "urgent":
        minutes += 30

    elif category == "due_soon":
        minutes += 15

    return minutes


def priority_value(item):
    priorities = {
        "overdue": 0,
        "urgent": 1,
        "due_soon": 2,
        "pending": 3
    }

    return priorities.get(
        item.get("category"),
        9
    )


def create_study_plan(
    activities,
    availability,
    parse_due_date,
    max_items=5
):
    if not availability:
        return []

    today = datetime.now().date()

    start_time = datetime.combine(
        today,
        availability["start_time"]
    )

    end_time = datetime.combine(
        today,
        availability["end_time"]
    )

    if end_time <= start_time:
        return []

    candidates = []

    for item in activities:
        if item.get("category") == "submitted":
            continue

        due = parse_due_date(
            item.get("due_date")
        )

        if due is None:
            continue

        candidates.append(item)

    candidates.sort(
        key=lambda item: (
            priority_value(item),
            parse_due_date(
                item.get("due_date")
            )
        )
    )

    plan = []
    current_time = start_time

    for item in candidates:
        if len(plan) >= max_items:
            break

        minutes = estimate_study_minutes(
            item
        )

        session_end = (
            current_time
            + timedelta(minutes=minutes)
        )

        if session_end > end_time:
            remaining_minutes = int(
                (
                    end_time
                    - current_time
                ).total_seconds()
                / 60
            )

            if remaining_minutes < 30:
                break

            minutes = remaining_minutes
            session_end = end_time

        plan.append(
            {
                "activity": item,
                "start": current_time,
                "end": session_end,
                "minutes": minutes
            }
        )

        current_time = (
            session_end
            + timedelta(minutes=15)
        )

        if current_time >= end_time:
            break

    return plan


def format_time(value):
    return value.strftime(
        "%I:%M %p"
    ).lstrip("0")
