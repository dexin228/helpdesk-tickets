import sqlite3
from datetime import datetime

DEFAULT_DB = "tickets.db"
PRIORITIES = ("low", "medium", "high")
STATUSES = ("open", "in_progress", "closed")


def connect(path=DEFAULT_DB):
    """Open the database and create the tickets table if it does not exist."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            requester TEXT NOT NULL,
            priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
            status TEXT NOT NULL DEFAULT 'open'
                CHECK (status IN ('open', 'in_progress', 'closed')),
            created_at TEXT NOT NULL,
            closed_at TEXT
        )
        """
    )
    conn.commit()
    return conn


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def add_ticket(conn, title, requester, priority="medium", description=""):
    """Create a ticket and return its id."""
    title = title.strip()
    requester = requester.strip()
    if not title:
        raise ValueError("Title cannot be empty.")
    if not requester:
        raise ValueError("Requester cannot be empty.")
    if priority not in PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(PRIORITIES)}.")

    cursor = conn.execute(
        "INSERT INTO tickets (title, description, requester, priority, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (title, description.strip(), requester, priority, _now()),
    )
    conn.commit()
    return cursor.lastrowid


def get_ticket(conn, ticket_id):
    """Return one ticket or None if it does not exist."""
    return conn.execute(
        "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
    ).fetchone()


def list_tickets(conn, status=None, priority=None):
    """Return tickets, high priority first, newest first inside a priority."""
    query = "SELECT * FROM tickets WHERE 1 = 1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    query += (
        " ORDER BY CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,"
        " id DESC"
    )
    return conn.execute(query, params).fetchall()


def set_status(conn, ticket_id, status):
    """Change the status of a ticket. Return False if the ticket does not exist."""
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}.")

    closed_at = _now() if status == "closed" else None
    cursor = conn.execute(
        "UPDATE tickets SET status = ?, closed_at = ? WHERE id = ?",
        (status, closed_at, ticket_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def search_tickets(conn, text):
    """Find tickets whose title, description or requester contains the text."""
    pattern = f"%{text}%"
    return conn.execute(
        "SELECT * FROM tickets "
        "WHERE title LIKE ? OR description LIKE ? OR requester LIKE ? "
        "ORDER BY id DESC",
        (pattern, pattern, pattern),
    ).fetchall()


def get_stats(conn):
    """Return ticket counts grouped by status and by priority."""
    by_status = {
        row["status"]: row["total"]
        for row in conn.execute(
            "SELECT status, COUNT(*) AS total FROM tickets GROUP BY status"
        )
    }
    by_priority = {
        row["priority"]: row["total"]
        for row in conn.execute(
            "SELECT priority, COUNT(*) AS total FROM tickets "
            "WHERE status != 'closed' GROUP BY priority"
        )
    }
    return {"by_status": by_status, "open_by_priority": by_priority}
