
from pathlib import Path

from app.services.rag.rag_engine import RAGKnowledgeEngine


def main():

    engine = RAGKnowledgeEngine()

    document_path = (
        Path(__file__).resolve().parent
        / "knowledge_base"
        / "policies"
        / "refund_policy.txt"
    )

    print("\nIngesting refund policy...")

    ingestion_result = engine.ingest_document(document_path)

    print(ingestion_result)

    print("\nSearching knowledge base...")

    results = engine.search_knowledge(
        "How many days does a customer have to request a refund?",
        top_k=3
    )

    for result in results:
        print("\nSource:", result["source"])
        print("Content:", result["content"])
        print("Distance:", result["distance"])


if __name__ == "__main__":
    main()
