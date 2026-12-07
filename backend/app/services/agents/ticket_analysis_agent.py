
class TicketAnalysisAgent:
    """
    Analyzes customer tickets using ResolveIQ's
    existing Ticket Intelligence module.
    """

    def __init__(self):
        print("Ticket Analysis Agent initialized!")

    def analyze_ticket(self, ticket):
        """
        Extracts the ticket intelligence information
        from an existing analyzed ticket.
        """

        if not isinstance(ticket, dict):
            raise ValueError("Ticket must be provided as a dictionary.")

        required_fields = [
            "ticket_id",
            "customer_message",
            "customer_id",
            "category",
            "sentiment",
            "priority"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in ticket
        ]

        if missing_fields:
            raise ValueError(
                f"Ticket is missing required fields: {missing_fields}"
            )

        analysis = {
            "agent": "Ticket Analysis Agent",
            "status": "analysis_completed",
            "ticket_id": ticket["ticket_id"],
            "customer_id": ticket["customer_id"],
            "customer_message": ticket["customer_message"],
            "category": ticket["category"],
            "sentiment": ticket["sentiment"],
            "priority": ticket["priority"],
            "confidence": ticket.get("confidence", {})
        }

        return analysis
