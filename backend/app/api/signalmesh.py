
from fastapi import APIRouter

from app.services.signalmesh import SignalMeshDetector
from app.database.database import get_all_tickets
from app.api.tickets import convert_to_ticket_response


router = APIRouter(
    prefix="/api/v1/signalmesh",
    tags=["SignalMesh"]
)

detector = SignalMeshDetector()


@router.get("/incidents")
def detect_incidents():

    # Retrieve all previously saved tickets from SQLite
    ticket_rows = get_all_tickets()

    # Convert database records into TicketResponse objects
    tickets = [
        convert_to_ticket_response(row)
        for row in ticket_rows
    ]

    # Analyse tickets using the existing SignalMesh engine
    results = detector.detect_incidents(tickets)

    return {
        "module": "SignalMesh",
        "status": "analysis_completed",
        "results": results
    }
