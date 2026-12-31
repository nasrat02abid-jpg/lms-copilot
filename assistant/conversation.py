from collections import deque


class ConversationMemory:

    def __init__(self, max_turns=10):
        self.history = deque(maxlen=max_turns)
        self.last_activity = None

    def add_turn(self, question, answer):
        self.history.append({
            "question": question,
            "answer": answer
        })

    def remember_activity(self, activity):
        self.last_activity = (
            dict(activity) if activity else None
        )

    def get_last_activity(self):
        return self.last_activity

    def get_history(self):
        return list(self.history)

    def clear(self):
        self.history.clear()
        self.last_activity = None
