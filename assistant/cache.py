import json
from datetime import datetime, timezone
from pathlib import Path

CACHE_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "lms_cache.json"
)


def save_cache(activities):
    CACHE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    payload = {
        "last_sync": datetime.now(
            timezone.utc
        ).isoformat(),
        "activities": activities
    }

    temp_path = CACHE_PATH.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(
            payload,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temp_path.replace(CACHE_PATH)

    return payload["last_sync"]


def load_cache():
    if not CACHE_PATH.exists():
        return None

    try:
        payload = json.loads(
            CACHE_PATH.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(
            payload.get("activities"), list
        ):
            return None

        return payload

    except (OSError, ValueError, AttributeError):
        return None


def cache_exists():
    return load_cache() is not None
