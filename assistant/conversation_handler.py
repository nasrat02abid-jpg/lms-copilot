from assistant.ai_router import route_ai, get_ai_mode
from assistant.ai_tutor import ask_tutor


def ask_with_memory(question, context, memory):

    if get_ai_mode() != "mock":
        return None, "Conversation testing requires mock mode."

    question = question.strip()
    normalized = question.lower().rstrip("?.!")
    activity = memory.get_last_activity()
    answer = None

    prefix = "[MOCK AI] "

    if context.get("data_source") == "demo":
        prefix = "[MOCK AI - DEMO DATA] "

    if normalized.startswith("tutor:"):
        tutor_question = question[6:].strip()

        if not tutor_question:
            return None, "Please enter a tutor question."

        answer, error = ask_tutor(tutor_question)

        if error:
            return None, error

        memory.add_turn(question, answer)
        return answer, None

    if normalized == "clear memory":
        memory.clear()
        return prefix + "Conversation memory cleared.", None

    if normalized in (
        "when is it due",
        "what is its deadline",
        "which course is it",
        "what is its title"
    ):
        if not activity:
            answer = "Which activity are you referring to?"

        elif normalized in (
            "when is it due",
            "what is its deadline"
        ):
            answer = f"It is due on {activity['due_date']}."

        elif normalized == "which course is it":
            answer = f"Course: {activity['course']}"

        else:
            answer = f"Title: {activity['title']}"

        answer = prefix + answer

    else:
        answer, error = route_ai(question, context)

        if error:
            return None, error

        if answer and "Next activity:" in answer:
            memory.remember_activity(
                context.get("next_activity")
            )

    memory.add_turn(question, answer)

    return answer, None
