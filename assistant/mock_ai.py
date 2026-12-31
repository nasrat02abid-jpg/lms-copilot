def ask_mock_ai(question, context=None):
    question = question.strip().lower()

    if not question:
        return None, "Question is empty."

    context = context or {}
    prefix = "[MOCK AI] "

    if context:
        if context.get("data_source") == "demo":
            prefix = "[MOCK AI - DEMO DATA] "

        if "how many" in question and "assignment" in question:
            answer = f"You have {context['assignments']} assignments."

        elif "how many" in question and "quiz" in question:
            answer = f"You have {context['quizzes']} quizzes."

        elif "how many" in question and "course" in question:
            answer = f"You have {len(context['courses'])} courses."

        elif "next" in question or "focus" in question:
            activity = context.get("next_activity")

            if activity:
                answer = (
                    f"Next activity: {activity['title']}\n"
                    f"Course: {activity['course']}\n"
                    f"Due: {activity['due_date']}"
                )
            else:
                answer = "No upcoming activity found."

        elif "show my courses" in question:
            answer = "\n".join(context["courses"])

        elif "summary" in question:
            answer = (
                f"Assignments: {context['assignments']}\n"
                f"Quizzes: {context['quizzes']}\n"
                f"Urgent: {context['urgent']}\n"
                f"Due soon: {context['due_soon']}\n"
                f"Pending: {context['pending']}\n"
                f"Overdue: {context['overdue']}"
            )

        else:
            answer = None

        if answer is not None:
            return prefix + answer, None

    if "data science" in question:
        answer = (
            "Data science uses data to discover insights "
            "and make better decisions."
        )

    elif "study" in question:
        answer = (
            "Start with your nearest deadline and "
            "study in focused sessions."
        )

    elif "exam" in question or "quiz" in question:
        answer = (
            "Review lecture notes and practice questions."
        )

    elif "python" in question:
        answer = (
            "Python is a programming language used "
            "in software development, data science and AI."
        )

    else:
        answer = (
            "Question received. This request requires "
            "the real AI model."
        )

    return prefix + answer, None
