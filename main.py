from playwright.sync_api import sync_playwright
from datetime import datetime, timedelta

from intent import detect_intent
from assistant.nlp import natural_to_command
from assistant.change_tracker import compare_and_save_snapshot, print_changes
from voice import listen, speak
from assistant.availability import (
    parse_availability,
    format_availability
)
from assistant.memory import (
    mark_task_completed,
    get_completed_tasks,
    is_task_completed,
    undo_task_completed,
    save_availability,
    get_latest_availability
)
from assistant.planner import create_study_plan
CURRENT_AVAILABILITY = None

from lms import (
    login,
    get_courses,
    get_assignments,
    get_assignment_details,
    get_quizzes,
    get_quiz_details,
    classify_assignment,
    classify_quiz,
    parse_due_date
)
COURSE_ALIASES = {
    "data structure": [
        "FL-26-CS210-CE",
        "data structure",
        "data structures"
    ],

    "computer organization": [
        "FL-26-CS252-CE",
        "computer organization",
        "assembly",
        "coal"
    ],

    "data science": [
        "FL-26-CS337-CA",
        "introduction to data science",
        "data science"
    ],

    "linear algebra": [
        "FL-26-MT221-CE",
        "linear algebra"
    ],

    "software engineering": [
        "FL-26-SE242-CB",
        "software engineering"
    ]
}


# ==========================================================
# DISPLAY HELPERS
# ==========================================================

def show_activity(item):
    print("\n--------------------------------------")
    print(f"📚 Course: {item['course']}")
    print(f"📌 Type: {item['type'].title()}")
    print(f"📝 Title: {item['title']}")
    print(f"📅 Due: {item['due_date']}")
    print(f"📍 Status: {item['status']}")
    print(f"⚡ Category: {item['category']}")


def activity_to_speech(item):
    return (
        f"{item['title']}, "
        f"a {item['type']} for {item['course']}. "
        f"It is due {item['due_date']}."
    )


def format_time(dt):
    return dt.strftime("%I:%M %p").lstrip("0")
def course_matches(
    item_course,
    requested_course
):
    if not requested_course:
        return True

    item_course = item_course.lower().strip()
    requested_course = requested_course.lower().strip()

    # Direct name match
    if requested_course in item_course:
        return True

    # Match LMS course code
    aliases = COURSE_ALIASES.get(
        requested_course,
        []
    )

    for alias in aliases:
        if alias.lower() in item_course:
            return True

    return False




# ==========================================================
# COLLECT LMS DATA
# ==========================================================

def collect_all_activities(page):
    courses = get_courses(page)
    all_activities = []

    print("\n🔍 Checking LMS courses...")

    for course in courses:
        print(f"\n📘 Checking {course['name']}")

        assignments = get_assignments(page, course)

        for assignment in assignments:
            details = get_assignment_details(
                page,
                assignment,
                course["name"]
            )

            details["category"] = classify_assignment(details)
            all_activities.append(details)

        quizzes = get_quizzes(page, course)

        for quiz in quizzes:
            details = get_quiz_details(
                page,
                quiz,
                course["name"]
            )

            details["category"] = classify_quiz(details)
            all_activities.append(details)

    all_activities.sort(
        key=lambda x: (
            parse_due_date(x["due_date"]) is None,
            parse_due_date(x["due_date"]) or datetime.max
        )
    )

    return all_activities


# ==========================================================
# DATE FILTERS
# ==========================================================

def is_today(date_value):
    if date_value is None:
        return False

    return date_value.date() == datetime.now().date()


def is_tomorrow(date_value):
    if date_value is None:
        return False

    tomorrow = datetime.now().date() + timedelta(days=1)
    return date_value.date() == tomorrow


def is_this_week(date_value):
    if date_value is None:
        return False

    today = datetime.now().date()
    end = today + timedelta(days=(6 - today.weekday()))

    return today <= date_value.date() <= end


def is_next_week(date_value):
    if date_value is None:
        return False

    today = datetime.now().date()
    days_until_next_monday = 7 - today.weekday()
    next_monday = today + timedelta(days=days_until_next_monday)
    next_sunday = next_monday + timedelta(days=6)

    return next_monday <= date_value.date() <= next_sunday


def is_next_n_days(date_value, days):
    if date_value is None:
        return False

    now = datetime.now()
    end = now + timedelta(days=days)

    return now <= date_value <= end


def is_before_monday(date_value):
    if date_value is None:
        return False

    now = datetime.now()
    days_until_monday = 7 - now.weekday()
    next_monday = now + timedelta(days=days_until_monday)

    monday_start = next_monday.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    return now <= date_value < monday_start


def is_weekend(date_value):
    if date_value is None:
        return False

    today = datetime.now().date()
    weekday = today.weekday()

    if weekday <= 4:
        saturday = today + timedelta(days=(5 - weekday))
        sunday = saturday + timedelta(days=1)

    elif weekday == 5:
        saturday = today
        sunday = today + timedelta(days=1)

    else:
        saturday = today - timedelta(days=1)
        sunday = today

    return saturday <= date_value.date() <= sunday


def filter_by_time(
    activities,
    time_filter,
    days_ahead=None
):
    if not time_filter:
        return activities

    results = []

    for item in activities:
        due = parse_due_date(item["due_date"])

        if not due:
            continue

        if time_filter == "today" and is_today(due):
            results.append(item)

        elif time_filter == "tomorrow" and is_tomorrow(due):
            results.append(item)

        elif time_filter == "this_week" and is_this_week(due):
            results.append(item)

        elif time_filter == "next_week" and is_next_week(due):
            results.append(item)

        elif (
            time_filter == "before_monday"
            and is_before_monday(due)
        ):
            results.append(item)

        elif (
            time_filter == "weekend"
            and is_weekend(due)
        ):
            results.append(item)

        elif (
            time_filter == "next_n_days"
            and days_ahead is not None
            and is_next_n_days(due, days_ahead)
        ):
            results.append(item)

    return results


# ==========================================================
# SUMMARY
# ==========================================================

def get_summary_data(activities):
    summary = {
        "urgent": [],
        "due_soon": [],
        "pending": [],
        "overdue": [],
        "submitted": []
    }

    for item in activities:
        category = item["category"]

        if category in summary:
            summary[category].append(item)
        else:
            summary["pending"].append(item)

    return summary


def show_summary(
    activities,
    voice=False
):
    summary = get_summary_data(activities)

    assignments = [
        x for x in activities
        if x["type"] == "assignment"
    ]

    quizzes = [
        x for x in activities
        if x["type"] == "quiz"
    ]

    print("\n======================================")
    print("             LMS COPILOT")
    print("======================================")
    print(f"📝 Assignments: {len(assignments)}")
    print(f"🧠 Quizzes: {len(quizzes)}")
    print(f"🔴 Urgent: {len(summary['urgent'])}")
    print(f"🟠 Due Soon: {len(summary['due_soon'])}")
    print(f"🟡 Pending: {len(summary['pending'])}")
    print(f"❌ Overdue: {len(summary['overdue'])}")
    print(f"✅ Submitted: {len(summary['submitted'])}")

    now = datetime.now()

    active = [
        x for x in activities
        if x["category"] != "submitted"
        and parse_due_date(x["due_date"]) is not None
        and parse_due_date(x["due_date"]) >= now
    ]

    nearest = None

    if active:
        nearest = min(
            active,
            key=lambda x: parse_due_date(x["due_date"])
        )

        print("\n🎯 NEXT ACTIVITY")
        print("--------------------------------------")
        print(f"Type: {nearest['type'].title()}")
        print(f"Course: {nearest['course']}")
        print(f"Title: {nearest['title']}")
        print(f"Due: {nearest['due_date']}")

    print("======================================")

    if voice:
        message = (
            f"You have {len(assignments)} assignments "
            f"and {len(quizzes)} quizzes. "
            f"{len(summary['urgent'])} are urgent, "
            f"{len(summary['due_soon'])} are due soon, "
            f"and {len(summary['overdue'])} are overdue."
        )

        if nearest:
            message += (
                f" Your next activity is "
                f"{nearest['title']} "
                f"for {nearest['course']}."
            )

        speak(message)


# ==========================================================
# NEXT ACTIVITY
# ==========================================================

def handle_next_activity(
    activities,
    intent_data,
    voice=False
):
    now = datetime.now()

    results = [
        x for x in activities
        if x["category"] != "submitted"
        and parse_due_date(x["due_date"]) is not None
        and parse_due_date(x["due_date"]) >= now
    ]

    activity_type = intent_data.get("activity_type")
    course = intent_data.get("course")

    if activity_type and activity_type != "all":
        results = [
            x for x in results
            if x["type"] == activity_type
        ]

    if course:
        rresults = [
        x for x in results
        if course_matches(
            x["course"],
            course
        )
    ] 
    if not results:
        message = "I could not find any upcoming activity."
        print(f"\n✅ {message}")

        if voice:
            speak(message)

        return

    nearest = min(
        results,
        key=lambda x: parse_due_date(x["due_date"])
    )

    print("\n🎯 NEXT ACTIVITY")
    show_activity(nearest)

    message = (
        "Your next activity is "
        + activity_to_speech(nearest)
    )

    if voice:
        speak(message)
    else:
        print(f"\n🤖 {message}")


# ==========================================================
# STUDY PRIORITY
# ==========================================================

def handle_study_priority(
    activities,
    intent_data,
    voice=False
):
    results = [
        x for x in activities
        if x["category"] != "submitted"
        and parse_due_date(
            x["due_date"]
        ) is not None
    ]

    time_filter = intent_data.get(
        "time_filter"
    )

    days_ahead = intent_data.get(
        "days_ahead"
    )

    time_filter = intent_data.get(
        "time_filter"
    )

    days_ahead = intent_data.get(
        "days_ahead"
    )

    if time_filter:
        results = filter_by_time(
            results,
            time_filter,
            days_ahead
        )

    if not results:
        message = (
            "You do not have any matching "
            "activities to focus on."
        )

        print(f"\n✅ {message}")

        if voice:
            speak(message)

        return

    priority_order = {
        "overdue": 0,
        "urgent": 1,
        "due_soon": 2,
        "pending": 3
    }

    results.sort(
        key=lambda x: (
            priority_order.get(
                x["category"],
                9
            ),
            parse_due_date(
                x["due_date"]
            )
        )
    )

    top = results[0]

    print("\n🎯 STUDY PRIORITY")
    show_activity(top)

    message = (
        f"You should focus first on "
        f"{top['title']} "
        f"for {top['course']}. "
        f"It is a {top['type']} "
        f"and it is due {top['due_date']}."
    )

    print(f"\n🤖 {message}")

    if voice:
        speak(message)


# ==========================================================
# COURSE WORKLOAD
# ==========================================================

def handle_course_workload(
    activities,
    voice=False
):
    active = [
        x for x in activities
        if x["category"] != "submitted"
    ]

    if not active:
        message = "You currently have no active coursework."
        print(f"\n✅ {message}")

        if voice:
            speak(message)

        return

    workload = {}

    for item in active:
        course = item["course"]
        workload[course] = workload.get(course, 0) + 1

    busiest_course = max(
        workload,
        key=workload.get
    )

    count = workload[busiest_course]

    print("\n📊 COURSE WORKLOAD")
    print("--------------------------------------")

    sorted_courses = sorted(
        workload.items(),
        key=lambda x: x[1],
        reverse=True
    )

    for course, total in sorted_courses:
        print(
            f"{course}: "
            f"{total} active activities"
        )

    message = (
        f"{busiest_course} currently has "
        f"the most work with "
        f"{count} active activities."
    )

    print(f"\n🤖 {message}")

    if voice:
        speak(message)


# ==========================================================
# COUNT ACTIVITIES
# ==========================================================

def handle_count_activities(
    activities,
    intent_data,
    voice=False
):
    results = activities.copy()

    activity_type = intent_data.get("activity_type")
    course = intent_data.get("course")
    time_filter = intent_data.get("time_filter")
    days_ahead = intent_data.get("days_ahead")
    category_filter = intent_data.get("filter")

    if activity_type and activity_type != "all":
        results = [
            x for x in results
            if x["type"] == activity_type
        ]

    if course:
        results = [
        x for x in results
        if course_matches(
            x["course"],
            course
        )
    ]

    if category_filter:
        if category_filter == "pending":
            results = [
                x for x in results
                if x["category"] in [
                    "pending",
                    "due_soon",
                    "urgent"
                ]
            ]
        else:
            results = [
                x for x in results
                if x["category"] == category_filter
            ]

    if time_filter:
        results = filter_by_time(
            results,
            time_filter,
            days_ahead
        )

    count = len(results)

    if activity_type == "quiz":
        noun = "quiz" if count == 1 else "quizzes"

    elif activity_type == "assignment":
        noun = (
            "assignment"
            if count == 1
            else "assignments"
        )

    else:
        noun = (
            "activity"
            if count == 1
            else "activities"
        )

    message = f"You have {count} {noun}"

    if time_filter == "today":
        message += " today"

    elif time_filter == "tomorrow":
        message += " tomorrow"

    elif time_filter == "this_week":
        message += " this week"

    elif time_filter == "next_week":
        message += " next week"

    elif time_filter == "weekend":
        message += " this weekend"

    elif time_filter == "before_monday":
        message += " before Monday"

    elif (
        time_filter == "next_n_days"
        and days_ahead
    ):
        message += (
            f" in the next "
            f"{days_ahead} days"
        )

    message += "."

    print(f"\n📊 {message}")

    if voice:
        speak(message)


# ==========================================================
# ACTIVITY SEARCH
# ==========================================================

def handle_activity_search(
    activities,
    intent_data,
    voice=False
):
    results = activities.copy()

    course = intent_data.get("course")
    activity_type = intent_data.get("activity_type")
    category_filter = intent_data.get("filter")
    time_filter = intent_data.get("time_filter")
    days_ahead = intent_data.get("days_ahead")

    if course:
        results = [
        x for x in results
        if course_matches(
            x["course"],
            course
        )
    ]

    if activity_type and activity_type != "all":
        results = [
            x for x in results
            if x["type"] == activity_type
        ]

    if category_filter:
        if category_filter == "pending":
            results = [
                x for x in results
                if x["category"] in [
                    "pending",
                    "due_soon",
                    "urgent"
                ]
            ]
        else:
            results = [
                x for x in results
                if x["category"] == category_filter
            ]

    results = filter_by_time(
        results,
        time_filter,
        days_ahead
    )

    if not results:
        message = "I found no matching activities."
        print(f"\n❌ {message}")

        if voice:
            speak(message)

        return

    print(
        f"\n✅ Found "
        f"{len(results)} matching activities."
    )

    for item in results:
        show_activity(item)

    if voice:
        if len(results) == 1:
            speak(
                "I found one activity. "
                + activity_to_speech(results[0])
            )

        else:
            speak(
                f"I found "
                f"{len(results)} activities."
            )

            for item in results[:5]:
                speak(
                    activity_to_speech(item)
                )

            if len(results) > 5:
                speak(
                    f"There are "
                    f"{len(results) - 5} "
                    f"more activities shown "
                    f"on the screen."
                )


# ==========================================================
# STUDY PLAN HELPERS
# ==========================================================

def estimate_study_minutes(item):
    activity_type = item["type"]
    category = item["category"]

    if activity_type == "quiz":
        minutes = 60

    elif activity_type == "assignment":
        minutes = 90

    else:
        minutes = 45

    if category == "urgent":
        minutes += 30

    elif category == "overdue":
        minutes += 45

    elif category == "due_soon":
        minutes += 15

    return minutes


def rounded_next_hour():
    current_time = datetime.now()

    if current_time.minute > 0:
        return current_time.replace(
            minute=0,
            second=0,
            microsecond=0
        ) + timedelta(hours=1)

    return current_time.replace(
        second=0,
        microsecond=0
    )


# ==========================================================
# STUDY PLAN
# ==========================================================

def handle_study_plan(
    activities,
    intent_data,
    availability=None,
    voice=False
):
    results = [
        x for x in activities
        if x["category"] != "submitted"
        and parse_due_date(x["due_date"]) is not None
    ]

    time_filter = intent_data.get("time_filter")
    days_ahead = intent_data.get("days_ahead")
    course = intent_data.get("course")
    activity_type = intent_data.get("activity_type")

    if course:
        results = [
        x for x in results
        if course_matches(
            x["course"],
            course
        )
    ]

    if activity_type and activity_type != "all":
        results = [
            x for x in results
            if x["type"] == activity_type
        ]

    if time_filter:
        results = filter_by_time(
            results,
            time_filter,
            days_ahead
        )

    if not results:
        message = (
            "I could not find any activities "
            "for that study period."
        )

        print(f"\n✅ {message}")

        if voice:
            speak(message)

        return

    priority_order = {
        "overdue": 0,
        "urgent": 1,
        "due_soon": 2,
        "pending": 3
    }

    results.sort(
        key=lambda x: (
            priority_order.get(x["category"], 9),
            parse_due_date(x["due_date"])
        )
    )

    top_items = results[:5]
    current_time = rounded_next_hour()

    print("\n======================================")
    print("          📚 STUDY PLAN")
    print("======================================")

    schedule_items = []

    for index, item in enumerate(
        top_items,
        start=1
    ):
        minutes = estimate_study_minutes(item)

        start_time = current_time
        end_time = (
            start_time
            + timedelta(minutes=minutes)
        )

        schedule_items.append(
            {
                "item": item,
                "start": start_time,
                "end": end_time,
                "minutes": minutes
            }
        )

        print(f"\n{index}. {item['title']}")
        print(f"   📚 Course: {item['course']}")
        print(f"   📌 Type: {item['type'].title()}")
        print(f"   📅 Due: {item['due_date']}")
        print(f"   ⚡ Priority: {item['category']}")
        print(f"   ⏱ Study Time: {minutes} minutes")
        print(
            f"   🕒 Schedule: "
            f"{format_time(start_time)}"
            f" - "
            f"{format_time(end_time)}"
        )

        current_time = (
            end_time
            + timedelta(minutes=15)
        )

    print("\n======================================")

    total_minutes = sum(
        x["minutes"]
        for x in schedule_items
    )

    message = (
        f"I created a study plan with "
        f"{len(schedule_items)} priorities "
        f"and about {total_minutes} minutes "
        f"of study time."
    )

    if voice:
        spoken_plan = message + " "

        for index, schedule in enumerate(
            schedule_items[:3],
            start=1
        ):
            item = schedule["item"]

            spoken_plan += (
                f"Priority {index}, "
                f"{item['title']} "
                f"for {item['course']}, "
                f"from {format_time(schedule['start'])} "
                f"to {format_time(schedule['end'])}. "
            )

        speak(spoken_plan)

    else:
        print(f"\n🤖 {message}")

    if availability:

        plan = create_study_plan(
            results,
            availability,
            parse_due_date
        )

        if not plan:

            message = (
                "I found activities, but I could not "
                "fit them into your available study time."
            )

            print(f"\n⚠️ {message}")

            if voice:
                speak(message)

            return

        print("\n======================================")
        print("       📚 PERSONAL STUDY PLAN")
        print("======================================")

        for index, session in enumerate(
            plan,
            start=1
        ):
            item = session["activity"]

            start = session["start"].strftime(
                "%I:%M %p"
            ).lstrip("0")

            end = session["end"].strftime(
                "%I:%M %p"
            ).lstrip("0")

            print(
                f"\n{index}. {item['title']}"
            )

            print(
                f"   📚 Course: {item['course']}"
            )

            print(
                f"   📌 Type: {item['type'].title()}"
            )

            print(
                f"   ⚡ Priority: {item['category']}"
            )

            print(
                f"   ⏱ Study Time: "
                f"{session['minutes']} minutes"
            )

            print(
                f"   🕒 {start} - {end}"
            )

        print("\n======================================")

        if voice:
            speak(
                f"I created a study plan with "
                f"{len(plan)} study sessions."
            )

        return

def handle_complete_activity(
    command,
    activities,
    voice=False
):
    command_lower = command.lower()

    matches = []

    for item in activities:
        title = item.get(
            "title",
            ""
        )

        course = item.get(
            "course",
            ""
        )

        if (
            title.lower() in command_lower
            or command_lower in title.lower()
        ):
            matches.append(item)

    # If exact title was not found, try activity type/course
    if not matches:

        for item in activities:
            activity_type = item.get(
                "type",
                ""
            )

            if (
                activity_type
                and activity_type.lower()
                in command_lower
            ):
                matches.append(item)

    if not matches:
        message = (
            "I understood that you completed something, "
            "but I could not identify the LMS activity."
        )

        print(f"\n🤔 {message}")

        if voice:
            speak(message)

        return

    # Prefer active/non-submitted activity
    matches.sort(
        key=lambda item: (
            item.get("category") == "submitted"
        )
    )

    item = matches[0]

    mark_task_completed(
        item["title"],
        item["course"],
        item["type"]
    )

    message = (
        f"I marked {item['title']} "
        f"for {item['course']} as completed."
    )

    print(f"\n✅ {message}")

    if voice:
        speak(message)
    
# ==========================================================
# COMMAND PROCESSOR
# ==========================================================


def handle_show_completed(voice=False):
    tasks = get_completed_tasks()

    if not tasks:
        message = "You have no manually completed tasks saved."
        print(f"\n📭 {message}")

        if voice:
            speak(message)

        return

    print("\n======================================")
    print("       ✅ COMPLETED TASKS")
    print("======================================")

    for index, task in enumerate(tasks, start=1):
        print(f"\n{index}. {task['title']}")

        if task.get("course"):
            print(f"   📚 Course: {task['course']}")

        if task.get("activity_type"):
            print(
                f"   📌 Type: "
                f"{task['activity_type'].title()}"
            )

        print(
            f"   🕒 Completed: "
            f"{task['completed_at']}"
        )

    print("\n======================================")


def handle_undo_completed(command, voice=False):
    cleaned = command.lower()

    phrases = [
        "undo completed",
        "undo completion",
        "mark incomplete",
        "not completed",
        "remove from completed"
    ]

    for phrase in phrases:
        cleaned = cleaned.replace(phrase, "")

    cleaned = cleaned.strip()

    if not cleaned:
        message = (
            "Please tell me which completed "
            "task you want to undo."
        )

        print(f"\n🤔 {message}")

        if voice:
            speak(message)

        return

    removed = undo_task_completed(cleaned)

    if removed:
        message = (
            f"{removed} is no longer marked "
            f"as completed."
        )

        print(f"\n↩️ {message}")

    else:
        message = (
            f"I could not find a completed "
            f"task matching {cleaned}."
        )

        print(f"\n🤔 {message}")

    if voice:
        speak(message)


def process_command(
    command,
    activities,
    voice=False
):

    original_command = command

    command = natural_to_command(
        command
    )

    if command != original_command:
        print(
            f"\n🧠 Understood as: {command}"
        )

    global CURRENT_AVAILABILITY
    if not command:
        return True

    command_lower = command.lower().strip()

    if command_lower in [
        "exit",
        "quit",
        "close",
        "stop"
    ]:
        if voice:
            speak("LMS Copilot closed.")
        else:
            print("\n👋 LMS Copilot closed.")

        return False

    if command_lower in [
        "help",
        "commands"
    ]:
        print("""
Try questions like:

show my assignments
show my quizzes

do I have any quiz tomorrow
do I have any quiz next week

what do I have this week
what do I have in the next 7 days
what do I have in the next 3 days

do I have anything before Monday
show my assignments this weekend

what should I focus on today
what should I do first

which course has the most work

how many quizzes do I have next week
how many assignments do I have this week
how many quizzes do I have in the next 3 days

show data science quizzes
show software engineering assignments

what is my next assignment
what is my next quiz
what is my next deadline

show overdue work
show pending activities

make my study plan
make my study plan today
make my study plan for this week
plan my next 3 days
make my data science study plan

summary
exit
""")

        if voice:
            speak(
                "You can ask about assignments, "
                "quizzes, deadlines, study priority, "
                "course workload, study plans, "
                "today, tomorrow, this week, "
                "next week, the weekend, "
                "or the next several days."
            )

        return True

    if command_lower in [
        "summary",
        "show summary"
    ]:
        changes = compare_and_save_snapshot(activities,
            voice=voice)
        print_changes(changes)
        show_summary(
            activities,
            voice=voice
        )

        return True

    intent_data = detect_intent(command)
    intent = intent_data["intent"]

    # ======================================================
    # STUDY AVAILABILITY
    # ======================================================

    availability = parse_availability(
        command
    )

    if availability:

        CURRENT_AVAILABILITY = availability

        save_availability(
            availability["start_time"].strftime("%H:%M"),
            availability["end_time"].strftime("%H:%M")
        )

        formatted = format_availability(
            availability
        )

        message = (
            f"Your study availability is set "
            f"from {formatted}."
        )

        print(f"\n🕒 {message}")

        if voice:
            speak(message)

        return True


    if intent == "show_completed":
        handle_show_completed(
            voice=voice
        )
        return True

    if intent == "undo_completed":
        handle_undo_completed(
            command,
            voice=voice
        )
        return True

    if intent == "complete_activity":
        handle_complete_activity(
            command,
            activities,
            voice=voice
        )
        return True

    if intent == "study_plan":
        handle_study_plan(
            activities,
            intent_data,
            voice=voice
        )

    elif intent == "study_priority":
        handle_study_plan(
            activities,
            intent_data,
            availability=CURRENT_AVAILABILITY,
            voice=voice
        )

    elif intent == "course_workload":
        handle_course_workload(
            activities,
            voice=voice
        )

    elif intent == "count_activities":
        handle_count_activities(
            activities,
            intent_data,
            voice=voice
        )

    elif intent in [
        "next_activity",
        "next_deadline"
    ]:
        handle_next_activity(
            activities,
            intent_data,
            voice=voice
        )

    elif intent in [
        "check_activities",
        "check_assignments"
    ]:
        handle_activity_search(
            activities,
            intent_data,
            voice=voice
        )

    else:
        message = (
            "I do not understand that command yet."
        )

        print(f"\n🤔 {message}")

        if voice:
            speak(message)

    return True


# ==========================================================
# TEXT MODE
# ==========================================================

def text_command_loop(activities):
    print("\n⌨️ Text mode enabled.")
    print("Type help to see commands.")

    while True:
        command = input(
            "\n🧑 You: "
        ).strip()

        keep_running = process_command(
            command,
            activities,
            voice=False
        )

        if not keep_running:
            break


# ==========================================================
# VOICE MODE
# ==========================================================

def voice_command_loop(activities):
    print("\n🎤 Voice mode enabled.")

    speak(
        "LMS Copilot is ready. "
        "Ask me about your assignments, "
        "quizzes, deadlines, "
        "or ask me to create a study plan."
    )

    while True:
        command = listen()

        if not command:
            continue

        keep_running = process_command(
            command,
            activities,
            voice=True
        )

        if not keep_running:
            break


# ==========================================================
# MODE SELECTION
# ==========================================================

def choose_mode():
    print("\n======================================")

    print("          CHOOSE INPUT MODE")
    print("======================================")
    print("1. Text")
    print("2. Voice")

    while True:
        choice = input(
            "\nChoose 1 or 2: "
        ).strip()

        if choice == "1":
            return "text"

        if choice == "2":
            return "voice"

        print("❌ Please enter 1 or 2.")


# ==========================================================
# MAIN
# ==========================================================

def main():
    global CURRENT_AVAILABILITY

    from database.db import init_db

    init_db()

    saved_availability = get_latest_availability()

    if saved_availability:
        from datetime import datetime

        CURRENT_AVAILABILITY = {
            "start_time": datetime.strptime(
                saved_availability["start_time"],
                "%H:%M"
            ).time(),
            "end_time": datetime.strptime(
                saved_availability["end_time"],
                "%H:%M"
            ).time()
        }

        print(
            f"🧠 Remembered availability: "
            f"{saved_availability['start_time']} - "
            f"{saved_availability['end_time']}"
        )

    all_activities, source = load_runtime_activities()

    if all_activities is None:
        print("No activities available.")
        return

    for activity in all_activities:
        if activity["type"] == "assignment":
            activity["category"] = classify_assignment(activity)
        elif activity["type"] == "quiz":
            activity["category"] = classify_quiz(activity)

    print(f"\nData source: {source.upper()}")

    show_summary(all_activities)

    if source == "online":
        changes = compare_and_save_snapshot(all_activities)
        print_changes(changes)

    if source == "demo":
        print("Demo data only. No real LMS records.")
        print("Type exit to close the demo.")
        print("Persistent memory changes are disabled in this demo.")
        print("Temporary conversation memory is enabled.")
        print("Supported languages: English, Pashto, Urdu.")

        from assistant.conversation import ConversationMemory
        from assistant.multilingual import ask_multilingual

        conversation_memory = ConversationMemory()

        while True:
            raw_command = input("\nDemo command: ").strip()
            command = raw_command.lower()

            if command in ("exit", "quit"):
                break

            if command == "show my assignments":
                for activity in all_activities:
                    if activity["type"] == "assignment":
                        print(activity["title"], "-", activity["due_date"])

            elif command == "show my quizzes":
                for activity in all_activities:
                    if activity["type"] == "quiz":
                        print(activity["title"], "-", activity["due_date"])

            elif command == "summary":
                show_summary(all_activities)

            elif command == "help":
                print("Available commands:")
                print("summary")
                print("show my assignments")
                print("show my quizzes")
                print("ask AI: your question")
                print("clear memory")
                print("tutor: your academic question")
                print("Languages: English, Pashto, Urdu")
                print("exit")

            else:
                from assistant.ai_context import build_academic_context
                from assistant.ai_router import get_ai_mode

                if get_ai_mode() != "mock":
                    print("Demo academic AI requires mock mode.")
                    continue

                question = raw_command

                if command.startswith("ask ai:"):
                    question = raw_command[7:].strip()

                context = build_academic_context(
                    all_activities,
                    source="demo"
                )

                answer, error = ask_multilingual(
                    question,
                    context,
                    conversation_memory
                )

                if error:
                    print("Assistant:", error)
                else:
                    print("Assistant:", answer)

        return

    mode = choose_mode()

    if mode == "voice":
        voice_command_loop(all_activities)
    else:
        text_command_loop(all_activities)


def load_runtime_activities():
    from assistant.cache import save_cache
    from assistant.offline import get_offline_activities
    from assistant.demo_data import get_demo_activities
    from playwright.sync_api import Error as PlaywrightError

    print("\n======================================")
    print("           SELECT DATA MODE")
    print("======================================")
    print("1. Online LMS")
    print("2. Offline cached data")
    print("3. Demo mode")

    while True:
        choice = input("Choose 1, 2 or 3: ").strip()

        if choice in ("1", "2", "3"):
            break

        print("Invalid choice.")

    if choice == "3":
        return get_demo_activities(), "demo"

    if choice == "2":
        return get_offline_activities(), "offline"

    try:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=False)

            try:
                page = browser.new_page()

                if not login(page):
                    print("LMS login failed.")
                    return None, "online"

                activities = collect_all_activities(page)

                if activities:
                    save_cache(activities)
                    print("LMS cache saved successfully.")
                else:
                    print("No activities found. Existing cache preserved.")

                return activities, "online"

            finally:
                browser.close()

    except PlaywrightError:
        print("LMS connection or browser operation failed.")
        print("Attempting to load cached data.")

        return get_offline_activities(), "offline"


if __name__ == "__main__":
    main()
    