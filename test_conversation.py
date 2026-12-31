import os

from assistant.conversation import ConversationMemory
from assistant.conversation_handler import ask_with_memory
from assistant.ai_context import build_academic_context
from assistant.demo_data import get_demo_activities
from lms import classify_assignment, classify_quiz

os.environ["AI_MODE"] = "mock"

activities = get_demo_activities()

for activity in activities:
    if activity["type"] == "assignment":
        activity["category"] = classify_assignment(activity)
    else:
        activity["category"] = classify_quiz(activity)

context = build_academic_context(
    activities,
    source="demo"
)

memory = ConversationMemory()

tests = [
    ("When is it due?", "Which activity"),
    ("What is my next deadline?", "Demo Data Science Assignment"),
    ("When is it due?", context["next_activity"]["due_date"]),
    ("Which course is it?", context["next_activity"]["course"]),
    ("What is its title?", context["next_activity"]["title"])
]

for question, expected in tests:
    answer, error = ask_with_memory(
        question, context, memory
    )

    assert error is None, error
    assert expected in answer, answer

    print("\nStudent:", question)
    print("Assistant:", answer)
    print("Test: PASSED")

assert len(memory.get_history()) == 5

answer, error = ask_with_memory(
    "clear memory", context, memory
)

assert error is None
assert memory.get_last_activity() is None
assert len(memory.get_history()) == 0

print("\nAll conversation memory tests: PASSED")
