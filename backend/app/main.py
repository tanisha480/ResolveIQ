
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.tickets import router as ticket_router
from app.api.signalmesh import router as signalmesh_router
from app.api.rag import router as rag_router
from app.api.approvals import router as approval_router

from app.database.database import initialize_database


app = FastAPI(
    title="ResolveIQ API",
    description="Agentic AI Customer Operations and Support Intelligence Platform",
    version="0.1.0"
)


# Initialize SQLite database tables
initialize_database()


# Register API routers
app.include_router(ticket_router)
app.include_router(signalmesh_router)
app.include_router(rag_router)
app.include_router(approval_router)


# Frontend CORS configuration
frontend_url = os.getenv("FRONTEND_URL", "").rstrip("/")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if frontend_url:
    allowed_origins.append(frontend_url)


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "project": "ResolveIQ",
        "message": "Welcome to ResolveIQ!",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ResolveIQ Backend"
    }


@app.get("/api/v1/system")
def system_information():
    return {
        "application": "ResolveIQ",
        "architecture": "Agentic AI",
        "modules": [
            "Ticket Intelligence",
            "SignalMesh",
            "RAG Knowledge Engine",
            "Multi-Agent Orchestration",
            "Human Approval"
        ],
        "status": "running"
    }
