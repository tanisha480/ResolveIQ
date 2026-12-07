
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

# ResolveIQ database file location
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BACKEND_DIR / "resolveiq.db"


def get_connection():
    """Create a connection to the ResolveIQ SQLite database."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create the required database tables if they do not exist."""

    with get_connection() as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_message TEXT NOT NULL,
                customer_id TEXT,
                channel TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                category TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                priority TEXT NOT NULL,
                confidence TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS approval_records (
                ticket_id TEXT PRIMARY KEY,
                draft_response TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                submitted_at TEXT NOT NULL,
                reviewed_at TEXT,
                reviewer TEXT,
                review_comment TEXT,
                FOREIGN KEY (ticket_id)
                    REFERENCES tickets(ticket_id)
            )
            """
        )

        connection.commit()


def save_ticket(ticket):
    """Save a ticket to the database."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO tickets (
                ticket_id, customer_message, customer_id,
                channel, status, created_at, category,
                sentiment, priority, confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(ticket.ticket_id),
                ticket.customer_message,
                ticket.customer_id,
                ticket.channel.value,
                ticket.status,
                ticket.created_at.isoformat(),
                ticket.category,
                ticket.sentiment,
                ticket.priority,
                json.dumps(ticket.confidence),
            ),
        )

        connection.commit()


def get_all_tickets():
    """Retrieve all saved tickets."""

    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM tickets ORDER BY created_at"
        ).fetchall()

    return [dict(row) for row in rows]


def get_ticket_by_id(ticket_id):
    """Retrieve one ticket using its ID."""

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (str(ticket_id),),
        ).fetchone()

    return dict(row) if row else None


def import_tickets(tickets):
    """Import backed-up tickets without duplicating existing IDs."""

    with get_connection() as connection:
        for ticket in tickets:
            connection.execute(
                """
                INSERT OR IGNORE INTO tickets (
                    ticket_id, customer_message, customer_id,
                    channel, status, created_at, category,
                    sentiment, priority, confidence
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket["ticket_id"],
                    ticket["customer_message"],
                    ticket.get("customer_id"),
                    ticket["channel"],
                    ticket.get("status", "received"),
                    ticket["created_at"],
                    ticket.get("category", "unclassified"),
                    ticket.get("sentiment", "unknown"),
                    ticket.get("priority", "unknown"),
                    json.dumps(ticket.get("confidence") or {}),
                ),
            )

        connection.commit()


# HUMAN APPROVAL DATABASE FUNCTIONS

def save_approval(approval):
    """Save a new response draft for human approval."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO approval_records (
                ticket_id, draft_response, status,
                submitted_at, reviewed_at, reviewer,
                review_comment
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(approval["ticket_id"]),
                approval["draft_response"],
                approval.get("status", "pending"),
                approval["submitted_at"],
                approval.get("reviewed_at"),
                approval.get("reviewer"),
                approval.get("review_comment"),
            ),
        )

        connection.commit()


def update_approval(ticket_id, decision, reviewer, comment=None):
    """Update an approval record after human review."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE approval_records
            SET status = ?,
                reviewer = ?,
                review_comment = ?,
                reviewed_at = ?
            WHERE ticket_id = ?
              AND status = 'pending'
            """,
            (
                decision,
                reviewer,
                comment,
                datetime.now(timezone.utc).isoformat(),
                str(ticket_id),
            ),
        )

        connection.commit()

        return cursor.rowcount > 0


def get_approval_by_ticket_id(ticket_id):
    """Retrieve an approval record for a ticket."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT * FROM approval_records
            WHERE ticket_id = ?
            """,
            (str(ticket_id),),
        ).fetchone()

    return dict(row) if row else None


def get_all_approvals():
    """Retrieve all approval records."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM approval_records
            ORDER BY submitted_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_pending_approvals():
    """Retrieve all drafts waiting for human approval."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM approval_records
            WHERE status = 'pending'
            ORDER BY submitted_at
            """
        ).fetchall()

    return [dict(row) for row in rows]
