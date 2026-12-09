from datetime import datetime

from database.db import get_connection


def mark_task_completed(
    title,
    course=None,
    activity_type=None
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO completed_tasks (
            title,
            course,
            activity_type,
            completed_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            title,
            course,
            activity_type,
            datetime.now().isoformat(
                timespec="seconds"
            )
        )
    )

    conn.commit()
    conn.close()


def is_task_completed(title):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM completed_tasks
        WHERE LOWER(title) = LOWER(?)
        ORDER BY id DESC
        LIMIT 1
        """,
        (title,)
    )

    row = cursor.fetchone()
    conn.close()

    return row is not None


def get_completed_tasks():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM completed_tasks
        ORDER BY completed_at DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        dict(row)
        for row in rows
    ]


def save_availability(
    start_time,
    end_time
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO availability (
            start_time,
            end_time,
            saved_at
        )
        VALUES (?, ?, ?)
        """,
        (
            start_time,
            end_time,
            datetime.now().isoformat(
                timespec="seconds"
            )
        )
    )

    conn.commit()
    conn.close()


def get_latest_availability():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM availability
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    return dict(row)


def undo_task_completed(title):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title
        FROM completed_tasks
        WHERE LOWER(title) LIKE LOWER(?)
        ORDER BY id DESC
        LIMIT 1
        """,
        (f"%{title}%",)
    )

    row = cursor.fetchone()

    if row is None:
        conn.close()
        return None

    task_title = row["title"]

    cursor.execute(
        """
        DELETE FROM completed_tasks
        WHERE id = ?
        """,
        (row["id"],)
    )

    conn.commit()
    conn.close()

    return task_title
