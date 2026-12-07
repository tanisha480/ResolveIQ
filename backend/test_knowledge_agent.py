
from app.services.agents.knowledge_agent import KnowledgeRetrievalAgent


agent = KnowledgeRetrievalAgent()

question = "Can I request a refund after 5 days?"

result = agent.retrieve_knowledge(question)

print("\nKnowledge Retrieval Agent Result:")
print(result)
