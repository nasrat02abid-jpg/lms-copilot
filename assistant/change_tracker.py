from datetime import datetime

from database.db import get_connection


def ensure_snapshot_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS activity_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_key TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            course TEXT,
            activity_type TEXT,
            due_date TEXT,
            status TEXT,
            category TEXT,
            last_seen TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def activity_key(item):
    course = str(
        item.get("course") or ""
    ).strip().lower()

    title = str(
        item.get("title") or ""
    ).strip().lower()

    activity_type = str(
        item.get("type") or ""
    ).strip().lower()

    return f"{course}|{activity_type}|{title}"


def compare_and_save_snapshot(activities):
    ensure_snapshot_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM activity_snapshots
        """
    )

    previous_rows = cursor.fetchall()

    previous = {
        row["activity_key"]: dict(row)
        for row in previous_rows
    }

    changes = []

    for item in activities:
        key = activity_key(item)

        title = str(
            item.get("title") or "Unknown"
        )

        course = str(
            item.get("course") or ""
        )

        activity_type = str(
            item.get("type") or "activity"
        )

        due_date = str(
            item.get("due_date") or ""
        )

        status = str(
            item.get("status") or ""
        )

        category = str(
            item.get("category") or ""
        )

        old = previous.get(key)

        if old is None:
            changes.append(
                {
                    "change": "new",
                    "title": title,
                    "course": course,
                    "type": activity_type
                }
            )

        else:
            old_due = str(
                old.get("due_date") or ""
            )

            old_status = str(
                old.get("status") or ""
            )

            old_category = str(
                old.get("category") or ""
            )

            if old_due != due_date:
                changes.append(
                    {
                        "change": "due_date",
                        "title": title,
                        "course": course,
                        "old": old_due,
                        "new": due_date
                    }
                )

            if old_status != status:
                changes.append(
                    {
                        "change": "status",
                        "title": title,
                        "course": course,
                        "old": old_status,
                        "new": status
                    }
                )

            if old_category != category:
                changes.append(
                    {
                        "change": "category",
                        "title": title,
                        "course": course,
                        "old": old_category,
                        "new": category
                    }
                )

        cursor.execute(
            """
            INSERT INTO activity_snapshots (
                activity_key,
                title,
                course,
                activity_type,
                due_date,
                status,
                category,
                last_seen
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(activity_key)
            DO UPDATE SET
                title = excluded.title,
                course = excluded.course,
                activity_type = excluded.activity_type,
                due_date = excluded.due_date,
                status = excluded.status,
                category = excluded.category,
                last_seen = excluded.last_seen
            """,
            (
                key,
                title,
                course,
                activity_type,
                due_date,
                status,
                category,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            )
        )

    conn.commit()
    conn.close()

    return changes


def print_changes(changes):
    if not changes:
        print(
            "\n🧠 LMS Change Detection: "
            "No new changes detected."
        )
        return

    print(
        "\n======================================"
    )
    print(
        "          🔔 LMS CHANGES"
    )
    print(
        "======================================"
    )

    for change in changes:
        kind = change["change"]

        if kind == "new":
            print(
                f"\n🆕 New {change['type']}: "
                f"{change['title']}"
            )
            print(
                f"   📚 {change['course']}"
            )

        elif kind == "due_date":
            print(
                f"\n📅 Due date changed: "
                f"{change['title']}"
            )
            print(
                f"   Old: {change['old']}"
            )
            print(
                f"   New: {change['new']}"
            )

        elif kind == "status":
            print(
                f"\n🔄 Status changed: "
                f"{change['title']}"
            )
            print(
                f"   Old: {change['old']}"
            )
            print(
                f"   New: {change['new']}"
            )

        elif kind == "category":
            print(
                f"\n⚡ Priority changed: "
                f"{change['title']}"
            )
            print(
                f"   {change['old']} "
                f"→ {change['new']}"
            )

    print(
        "\n======================================"
    )
