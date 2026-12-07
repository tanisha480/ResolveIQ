
from uuid import UUID, uuid4
import json

from fastapi import APIRouter, HTTPException, status

from app.schemas.ticket import TicketCreate, TicketResponse
from app.services.ticket_intelligence import TicketIntelligenceEngine
from app.database.database import (
    save_ticket,
    get_all_tickets as fetch_all_tickets,
    get_ticket_by_id,
)


router = APIRouter(
    prefix="/api/v1/tickets",
    tags=["Tickets"]
)

intelligence_engine = TicketIntelligenceEngine()

# Initialize orchestrator only when first needed.
_orchestrator = None


def get_orchestrator():
    global _orchestrator

    if _orchestrator is None:
        from app.services.agents.orchestrator import ResolveIQOrchestrator
        _orchestrator = ResolveIQOrchestrator()

    return _orchestrator


def convert_to_ticket_response(row):
    """Convert a database record into a TicketResponse."""

    data = dict(row)
    data["confidence"] = json.loads(data["confidence"])

    return TicketResponse(**data)


@router.post(
    "/",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(ticket: TicketCreate):

    ai_result = intelligence_engine.analyze_ticket(
        ticket.customer_message
    )

    new_ticket = TicketResponse(
        ticket_id=uuid4(),
        customer_message=ticket.customer_message,
        customer_id=ticket.customer_id,
        channel=ticket.channel,
        category=ai_result["category"],
        sentiment=ai_result["sentiment"],
        priority=ai_result["priority"],
        confidence=ai_result["confidence"]
    )

    save_ticket(new_ticket)

    return new_ticket


@router.get("/", response_model=list[TicketResponse])
def get_all_tickets():

    rows = fetch_all_tickets()

    return [
        convert_to_ticket_response(row)
        for row in rows
    ]


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: UUID):

    row = get_ticket_by_id(ticket_id)

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return convert_to_ticket_response(row)


@router.post("/{ticket_id}/process")
def process_ticket_with_ai_agents(ticket_id: UUID):
    """
    Run the ResolveIQ multi-agent workflow for an existing ticket.
    """

    # Step 1: Retrieve the exact ticket from SQLite
    row = get_ticket_by_id(ticket_id)

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    ticket = convert_to_ticket_response(row)

    # Step 2: Prepare ticket data for the orchestrator
    ticket_data = {
        "ticket_id": str(ticket.ticket_id),
        "customer_message": ticket.customer_message,
        "customer_id": ticket.customer_id,
        "category": ticket.category,
        "sentiment": ticket.sentiment,
        "priority": ticket.priority,
        "confidence": ticket.confidence
    }

    # Step 3: Run the multi-agent workflow
    try:
        orchestrator = get_orchestrator()

        print("\n========== TICKET ID DEBUG ==========")
        print("UUID received by API:", ticket_id)
        print("UUID retrieved from database:", ticket.ticket_id)
        print("UUID sent to orchestrator:", ticket_data["ticket_id"])

        result = orchestrator.process_ticket(ticket_data)

        print(
            "UUID returned by orchestrator:",
            result.get("ticket_analysis", {}).get("ticket_id")
        )

        print(
            "UUID saved for approval:",
            result.get("approval_result", {}).get("ticket_id")
        )
        print("====================================\n")

        return result

    except ValueError as error:
        error_message = str(error)

        if "already" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=error_message
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )
