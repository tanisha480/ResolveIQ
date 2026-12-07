
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from app.services.rag.rag_engine import (
    RAGKnowledgeEngine,
    KNOWLEDGE_BASE_DIR
)
from app.services.rag.answer_generator import RAGAnswerGenerator


router = APIRouter(
    prefix="/api/v1/rag",
    tags=["RAG Knowledge Engine"]
)


# Initialize RAG services
rag_engine = RAGKnowledgeEngine()
answer_generator = RAGAnswerGenerator()


# Request schema for customer questions
class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )


# Uploaded knowledge documents
UPLOAD_DIR = KNOWLEDGE_BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/ingest")
async def ingest_knowledge_document(
    file: UploadFile = File(...)
):
    """Upload and ingest a PDF or TXT knowledge document."""

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )

    filename = Path(file.filename).name
    file_extension = Path(filename).suffix.lower()

    if file_extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT documents are supported."
        )

    try:
        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded document is empty."
            )

        file_path = UPLOAD_DIR / filename
        file_path.write_bytes(file_content)

        result = rag_engine.ingest_document(file_path)

        return {
            "module": "RAG Knowledge Engine",
            "status": "ingestion_completed",
            "result": result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/search")
def search_knowledge(
    query: str = Query(..., min_length=3),
    top_k: int = Query(default=3, ge=1, le=10)
):
    """Search the knowledge base using semantic similarity."""

    try:
        results = rag_engine.search_knowledge(
            query=query,
            top_k=top_k
        )

        return {
            "module": "RAG Knowledge Engine",
            "status": "search_completed",
            "query": query,
            "results_found": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/ask")
def ask_knowledge_base(request: AskRequest):
    """Retrieve knowledge and generate an answer using Groq."""

    try:
        retrieved_context = rag_engine.search_knowledge(
            query=request.question,
            top_k=request.top_k
        )

        answer = answer_generator.generate_answer(
            question=request.question,
            retrieved_context=retrieved_context
        )

        return {
            "module": "RAG Knowledge Engine",
            "status": "answer_generated",
            "question": request.question,
            "answer": answer,
            "sources": [
                {
                    "source": item["source"],
                    "distance": item["distance"]
                }
                for item in retrieved_context
            ]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
