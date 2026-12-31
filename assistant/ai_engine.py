import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-6.2-sol"
)

SYSTEM_PROMPT = """
You are LMS Copilot, an academic AI assistant.

Help university students understand academic
concepts and improve their study habits.

Rules:
- Use simple and clear explanations.
- Support English, Pashto and Urdu.
- Respond in the student's preferred language.
- Never invent LMS records or deadlines.
- Do not claim to have submitted assignments.
- Ask for clarification when necessary.
"""


def ask_ai(question):
    if not os.getenv("OPENAI_API_KEY"):
        return None, "API key missing."

    try:
        client = OpenAI(
            timeout=30.0,
            max_retries=0
        )

        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=question,
            max_output_tokens=1000,
            store=False
        )

        answer = response.output_text.strip()

        if not answer:
            return None, "Empty AI response."

        return answer, None

    except OpenAIError as error:
        return None, (
            f"AI unavailable: "
            f"{type(error).__name__}"
        )
