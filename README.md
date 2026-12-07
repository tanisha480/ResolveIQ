# ResolveIQ – Agentic AI Customer Operations & Support Intelligence Platform

ResolveIQ is an AI-powered customer support intelligence platform that combines machine learning, semantic incident detection, Retrieval-Augmented Generation (RAG), multi-agent orchestration, and human-in-the-loop approval to improve customer support operations.

Instead of simply classifying support tickets, ResolveIQ analyzes customer issues, identifies related incidents, retrieves relevant knowledge, drafts contextual responses, and routes those responses for human approval.

## Key Features

### 1. AI-Powered Ticket Intelligence
- Automatic ticket categorization.
- Customer sentiment classification.
- Ticket priority prediction.
- ML-based ticket analysis and confidence scores.

### 2. SignalMesh – Semantic Incident Intelligence
- Detects related customer complaints using semantic similarity.
- Identifies emerging issue clusters.
- Detects duplicate complaints.
- Analyzes affected customers and ticket patterns.
- Generates incident insights and recommendations.

### 3. RAG Knowledge Engine
- Retrieves relevant information from the internal support knowledge base.
- Uses Sentence Transformers for semantic embeddings.
- Stores and searches document embeddings with ChromaDB.
- Generates contextual answers using Groq.
- Supports knowledge document ingestion and retrieval.

### 4. Multi-Agent AI Orchestration
ResolveIQ coordinates specialized agents:

1. **Ticket Analysis Agent:** Analyzes incoming support requests.
2. **Knowledge Retrieval Agent:** Finds relevant policies and support information.
3. **Response Drafting Agent:** Creates contextual customer responses.
4. **Orchestrator:** Coordinates the agent workflow and supporting incident investigation.

### 5. Human-in-the-Loop Approval
- Stores AI-generated response drafts.
- Maintains pending approval records.
- Allows authorized reviewers to approve or reject responses.
- Records reviewer details and review comments.
- Prevents duplicate approval submissions.

### 6. Interactive React Dashboard
- Customer support overview.
- AI Assistant interface.
- SignalMesh incident monitoring.
- Human approval queue.
- Visual analytics and operational insights.

## Architecture

```text
                 Customer Support Ticket
                           |
                           v
                 FastAPI Backend
                           |
                           v
                 Ticket Intelligence
              (Category / Sentiment / Priority)
                           |
                           v
                  Agent Orchestrator
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
        Ticket Agent   SignalMesh    Knowledge Agent
                           |             |
                           v             v
                    Incident Insights  RAG Engine
                                      (ChromaDB)
                                           |
                                           v
                                    Groq LLM
                                           |
                                           v
                                  Response Drafting
                                           |
                                           v
                                  Human Approval
                                           |
                                  +--------+--------+
                                  |                 |
                               Approved          Rejected
```

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React 19, Vite |
| API Communication | Axios |
| Machine Learning | Scikit-learn, Pandas, Joblib |
| Semantic AI | Sentence Transformers |
| Vector Database | ChromaDB |
| LLM Integration | Groq |
| Database | SQLite |
| Data Validation | Pydantic |
| Visualization | Recharts |
| Icons | Lucide React, React Icons |
| Testing | Pytest |

## Project Structure

```text
ResolveIQ/
|
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── tickets.py
│   │   │   ├── signalmesh.py
│   │   │   ├── rag.py
│   │   │   └── approvals.py
│   │   │
│   │   ├── database/
│   │   │   └── database.py
│   │   │
│   │   ├── models/
│   │   │   ├── category_classifier.joblib
│   │   │   ├── priority_classifier.joblib
│   │   │   └── sentiment_classifier.joblib
│   │   │
│   │   ├── schemas/
│   │   │   └── ticket.py
│   │   │
│   │   └── services/
│   │       ├── agents/
│   │       │   ├── ticket_analysis_agent.py
│   │       │   ├── knowledge_agent.py
│   │       │   ├── response_agent.py
│   │       │   └── orchestrator.py
│   │       │
│   │       ├── rag/
│   │       │   ├── rag_engine.py
│   │       │   └── answer_generator.py
│   │       │
│   │       ├── approval_service.py
│   │       ├── signalmesh.py
│   │       ├── ticket_intelligence.py
│   │       ├── category_classifier.py
│   │       └── sentiment_priority.py
│   │
│   ├── requirements.txt
│   └── test_*.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── AIAssistantPage.jsx
│   │   ├── SignalMeshPage.jsx
│   │   └── api.js
│   │
│   └── package.json
│
├── datasets/
├── deployment/
├── docs/
├── evaluation/
├── research/
└── start_resolveiq.ps1
```

## Installation and Setup

### Prerequisites

- Python 3.11 or newer.
- Node.js and npm.
- Git.
- A Groq API key for LLM-powered response generation.

### 1. Clone the repository

```bash
git clone https://github.com/tanisha480/ResolveIQ.git
cd ResolveIQ
```

### 2. Set up the backend

```powershell
cd backend

python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt

pip install chromadb sentence-transformers groq pypdf
```

### 3. Configure environment variables

Create a `.env` file inside the backend directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Never commit your actual API key to GitHub.

### 4. Start the backend

Run from the backend directory:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Backend:

`http://127.0.0.1:8001`

Interactive API documentation:

`http://127.0.0.1:8001/docs`

### 5. Set up the frontend

Open another terminal:

```powershell
cd frontend

npm install

npm run dev
```

Frontend:

`http://localhost:5173`

Keep both development servers running while using the application.

## API Endpoints

| Module | Method | Endpoint |
|---|---|---|
| Health | GET | `/health` |
| System Information | GET | `/api/v1/system` |
| Create Ticket | POST | `/api/v1/tickets/` |
| Process Ticket | POST | `/api/v1/tickets/{ticket_id}/process` |
| SignalMesh Incidents | GET | `/api/v1/signalmesh/incidents` |
| RAG Ingestion | POST | `/api/v1/rag/ingest` |
| RAG Search | GET | `/api/v1/rag/search` |
| RAG Question Answering | POST | `/api/v1/rag/ask` |
| Pending Approvals | GET | `/api/v1/approvals/pending` |
| Review Approval | POST | `/api/v1/approvals/{ticket_id}/review` |

Refer to the interactive Swagger documentation for request schemas and additional endpoints.

## Testing

ResolveIQ uses Pytest for backend testing.

Run the complete test suite:

```powershell
cd backend

python -m pytest -q
```

Latest verified test result:

```text
3 passed, 1 warning in 27.17s
```

The warning was a third-party OpenTelemetry deprecation warning.

## Production Build

To create a production frontend build:

```powershell
cd frontend

npm run build
```

The generated production files are stored in:

```text
frontend/dist/
```

The build has been successfully verified.

## Security Considerations

- Keep API keys in environment variables.
- Exclude `.env` from version control.
- Do not publish local customer databases or private customer records.
- Review AI-generated responses before sending them to customers.
- Use human approval for consequential customer communications.

## Future Improvements

- Advanced model evaluation and benchmarking.
- More robust duplicate and paraphrase detection.
- Improved agent observability and workflow tracing.
- Frontend code splitting and performance optimization.
- Authentication and role-based access control.
- Production deployment and CI/CD automation.
- Expanded automated integration and end-to-end tests.

## Project Objective

ResolveIQ demonstrates how machine learning, semantic search, Retrieval-Augmented Generation, AI agents, and human oversight can work together to build an intelligent customer operations platform.

**Built as an AI/ML engineering capstone project.**
