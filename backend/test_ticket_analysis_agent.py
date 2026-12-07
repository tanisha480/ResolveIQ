
from app.services.agents.ticket_analysis_agent import TicketAnalysisAgent


agent = TicketAnalysisAgent()

sample_ticket = {
    "ticket_id": "TEST-001",
    "customer_id": "CUST1001",
    "customer_message": "My money was deducted but my order was not confirmed.",
    "category": "payment",
    "sentiment": "negative",
    "priority": "high",
    "confidence": {
        "category": 0.91,
        "sentiment": 0.88,
        "priority": 0.85
    }
}

result = agent.analyze_ticket(sample_ticket)

print("\nTicket Analysis Result:")
print(result)
