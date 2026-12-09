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

    # TIME FILTER
    match = re.search(
        r"(?:in\s+the\s+)?next\s+(\d+)\s+days?",
        command
    )

    if match:
        result["time_filter"] = "next_n_days"
        result["days_ahead"] = int(match.group(1))

    elif "before monday" in command:
        result["time_filter"] = "before_monday"

    elif "weekend" in command:
        result["time_filter"] = "weekend"

    elif "today" in command:
        result["time_filter"] = "today"

    elif "tomorrow" in command:
        result["time_filter"] = "tomorrow"

    elif "next week" in command:
        result["time_filter"] = "next_week"

    elif "this week" in command:
        result["time_filter"] = "this_week"

    # STATUS FILTER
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

    # SHOW COMPLETED TASKS
    completed_list_phrases = [
        "show my completed tasks",
        "show completed tasks",
        "what have i completed",
        "completed activities",
        "completed work"
    ]

    if any(
        phrase in command
        for phrase in completed_list_phrases
    ):
        result["intent"] = "show_completed"
        return result

    # UNDO COMPLETED TASK
    undo_phrases = [
        "undo completed",
        "undo completion",
        "mark incomplete",
        "not completed",
        "remove from completed"
    ]

    if any(
        phrase in command
        for phrase in undo_phrases
    ):
        result["intent"] = "undo_completed"
        return result

    # COMPLETE ACTIVITY
    complete_phrases = [
        "i completed",
        "i finished",
        "i did",
        "is completed",
        "is finished",
        "done with",
        "mark as completed",
        "mark completed"
    ]

    if any(
        phrase in command
        for phrase in complete_phrases
    ):
        result["intent"] = "complete_activity"
        return result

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

    # COUNT ACTIVITIES
    if any(
        phrase in command
        for phrase in [
            "how many",
            "number of",
            "count"
        ]
    ):
        result["intent"] = "count_activities"
        return result

    # NEXT ACTIVITY
    if any(
        phrase in command
        for phrase in [
            "next assignment",
            "next quiz",
            "next activity",
            "next deadline",
            "closest deadline",
            "nearest deadline",
            "next due"
        ]
    ):
        result["intent"] = "next_activity"
        return result

    # UPCOMING ACTIVITIES
    if any(
        phrase in command
        for phrase in [
            "what do i have",
            "do i have anything",
            "what is coming up",
            "what's coming up",
            "show me what i have"
        ]
    ):
        result["intent"] = "check_activities"
        return result

    # GENERAL ACTIVITY COMMANDS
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
