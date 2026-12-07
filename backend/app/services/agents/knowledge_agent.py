
from app.services.rag.rag_engine import RAGKnowledgeEngine
from app.services.rag.answer_generator import RAGAnswerGenerator


class KnowledgeRetrievalAgent:
    """
    Retrieves relevant company knowledge and generates
    grounded answers using ResolveIQ's existing RAG system.
    """

    def __init__(self):
        print("Initializing Knowledge Retrieval Agent...")

        self.rag_engine = RAGKnowledgeEngine()
        self.answer_generator = RAGAnswerGenerator()

        print("Knowledge Retrieval Agent initialized!")

    def retrieve_knowledge(self, question, top_k=3):
        """
        Searches the knowledge base and generates
        an answer using retrieved information.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(top_k, int) or not 1 <= top_k <= 10:
            raise ValueError("top_k must be an integer between 1 and 10.")

        retrieved_context = self.rag_engine.search_knowledge(
            query=question,
            top_k=top_k
        )

        answer = self.answer_generator.generate_answer(
            question=question,
            retrieved_context=retrieved_context
        )

        return {
            "agent": "Knowledge Retrieval Agent",
            "status": "retrieval_completed",
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "source": item["source"],
                    "distance": item["distance"]
                }
                for item in retrieved_context
            ]
        }
