
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.database import database
from app.services.approval_service import HumanApprovalService


def create_test_database(monkeypatch, tmp_path):
    """Create an isolated database for each test."""

    test_db_path = tmp_path / "test_resolveiq.db"

    monkeypatch.setattr(database, "DATABASE_PATH", test_db_path)

    database.initialize_database()

    ticket_id = str(uuid4())

    with database.get_connection() as connection:
        connection.execute(
            """
            INSERT INTO tickets (
                ticket_id,
                customer_message,
                customer_id,
                channel,
                status,
                created_at,
                category,
                sentiment,
                priority,
                confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_id,
                "My payment was deducted but my order was not confirmed.",
                "TEST_CUSTOMER_001",
                "email",
                "received",
                datetime.now(timezone.utc).isoformat(),
                "payment",
                "negative",
                "high",
                "{}"
            )
        )

        connection.commit()

    return ticket_id


def test_approval_submission_and_review(monkeypatch, tmp_path):
    ticket_id = create_test_database(monkeypatch, tmp_path)

    service = HumanApprovalService()

    sample_response = {
        "ticket_id": ticket_id,
        "draft_response": "We are investigating your payment issue.",
        "requires_human_approval": True
    }

    submitted = service.submit_for_approval(sample_response)

    assert submitted["status"] == "pending"
    assert submitted["ticket_id"] == ticket_id

    reviewed = service.review_response(
        ticket_id=ticket_id,
        decision="approved",
        reviewer="Test Support Manager",
        comment="Test approval"
    )

    assert reviewed["status"] == "approved"
    assert reviewed["reviewer"] == "Test Support Manager"

    saved_record = service.get_approval(ticket_id)

    assert saved_record["status"] == "approved"
    assert service.get_pending_approvals() == []


def test_duplicate_approval_is_rejected(monkeypatch, tmp_path):
    ticket_id = create_test_database(monkeypatch, tmp_path)

    service = HumanApprovalService()

    sample_response = {
        "ticket_id": ticket_id,
        "draft_response": "We are reviewing your request.",
        "requires_human_approval": True
    }

    service.submit_for_approval(sample_response)

    with pytest.raises(ValueError, match="already exists"):
        service.submit_for_approval(sample_response)
