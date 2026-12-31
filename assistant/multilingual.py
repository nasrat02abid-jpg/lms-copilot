import re
from assistant.conversation_handler import ask_with_memory


def detect_language(text):
    if re.search(r"[\u0600-\u06FF]", text):
        if re.search(r"[ټځڅډړږښڼېۍ]", text):
            return "ps"
        if any(word in text for word in (
            "زما", "څومره", "راتلونکی", "زه", "دی"
        )):
            return "ps"
        return "ur"

    return "en"


def ask_multilingual(question, context, memory):
    language = detect_language(question)

    if language == "en":
        return ask_with_memory(
            question, context, memory
        )

    text = question.strip()
    prefix = "[MOCK AI - DEMO DATA] "

    if language == "ps":
        if "اساینمنټ" in text and (
            "څومره" in text or "څو" in text
        ):
            answer = (
                f"\u0632\u0645\u0627 \u0627\u0633\u0627\u06cc\u0646\u0645\u0646\u067c\u0648\u0646\u0647: "
                f"{context['assignments']}"
            )

        elif "کویز" in text and (
            "څومره" in text or "څو" in text
        ):
            answer = f"ټول کویزونه: {context['quizzes']}"

        elif "راتلونکی" in text or "راتلونکې" in text:
            activity = context.get("next_activity")

            if activity:
                memory.remember_activity(activity)
                answer = (
                    f"راتلونکی کار: {activity['title']}\n"
                    f"مضمون: {activity['course']}\n"
                    f"وروستۍ نېټه: {activity['due_date']}"
                )
            else:
                answer = "راتلونکی کار نشته."

        elif "ډیټا ساینس" in text:
            answer = (
                "ډیټا ساینس د معلوماتو راټولولو، "
                "تحلیل او د هغو پر اساس د "
                "غوره پرېکړو کولو علم دی."
            )

        else:
            answer = (
                "دا پوښتنه حقیقي AI ته اړتیا لري."
            )

    else:
        if "اسائنمنٹ" in text and (
            "کتنی" in text or "کتنے" in text
        ):
            answer = f"کل اسائنمنٹس: {context['assignments']}"

        elif "کوئز" in text and (
            "کتنے" in text or "کتنی" in text
        ):
            answer = f"کل کوئز: {context['quizzes']}"

        elif "اگلی" in text or "اگلا" in text:
            activity = context.get("next_activity")

            if activity:
                memory.remember_activity(activity)
                answer = (
                    f"اگلا کام: {activity['title']}\n"
                    f"مضمون: {activity['course']}\n"
                    f"آخری تاریخ: {activity['due_date']}"
                )
            else:
                answer = "کوئی آنے والا کام نہیں ہے۔"

        elif "ڈیٹا سائنس" in text:
            answer = (
                "ڈیٹا سائنس معلومات جمع کرنے، "
                "ان کا تجزیہ کرنے اور بہتر "
                "فیصلے کرنے کا علم ہے۔"
            )

        else:
            answer = (
                "اس سوال کے لیے حقیقی AI درکار ہے۔"
            )

    answer = prefix + answer
    memory.add_turn(question, answer)

    return answer, None
