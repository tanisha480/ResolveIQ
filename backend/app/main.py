
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.tickets import router as ticket_router
from app.api.signalmesh import router as signalmesh_router
from app.api.rag import router as rag_router
from app.api.approvals import router as approval_router

from app.database.database import initialize_database


# Initialize the ResolveIQ application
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


# Allow our future React frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Homepage endpoint
@app.get("/")
def home():
    return {
        "project": "ResolveIQ",
        "message": "Welcome to ResolveIQ!",
        "status": "running",
        "version": "0.1.0"
    }


# Backend health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ResolveIQ Backend"
    }


# Project information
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
