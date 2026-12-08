import re


COURSE_ALIASES = {
    "data structure": [
        "data structure",
        "data structures",
        "dsa",
        "ډیټا سټرکچر",
        "ډاټا سټرکچر"
    ],

    "computer organization": [
        "computer organization",
        "assembly",
        "coal",
        "کمپیوټر ارګنایزیشن",
        "اسمبلي"
    ],

    "data science": [
        "data science",
        "intro data science",
        "introduction to data science",
        "ډیټا ساینس",
        "ډاټا ساینس"
    ],

    "linear algebra": [
        "linear algebra",
        "لینر الجبرا",
        "لینیر الجبرا"
    ],

    "software engineering": [
        "software engineering",
        "سافټویر انجینرنګ",
        "سافټویر انجنیري"
    ]
}


def normalize_text(text):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def detect_course_natural(command):
    lower = command.lower()

    for canonical, aliases in COURSE_ALIASES.items():
        for alias in aliases:
            if alias.lower() in lower:
                return canonical

    return None


def natural_to_command(command):
    original = normalize_text(command)
    lower = original.lower()

    course = detect_course_natural(original)

    # -------------------------------------------------
    # COMPLETED ACTIVITY
    # -------------------------------------------------

    completed_words = [
        "i completed",
        "i finished",
        "i did",
        "i have completed",
        "i have finished",
        "done with",
        "complete شو",
        "complete کړ",
        "completed کړ",
        "خلاص مې کړ",
        "ختم مې کړ",
        "ما وکړ",
        "مې وکړ",
        "میں نے مکمل",
        "میں نے کر لیا",
        "ہو گیا"
    ]

    if any(
        word in lower
        for word in completed_words
    ):

        if (
            "quiz" in lower
            or "کویز" in lower
            or "کوئز" in lower
        ):
            result = "I completed quiz"

        elif (
            "assignment" in lower
            or "اسائنمنٹ" in lower
        ):
            result = "I completed assignment"

        else:
            result = "I completed activity"

        if course:
            result += f" {course}"

        patterns = [
            r"quiz\s+no\s*\d+",
            r"quiz\s*#\s*\d+",
            r"assignment\s+no\s*\d+",
            r"assignment\s*#\s*\d+"
        ]

        for pattern in patterns:
            match = re.search(
                pattern,
                lower
            )

            if match:
                result += f" {match.group(0)}"
                break

        return result

    # -------------------------------------------------
    # SHOW COMPLETED TASKS
    # -------------------------------------------------

    completed_list_words = [
        "show my completed tasks",
        "show completed tasks",
        "what have i completed",
        "what did i finish",
        "completed activities",
        "completed work",
        "کوم کارونه مې کړي",
        "څه مې complete کړي",
        "مکمل کام دکھاؤ"
    ]

    if any(
        word in lower
        for word in completed_list_words
    ):
        return "show my completed tasks"

    # -------------------------------------------------
    # STUDY PLAN
    # -------------------------------------------------

    plan_words = [
        "study plan",
        "make a plan",
        "make my plan",
        "plan for me",
        "what should i study",
        "what should i do tonight",
        "what should i do today",
        "what do i study today",
        "what do i study tonight",
        "نن څه وکړم",
        "نن څه ولولم",
        "سبا څه ولولم",
        "راته پلان جوړ کړه",
        "مطالعې پلان",
        "آج کیا پڑھوں",
        "مجھے پلان بنا دو",
        "کیا پڑھنا چاہیے"
    ]

    if any(
        word in lower
        for word in plan_words
    ):
        result = "make my study plan"

        if course:
            result += f" {course}"

        if (
            "today" in lower
            or "tonight" in lower
            or "نن" in lower
            or "آج" in lower
        ):
            result += " today"

        elif (
            "tomorrow" in lower
            or "سبا" in lower
            or "کل" in lower
        ):
            result += " tomorrow"

        return result

    # -------------------------------------------------
    # PENDING ACTIVITIES
    # -------------------------------------------------

    pending_words = [
        "pending",
        "what is left",
        "what do i have left",
        "what is remaining",
        "remaining work",
        "پاتې",
        "باقي",
        "باقی"
    ]

    if any(
        word in lower
        for word in pending_words
    ):
        result = "show my pending activities"

        if course:
            result += f" {course}"

        return result

    # -------------------------------------------------
    # ASSIGNMENTS
    # -------------------------------------------------

    assignment_words = [
        "assignment",
        "assignments",
        "اسائنمنٹ",
        "اسائنمنٹس"
    ]

    if any(
        word in lower
        for word in assignment_words
    ):
        result = "show my assignments"

        if course:
            result += f" {course}"

        return result

    # -------------------------------------------------
    # QUIZZES
    # -------------------------------------------------

    quiz_words = [
        "quiz",
        "quizzes",
        "کویز",
        "کوئز"
    ]

    if any(
        word in lower
        for word in quiz_words
    ):
        result = "show my quizzes"

        if course:
            result += f" {course}"

        return result

    # -------------------------------------------------
    # PRIORITY / FOCUS
    # -------------------------------------------------

    priority_words = [
        "most important",
        "what should i do first",
        "what first",
        "what should i focus on",
        "what should i focus",
        "first priority",
        "اول څه وکړم",
        "تر ټولو مهم",
        "سب سے اہم",
        "پہلے کیا کروں"
    ]

    if any(
        word in lower
        for word in priority_words
    ):
        result = "what should i focus on"

        if course:
            result += f" {course}"

        return result

    # -------------------------------------------------
    # DEFAULT
    # -------------------------------------------------

    return original
