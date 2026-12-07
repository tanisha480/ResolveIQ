
from app.services.agents.ticket_analysis_agent import TicketAnalysisAgent
from app.services.agents.knowledge_agent import KnowledgeRetrievalAgent
from app.services.agents.response_agent import ResponseDraftingAgent

from app.services.signalmesh import SignalMeshDetector
from app.services.approval_service import HumanApprovalService

from app.database.database import get_all_tickets
from app.api.tickets import convert_to_ticket_response


class ResolveIQOrchestrator:
    """
    Coordinates ResolveIQ agents, SignalMesh investigation,
    response drafting and human approval.
    """

    def __init__(self):
        self.ticket_agent = TicketAnalysisAgent()
        self.knowledge_agent = KnowledgeRetrievalAgent()
        self.response_agent = ResponseDraftingAgent()
        self.signalmesh_detector = SignalMeshDetector()
        self.approval_service = HumanApprovalService()

    def investigate_incidents(self):
        """
        Investigate existing tickets using SignalMesh.
        """

        ticket_rows = get_all_tickets()

        tickets = [
            convert_to_ticket_response(row)
            for row in ticket_rows
        ]

        incident_results = self.signalmesh_detector.detect_incidents(tickets)

        return {
            "status": "investigation_completed",
            "results": incident_results
        }

    def process_ticket(self, ticket):
        """
        Run the complete ResolveIQ agent workflow.
        """

        # Stage 1: Analyze the customer ticket.
        ticket_analysis = self.ticket_agent.analyze_ticket(ticket)

        # Stage 2: Investigate related incidents.
        incident_investigation = self.investigate_incidents()

        # Stage 3: Retrieve relevant knowledge.
        knowledge_result = self.knowledge_agent.retrieve_knowledge(
            question=ticket_analysis["customer_message"]
        )

        # Stage 4: Draft a customer response.
        response_result = self.response_agent.draft_response(
            ticket_analysis=ticket_analysis,
            knowledge_result=knowledge_result
        )

        # Stage 5: Submit the response for human approval.
        approval_result = self.approval_service.submit_for_approval(
            response_result
        )

        return {
            "module": "ResolveIQ Agentic Customer Operations",
            "status": "workflow_completed",
            "ticket_analysis": ticket_analysis,
            "incident_investigation": incident_investigation,
            "knowledge_result": knowledge_result,
            "response_result": response_result,
            "approval_result": approval_result,
            "requires_human_approval": True
        }
