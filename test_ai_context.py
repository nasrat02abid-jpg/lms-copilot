import json

from assistant.demo_data import get_demo_activities
from assistant.ai_context import build_academic_context
from lms import classify_assignment, classify_quiz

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

assert context["total_activities"] == 5
assert context["assignments"] == 3
assert context["quizzes"] == 2
assert context["submitted"] == 0
assert context["next_activity"] is not None
assert len(context["courses"]) == 5

print(json.dumps(context, indent=4))
print("Academic context test: PASSED")
