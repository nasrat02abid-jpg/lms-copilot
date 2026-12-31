import os

from assistant.demo_data import get_demo_activities
from assistant.ai_context import build_academic_context
from assistant.ai_router import route_ai
from lms import classify_assignment, classify_quiz

os.environ["AI_MODE"] = "mock"

activities = get_demo_activities()

for activity in activities:
    if activity["type"] == "assignment":
        activity["category"] = classify_assignment(activity)
    else:
        activity["category"] = classify_quiz(activity)

context = build_academic_context(activities, source="demo")

tests = [
    ("How many assignments do I have?", "3 assignments"),
    ("How many quizzes do I have?", "2 quizzes"),
    ("How many courses do I have?", "5 courses"),
    ("What is my next deadline?", "Demo Data Science Assignment"),
    ("What should I focus on first?", "Demo Data Science Assignment"),
    ("Show my courses", "FL-26-CS337-CA"),
    ("Show my summary", "Assignments: 3")
]

for question, expected in tests:
    answer, error = route_ai(question, context)

    assert error is None, error
    assert expected in answer, answer

    print("\nStudent:", question)
    print("Assistant:", answer)
    print("Test: PASSED")

print("\nAll academic AI tests: PASSED")
