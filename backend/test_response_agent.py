
from app.services.agents.response_agent import ResponseDraftingAgent


agent = ResponseDraftingAgent()

ticket_analysis = {
    "ticket_id": "TEST-001",
    "customer_id": "CUST1001",
    "customer_message": "Can I request a refund after 5 days?",
    "category": "payment",
    "sentiment": "negative",
    "priority": "high"
}

knowledge_result = {
    "answer": (
        "Yes. According to our policy, you may request "
        "a refund within 7 days of receiving your order."
    ),
    "sources": [
        {
            "source": "refund_policy.txt",
            "distance": 0.35
        }
    ]
}

result = agent.draft_response(
    ticket_analysis,
    knowledge_result
)

print("\nResponse Drafting Agent Result:")
print(result)
