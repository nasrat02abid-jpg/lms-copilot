from assistant.ai_tutor import ask_tutor

tests = [
    ("Explain data science", "Data Science"),
    ("Prepare me for my DSA quiz", "Stacks"),
    ("Help me prepare for linear algebra exam", "Matrices"),
    ("Prepare me for COAL quiz", "Registers"),
    ("Software engineering exam preparation", "SDLC")
]

for question, expected in tests:
    answer, error = ask_tutor(question)

    assert error is None, error
    assert expected in answer, answer

    print("\nStudent:", question)
    print("Assistant:", answer)
    print("Test: PASSED")

answer, error = ask_tutor("Explain chemistry")
assert answer is None
assert error is not None

print("\nAll AI tutor tests: PASSED")
