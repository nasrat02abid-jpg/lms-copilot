import re
from datetime import datetime


def parse_time(value):
    value = value.strip().upper()

    formats = [
        "%I %p",
        "%I:%M %p",
        "%H:%M",
        "%H"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).time()
        except ValueError:
            continue

    return None


def parse_availability(command):
    command = command.strip()

    pattern = (
        r"(?:i\s+am\s+|i'm\s+)?"
        r"(?:free|available)"
        r"(?:\s+today)?"
        r"\s+from\s+"
        r"(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)"
        r"\s+(?:to|until|-)\s+"
        r"(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)"
    )

    match = re.search(
        pattern,
        command,
        re.IGNORECASE
    )

    if not match:
        return None

    start_text = match.group(1)
    end_text = match.group(2)

    start_time = parse_time(start_text)
    end_time = parse_time(end_text)

    if not start_time or not end_time:
        return None

    return {
        "start_time": start_time,
        "end_time": end_time,
        "start_text": start_text,
        "end_text": end_text
    }


def format_availability(availability):
    if not availability:
        return None

    start = datetime.combine(
        datetime.today(),
        availability["start_time"]
    )

    end = datetime.combine(
        datetime.today(),
        availability["end_time"]
    )

    return (
        f"{start.strftime('%I:%M %p').lstrip('0')} "
        f"to "
        f"{end.strftime('%I:%M %p').lstrip('0')}"
    )
