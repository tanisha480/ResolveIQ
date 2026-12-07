
from datetime import datetime, timezone

from app.database.database import (
    save_approval,
    update_approval,
    get_approval_by_ticket_id,
    get_pending_approvals as fetch_pending_approvals
)


class HumanApprovalService:

    def __init__(self):
        print("Human Approval Service initialized!")

    def submit_for_approval(self, response_result):
        """Save a response draft permanently for human review."""

        if not isinstance(response_result, dict):
            raise ValueError("Response result must be a dictionary.")

        required_fields = [
            "ticket_id",
            "draft_response",
            "requires_human_approval"
        ]

        for field in required_fields:
            if field not in response_result:
                raise ValueError(f"Missing required field: {field}")

        if not response_result["requires_human_approval"]:
            raise ValueError(
                "This response does not require human approval."
            )

        ticket_id = str(response_result["ticket_id"])

        existing_record = get_approval_by_ticket_id(ticket_id)

        if existing_record:
            raise ValueError(
                "An approval record already exists for this ticket."
            )

        approval_record = {
            "ticket_id": ticket_id,
            "draft_response": response_result["draft_response"],
            "status": "pending",
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "reviewed_at": None,
            "reviewer": None,
            "review_comment": None
        }

        save_approval(approval_record)

        return get_approval_by_ticket_id(ticket_id)

    def review_response(
        self,
        ticket_id,
        decision,
        reviewer,
        comment=None
    ):
        """Approve or reject a pending response."""

        if decision not in ["approved", "rejected"]:
            raise ValueError(
                "Decision must be approved or rejected."
            )

        if not isinstance(reviewer, str) or not reviewer.strip():
            raise ValueError("Reviewer name cannot be empty.")

        record = get_approval_by_ticket_id(ticket_id)

        if not record:
            raise ValueError("Approval request not found.")

        if record["status"] != "pending":
            raise ValueError(
                "This response has already been reviewed."
            )

        updated = update_approval(
            ticket_id=ticket_id,
            decision=decision,
            reviewer=reviewer.strip(),
            comment=comment
        )

        if not updated:
            raise ValueError(
                "Approval could not be updated. Please try again."
            )

        return get_approval_by_ticket_id(ticket_id)

    def get_approval(self, ticket_id):
        """Retrieve one approval record."""

        return get_approval_by_ticket_id(ticket_id)

    def get_pending_approvals(self):
        """Retrieve all drafts waiting for approval."""

        return fetch_pending_approvals()
