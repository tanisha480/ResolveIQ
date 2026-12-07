
from uuid import uuid4

from app.services.agents.orchestrator import ResolveIQOrchestrator


def test_orchestrator_workflow():
    orchestrator = ResolveIQOrchestrator()

    # Use a unique ticket ID for every test run.
    sample_ticket = {
        "ticket_id": str(uuid4()),
        "customer_id": "CUST_TEST_001",
        "customer_message": "Can I request a refund after 5 days?",
        "category": "payment",
        "sentiment": "negative",
        "priority": "high",
        "confidence": {
            "category": 0.91,
            "sentiment": 0.88,
            "priority": 0.85
        }
    }

    result = orchestrator.process_ticket(sample_ticket)

    assert result["status"] == "workflow_completed"
    assert result["ticket_analysis"]["ticket_id"] == sample_ticket["ticket_id"]
    assert result["response_result"]["requires_human_approval"] is True
    assert result["approval_result"]["status"] == "pending"
    assert result["approval_result"]["ticket_id"] == sample_ticket["ticket_id"]
