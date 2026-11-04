import re


def detect_intent(command):
    command = command.lower().strip()

    result = {
        "intent": "unknown",
        "course": None,
        "filter": None,
        "activity_type": None,
        "time_filter": None,
        "days_ahead": None
    }

    # COURSE
    if "data science" in command:
        result["course"] = "data science"

    elif "data structure" in command:
        result["course"] = "data structure"

    elif "linear algebra" in command:
        result["course"] = "linear algebra"

    elif "software engineering" in command:
        result["course"] = "software engineering"

    elif (
        "assembly" in command
        or "computer organization" in command
        or "coal" in command
    ):
        result["course"] = "computer organization"

    # ACTIVITY TYPE
    if "quiz" in command or "quizzes" in command:
        result["activity_type"] = "quiz"

    elif "assignment" in command or "assignments" in command:
        result["activity_type"] = "assignment"

    elif (
        "activity" in command
        or "activities" in command
        or "task" in command
        or "tasks" in command
        or "work" in command
    ):
        result["activity_type"] = "all"

    # TIME
    match = re.search(
        r"(?:in\s+the\s+)?next\s+(\d+)\s+days?",
        command
    )

    if match:
        result["time_filter"] = "next_n_days"
        result["days_ahead"] = int(match.group(1))

    elif "before monday" in command:
        result["time_filter"] = "before_monday"

    elif (
        "this weekend" in command
        or "weekend" in command
    ):
        result["time_filter"] = "weekend"

    elif "today" in command:
        result["time_filter"] = "today"

    elif "tomorrow" in command:
        result["time_filter"] = "tomorrow"

    elif "next week" in command:
        result["time_filter"] = "next_week"

    elif "this week" in command:
        result["time_filter"] = "this_week"

    # STATUS
    if "overdue" in command:
        result["filter"] = "overdue"

    elif "urgent" in command:
        result["filter"] = "urgent"

    elif "submitted" in command:
        result["filter"] = "submitted"

    elif "pending" in command:
        result["filter"] = "pending"

    elif "due soon" in command:
        result["filter"] = "due_soon"

    # STUDY PLAN
    planner_phrases = [
        "make my study plan",
        "create my study plan",
        "plan my study",
        "study plan",
        "plan my next",
        "plan my next days",
        "make a study plan",
        "make study plan",
        "what should i study first second and third"
    ]

    if any(
        phrase in command
        for phrase in planner_phrases
    ):
        result["intent"] = "study_plan"
        return result

    # STUDY PRIORITY
    priority_phrases = [
        "what should i focus on",
        "what should i study",
        "what should i do today",
        "most important task",
        "most urgent task",
        "what should i do first",
        "what is important"
    ]

    if any(
        phrase in command
        for phrase in priority_phrases
    ):
        result["intent"] = "study_priority"
        return result

    # COURSE WORKLOAD
    workload_phrases = [
        "which course has the most work",
        "which subject has the most work",
        "most assignments",
        "most quizzes",
        "busiest course"
    ]

    if any(
        phrase in command
        for phrase in workload_phrases
    ):
        result["intent"] = "course_workload"
        return result

    # COUNT
    count_words = [
        "how many",
        "number of",
        "count"
    ]

    if any(
        phrase in command
        for phrase in count_words
    ):
        result["intent"] = "count_activities"
        return result

    # NEXT ACTIVITY
    next_phrases = [
        "next assignment",
        "next quiz",
        "next activity",
        "next deadline",
        "closest deadline",
        "nearest deadline",
        "next due"
    ]

    if any(
        phrase in command
        for phrase in next_phrases
    ):
        result["intent"] = "next_activity"
        return result

    # GENERAL UPCOMING
    upcoming_phrases = [
        "what do i have",
        "do i have anything",
        "what is coming up",
        "what's coming up",
        "show me what i have"
    ]

    if any(
        phrase in command
        for phrase in upcoming_phrases
    ):
        result["intent"] = "check_activities"
        return result

    # GENERAL ACTIVITY SEARCH
    activity_words = [
        "assignment",
        "assignments",
        "quiz",
        "quizzes",
        "activity",
        "activities",
        "task",
        "tasks",
        "work",
        "deadline",
        "deadlines",
        "due",
        "coming up"
    ]

    if any(
        word in command
        for word in activity_words
    ):
        result["intent"] = "check_activities"
        return result

    return result
