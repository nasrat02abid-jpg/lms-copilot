import os
from pathlib import Path
from dotenv import load_dotenv
from assistant.mock_ai import ask_mock_ai

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")


def get_ai_mode():
    return os.getenv("AI_MODE", "mock").strip().lower()


def route_ai(question, context=None):
    mode = get_ai_mode()

    if mode == "mock":
        return ask_mock_ai(question, context)

    if mode == "api":
        if context is not None:
            return None, "Academic API integration is not enabled yet."

        from assistant.ai_engine import ask_ai
        return ask_ai(question)

    return None, "Invalid AI_MODE configuration."
