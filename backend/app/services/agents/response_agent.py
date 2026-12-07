
import re


class ResponseDraftingAgent:
    """
    Creates professional customer-support response drafts
    using ticket analysis and retrieved knowledge.
    """

    def __init__(self):
        print("Response Drafting Agent initialized!")

    def clean_knowledge_answer(self, answer):
        """
        Cleans the retrieved AI answer to avoid duplicate
        greetings, signatures, and misleading refund promises.
        """

        answer = answer.strip()

        # Remove a greeting if the knowledge answer already has one.
        answer = re.sub(
            r"^(hello|hi|dear customer)[,!.\s]*",
            "",
            answer,
            flags=re.IGNORECASE
        )

        # Remove an existing generic support-team signature.
        answer = re.sub(
            r"\n*\s*(regards|best regards|sincerely),?\s*\n*"
            r"(resolveiq customer support team|customer support team)?\s*$",
            "",
            answer,
            flags=re.IGNORECASE
        )

        # Avoid promising that an unverified refund has been issued.
        answer = re.sub(
            r"refunds are issued to the original payment method "
            r"within 5[-–]7 business days",
            "If a refund is approved, it is returned to the "
            "original payment method. Processing typically takes "
            "5–7 business days.",
            answer,
            flags=re.IGNORECASE
        )

        return answer.strip()

    def draft_response(self, ticket_analysis, knowledge_result):

        if not isinstance(ticket_analysis, dict):
            raise ValueError(
                "Ticket analysis must be a dictionary."
            )

        if not isinstance(knowledge_result, dict):
            raise ValueError(
                "Knowledge result must be a dictionary."
            )

        required_fields = [
            "ticket_id",
            "customer_message",
            "category",
            "sentiment",
            "priority"
        ]

        for field in required_fields:
            if field not in ticket_analysis:
                raise ValueError(
                    f"Ticket analysis is missing field: {field}"
                )

        answer = knowledge_result.get("answer", "")
        sources = knowledge_result.get("sources", [])

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(
                "Knowledge result does not contain a valid answer."
            )

        if not isinstance(sources, list):
            raise ValueError(
                "Knowledge sources must be a list."
            )

        # Clean the RAG-generated answer.
        cleaned_answer = self.clean_knowledge_answer(answer)

        if not cleaned_answer:
            raise ValueError(
                "Knowledge answer is empty after cleaning."
            )

        # Build one concise, professional customer response.
        response = (
            "Hello,\n\n"
            f"{cleaned_answer}\n\n"
            "Regards,\n"
            "ResolveIQ Customer Support Team"
        )

        return {
            "agent": "Response Drafting Agent",
            "status": "draft_created",
            "ticket_id": ticket_analysis["ticket_id"],
            "category": ticket_analysis["category"],
            "priority": ticket_analysis["priority"],
            "draft_response": response,
            "knowledge_sources": sources,
            "requires_human_approval": True
        }
