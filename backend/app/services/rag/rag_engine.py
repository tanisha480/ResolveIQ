
from pathlib import Path

import chromadb

from app.services.embedding_model import get_embedding_model


# Project paths
BACKEND_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
VECTOR_STORE_DIR = BACKEND_DIR / "vector_store"


class RAGKnowledgeEngine:
    """
    ResolveIQ RAG Knowledge Engine.

    Uses a shared Sentence Transformer model for document
    embeddings and semantic knowledge retrieval.
    """

    def __init__(self):
        print("Loading RAG Knowledge Engine...")

        # Reuse the shared embedding model.
        self.embedding_model = get_embedding_model()

        # Initialize persistent ChromaDB storage.
        self.client = chromadb.PersistentClient(
            path=str(VECTOR_STORE_DIR)
        )

        self.collection = self.client.get_or_create_collection(
            name="resolveiq_knowledge",
            metadata={"hnsw:space": "cosine"}
        )

        print("RAG Knowledge Engine loaded!")

    def split_into_chunks(self, text, chunk_size=500, overlap=80):
        """Split document text into overlapping chunks."""

        words = text.split()
        chunks = []
        start = 0

        while start < len(words):
            end = start + chunk_size
            chunk = " ".join(words[start:end])

            if chunk.strip():
                chunks.append(chunk)

            start += chunk_size - overlap

        return chunks

    def ingest_document(self, file_path):
        """Read a TXT or PDF document and store its chunks."""

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"Document not found: {file_path}"
            )

        if file_path.suffix.lower() == ".pdf":
            from pypdf import PdfReader

            reader = PdfReader(str(file_path))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif file_path.suffix.lower() == ".txt":
            text = file_path.read_text(encoding="utf-8-sig")

        else:
            raise ValueError(
                "Only PDF and TXT documents are supported."
            )

        chunks = self.split_into_chunks(text)

        if not chunks:
            raise ValueError(
                "No readable text found in document."
            )

        embeddings = self.embedding_model.encode(
            chunks,
            convert_to_numpy=True
        ).tolist()

        document_ids = [
            f"{file_path.stem}_{index}"
            for index in range(len(chunks))
        ]

        self.collection.upsert(
            ids=document_ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=[
                {"source": file_path.name}
                for _ in chunks
            ]
        )

        return {
            "document": file_path.name,
            "chunks_created": len(chunks),
            "status": "success"
        }

    def search_knowledge(self, query, top_k=3):
        """Find relevant knowledge chunks using semantic similarity."""

        if self.collection.count() == 0:
            return []

        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        ).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, self.collection.count())
        )

        matches = []

        # Initial relevance threshold
        max_distance = 0.65

        if results["documents"] and results["documents"][0]:

            for index, document in enumerate(results["documents"][0]):

                distance = results["distances"][0][index]

                # Reject irrelevant documents
                if distance > max_distance:
                    continue

                matches.append({
                    "content": document,
                    "source": results["metadatas"][0][index]["source"],
                    "distance": distance
                })

        return matches
