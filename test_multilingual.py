import os

from assistant.multilingual import (
    detect_language,
    ask_multilingual
)
from assistant.conversation import ConversationMemory
from assistant.ai_context import build_academic_context
from assistant.demo_data import get_demo_activities

os.environ["AI_MODE"] = "mock"

context = build_academic_context(
    get_demo_activities(),
    source="demo"
)

memory = ConversationMemory()

tests = [
    ("How many assignments do I have?", "en", "3"),
    ("زما څو اساینمنټونه دي؟", "ps", "3"),
    ("زما څو کویزونه دي؟", "ps", "2"),
    ("زما راتلونکی اساینمنټ کله دی؟", "ps", "Demo Data Science Assignment"),
    ("ډیټا ساینس څه شی دی؟", "ps", "تحلیل"),
    ("میری کتنی اسائنمنٹس ہیں؟", "ur", "3"),
    ("میرے کتنے کوئز ہیں؟", "ur", "2"),
    ("میری اگلی اسائنمنٹ کب ہے؟", "ur", "Demo Data Science Assignment"),
    ("ڈیٹا سائنس کیا ہے؟", "ur", "تجزیہ")
]

for question, expected_language, expected in tests:

    language = detect_language(question)

    assert language == expected_language, language

    answer, error = ask_multilingual(
        question, context, memory
    )

    assert error is None, error
    assert expected in answer, answer

    print("\nStudent:", question)
    print("Language:", language)
    print("Assistant:", answer)
    print("Test: PASSED")

print("\nAll multilingual AI tests: PASSED")
