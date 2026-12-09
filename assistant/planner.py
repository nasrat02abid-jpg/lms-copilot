from datetime import datetime, timedelta


def estimate_study_minutes(item):
    activity_type = (
        item.get("type") or "activity"
    ).lower()

    category = (
        item.get("category") or "pending"
    ).lower()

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


def priority_score(item, parse_due_date):
    category = (
        item.get("category") or "pending"
    ).lower()

    category_scores = {
        "overdue": 1000,
        "urgent": 800,
        "due_soon": 600,
        "pending": 300
    }

    score = category_scores.get(
        category,
        100
    )

    due = parse_due_date(
        item.get("due_date")
    )

    if due:
        now = datetime.now()

        hours_left = (
            due - now
        ).total_seconds() / 3600

        if hours_left < 0:
            score += 500
        elif hours_left <= 24:
            score += 300
        elif hours_left <= 72:
            score += 200
        elif hours_left <= 168:
            score += 100

    activity_type = (
        item.get("type") or ""
    ).lower()

    if activity_type == "quiz":
        score += 40
    elif activity_type == "assignment":
        score += 30

    return score


def create_study_plan(
    activities,
    availability,
    parse_due_date,
    max_items=6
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
        category = (
            item.get("category") or ""
        ).lower()

        if category == "submitted":
            continue

        due = parse_due_date(
            item.get("due_date")
        )

        if due is None:
            continue

        candidates.append(item)

    candidates.sort(
        key=lambda item: (
            -priority_score(
                item,
                parse_due_date
            ),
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

        if current_time >= end_time:
            break

        minutes = estimate_study_minutes(
            item
        )

        remaining_minutes = int(
            (
                end_time
                - current_time
            ).total_seconds()
            / 60
        )

        if remaining_minutes < 30:
            break

        actual_minutes = min(
            minutes,
            remaining_minutes
        )

        session_end = (
            current_time
            + timedelta(
                minutes=actual_minutes
            )
        )

        plan.append(
            {
                "activity": item,
                "start": current_time,
                "end": session_end,
                "minutes": actual_minutes,
                "recommended_minutes": minutes,
                "priority_score": priority_score(
                    item,
                    parse_due_date
                )
            }
        )

        current_time = (
            session_end
            + timedelta(minutes=15)
        )

    return plan


def format_time(value):
    return value.strftime(
        "%I:%M %p"
    ).lstrip("0")
