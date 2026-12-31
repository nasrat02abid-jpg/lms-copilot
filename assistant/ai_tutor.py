COURSE_TOPICS = {
    "data science": {
        "explanation": (
            "Data science combines statistics, programming "
            "and data analysis to solve real-world problems."
        ),
        "topics": [
            "NumPy",
            "Pandas",
            "Matplotlib",
            "Data cleaning",
            "Exploratory data analysis"
        ],
        "question": "What is the difference between a Series and a DataFrame?"
    },
    "data structures": {
        "explanation": (
            "Data structures organize data so that it "
            "can be accessed and processed efficiently."
        ),
        "topics": [
            "Arrays",
            "Stacks",
            "Queues",
            "Linked lists",
            "Sorting algorithms"
        ],
        "question": "What is the difference between a stack and a queue?"
    },
    "linear algebra": {
        "explanation": (
            "Linear algebra studies vectors, matrices "
            "and systems of linear equations."
        ),
        "topics": [
            "Matrices",
            "Determinants",
            "Matrix inverse",
            "REF",
            "RREF"
        ],
        "question": "What is the identity matrix?"
    },
    "coal": {
        "explanation": (
            "Computer organization explains how computer "
            "hardware executes instructions."
        ),
        "topics": [
            "Binary numbers",
            "Registers",
            "Memory",
            "Interrupts",
            "Instruction cycle"
        ],
        "question": "What are the stages of the instruction cycle?"
    },
    "software engineering": {
        "explanation": (
            "Software engineering is a systematic approach "
            "to designing, developing and maintaining software."
        ),
        "topics": [
            "SDLC",
            "Waterfall model",
            "Spiral model",
            "Requirements",
            "Software testing"
        ],
        "question": "What is the difference between Waterfall and Spiral?"
    }
}


def find_subject(question):
    question = question.lower()

    aliases = {
        "dsa": "data structures",
        "data structure": "data structures",
        "computer organization": "coal",
        "algebra": "linear algebra"
    }

    for subject in COURSE_TOPICS:
        if subject in question:
            return subject

    for alias, subject in aliases.items():
        if alias in question:
            return subject

    return None


def ask_tutor(question):
    normalized = question.lower()
    subject = find_subject(normalized)

    if subject is None:
        return None, (
            "Please specify Data Science, Data Structures, "
            "Linear Algebra, COAL or Software Engineering."
        )

    content = COURSE_TOPICS[subject]

    lines = [
        "[MOCK AI TUTOR]",
        f"Subject: {subject.title()}",
        "General practice material, not verified LMS syllabus."
    ]

    if any(word in normalized for word in (
        "quiz", "exam", "prepare", "practice", "revision"
    )):
        lines.append("\nTopics to revise:")

        for index, topic in enumerate(content["topics"], 1):
            lines.append(f"{index}. {topic}")

        lines.append("\nPractice question:")
        lines.append(content["question"])

    else:
        lines.append("\nExplanation:")
        lines.append(content["explanation"])

    return "\n".join(lines), None
