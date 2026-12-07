
import { useCallback, useEffect, useState } from "react";
import {
  Bot,
  Brain,
  Search,
  FileText,
  ShieldCheck,
  Play,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Copy,
  Sparkles,
} from "lucide-react";
import api from "./api";
import "./AIAssistantPage.css";

function AIAssistantPage() {
  const [tickets, setTickets] = useState([]);
  const [selectedTicketId, setSelectedTicketId] = useState("");
  const [workflow, setWorkflow] = useState(null);
  const [loadingTickets, setLoadingTickets] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadTickets = useCallback(async () => {
    setLoadingTickets(true);
    setError("");

    try {
      const response = await api.get("/api/v1/tickets/");
      const data = Array.isArray(response.data) ? response.data : [];

      setTickets(data);

      setSelectedTicketId((current) => {
        if (current && data.some((ticket) => String(ticket.ticket_id) === current)) {
          return current;
        }

        return data.length ? String(data[0].ticket_id) : "";
      });
    } catch (err) {
      console.error("Could not load tickets:", err);
      setError(
        err.response?.data?.detail ||
        "Could not load tickets. Check that the ResolveIQ backend is running."
      );
    } finally {
      setLoadingTickets(false);
    }
  }, []);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  const selectedTicket = tickets.find(
    (ticket) => String(ticket.ticket_id) === selectedTicketId
  );

  const processTicket = async () => {
    if (!selectedTicketId) {
      setError("Please select a ticket first.");
      return;
    }

    setProcessing(true);
    setError("");
    setSuccess("");
    setWorkflow(null);

    try {
      const response = await api.post(
        `/api/v1/tickets/${encodeURIComponent(selectedTicketId)}/process`
      );

      setWorkflow(response.data);
      setSuccess("The multi-agent workflow completed successfully.");
    } catch (err) {
      console.error("AI workflow failed:", err);

      const detail = err.response?.data?.detail;

      if (err.response?.status === 409) {
        setError(
          "This ticket already has an approval record. Select a different ticket to run the workflow."
        );
      } else {
        setError(
          detail ||
          "The AI workflow could not be completed. Check the backend terminal for details."
        );
      }
    } finally {
      setProcessing(false);
    }
  };

  const copyResponse = async () => {
    const draft = workflow?.response_result?.draft_response;

    if (!draft) return;

    try {
      await navigator.clipboard.writeText(draft);
      setSuccess("Draft response copied to clipboard.");
    } catch {
      setError("Could not copy the response. Please select and copy it manually.");
    }
  };

  const ticketAnalysis = workflow?.ticket_analysis;
  const knowledgeResult = workflow?.knowledge_result;
  const responseResult = workflow?.response_result;
  const approvalResult = workflow?.approval_result;
  const incidentResult = workflow?.incident_investigation;

  const stages = [
    {
      name: "Ticket Analysis",
      description: "Classifies the customer's issue and urgency",
      icon: Brain,
      completed: Boolean(ticketAnalysis),
    },
    {
      name: "SignalMesh Investigation",
      description: "Checks for related customer complaint patterns",
      icon: Search,
      completed: Boolean(incidentResult),
    },
    {
      name: "Knowledge Retrieval",
      description: "Finds relevant information in the knowledge base",
      icon: FileText,
      completed: Boolean(knowledgeResult),
    },
    {
      name: "Response Drafting",
      description: "Creates a customer-ready response",
      icon: Bot,
      completed: Boolean(responseResult),
    },
    {
      name: "Human Approval",
      description: "Saves the draft for administrator review",
      icon: ShieldCheck,
      completed: Boolean(approvalResult),
    },
  ];

  return (
    <div className="ai-assistant-page">
      <section className="ai-welcome">
        <div>
          <div className="ai-eyebrow">
            <Sparkles size={14} />
            RESOLVEIQ MULTI-AGENT SYSTEM
          </div>

          <h1>
            AI Assistant<span>.</span>
          </h1>

          <p>
            Investigate customer tickets, retrieve knowledge, and draft
            intelligent support responses with human oversight.
          </p>
        </div>

        <div className="ai-header-icon">
          <Bot size={32} />
        </div>
      </section>

      {error && (
        <div className="ai-message ai-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className="ai-message ai-success">
          <CheckCircle2 size={18} />
          <span>{success}</span>
        </div>
      )}

      <section className="ai-panel ai-ticket-selector">
        <div className="ai-panel-heading">
          <div>
            <h2>Select a customer ticket</h2>
            <p>Choose an existing ticket from your ResolveIQ database.</p>
          </div>

          <button
            className="ai-refresh-button"
            onClick={loadTickets}
            disabled={loadingTickets || processing}
          >
            <RefreshCw size={15} />
            Refresh
          </button>
        </div>

        {loadingTickets ? (
          <p className="ai-muted">Loading saved tickets...</p>
        ) : tickets.length === 0 ? (
          <p className="ai-muted">
            No tickets found. Create a ticket before using the AI Assistant.
          </p>
        ) : (
          <>
            <label className="ai-label" htmlFor="ai-ticket-select">
              Customer ticket
            </label>

            <select
              id="ai-ticket-select"
              className="ai-select"
              value={selectedTicketId}
              onChange={(event) => {
                setSelectedTicketId(event.target.value);
                setWorkflow(null);
                setError("");
                setSuccess("");
              }}
              disabled={processing}
            >
              {tickets.map((ticket) => (
                <option
                  key={ticket.ticket_id}
                  value={String(ticket.ticket_id)}
                >
                  {String(ticket.ticket_id).slice(0, 8)} —{" "}
                  {ticket.customer_id} — {ticket.category}
                </option>
              ))}
            </select>

            {selectedTicket && (
              <div className="ai-ticket-preview">
                <div className="ai-ticket-meta">
                  <span>Customer: <strong>{selectedTicket.customer_id}</strong></span>
                  <span>Category: <strong>{selectedTicket.category}</strong></span>
                  <span>Priority: <strong>{selectedTicket.priority}</strong></span>
                  <span>Sentiment: <strong>{selectedTicket.sentiment}</strong></span>
                </div>

                <div className="ai-customer-message">
                  <span>Customer message</span>
                  <p>{selectedTicket.customer_message}</p>
                </div>
              </div>
            )}

            <button
              className="ai-run-button"
              onClick={processTicket}
              disabled={!selectedTicketId || processing}
            >
              {processing ? (
                <>
                  <RefreshCw size={17} className="ai-spinning" />
                  Running AI agents...
                </>
              ) : (
                <>
                  <Play size={17} />
                  Process ticket with AI
                </>
              )}
            </button>
          </>
        )}
      </section>

      <section className="ai-panel">
        <div className="ai-panel-heading">
          <div>
            <h2>Multi-agent workflow</h2>
            <p>Five stages working together to investigate and prepare a response.</p>
          </div>

          <span className={`ai-workflow-badge ${workflow ? "completed" : ""}`}>
            {workflow ? "Workflow completed" : "Waiting to start"}
          </span>
        </div>

        <div className="ai-stage-list">
          {stages.map((stage, index) => {
            const Icon = stage.icon;

            return (
              <div className="ai-stage" key={stage.name}>
                <div className={`ai-stage-icon ${stage.completed ? "done" : ""}`}>
                  {stage.completed ? <CheckCircle2 size={19} /> : <Icon size={19} />}
                </div>

                <div className="ai-stage-copy">
                  <strong>{index + 1}. {stage.name}</strong>
                  <span>{stage.description}</span>
                </div>

                <span className={`ai-stage-status ${stage.completed ? "done" : ""}`}>
                  {stage.completed ? "Completed" : "Waiting"}
                </span>
              </div>
            );
          })}
        </div>
      </section>

      {workflow && (
        <>
          <section className="ai-panel">
            <div className="ai-panel-heading">
              <div>
                <h2>Ticket intelligence results</h2>
                <p>Analysis returned by the Ticket Analysis Agent.</p>
              </div>
              <Brain size={21} />
            </div>

            <div className="ai-result-grid">
              <div>
                <span>Category</span>
                <strong>{ticketAnalysis?.category || "Unavailable"}</strong>
              </div>
              <div>
                <span>Sentiment</span>
                <strong>{ticketAnalysis?.sentiment || "Unavailable"}</strong>
              </div>
              <div>
                <span>Priority</span>
                <strong>{ticketAnalysis?.priority || "Unavailable"}</strong>
              </div>
              <div>
                <span>Ticket ID</span>
                <strong>{ticketAnalysis?.ticket_id || selectedTicketId}</strong>
              </div>
            </div>
          </section>

          <section className="ai-panel">
            <div className="ai-panel-heading">
              <div>
                <h2>Knowledge retrieval</h2>
                <p>Answer generated from the available knowledge base.</p>
              </div>
              <FileText size={21} />
            </div>

            <div className="ai-answer">
              {knowledgeResult?.answer || "No answer was returned."}
            </div>

            <div className="ai-sources">
              <strong>Knowledge sources</strong>

              {knowledgeResult?.sources?.length ? (
                knowledgeResult.sources.map((source, index) => (
                  <div className="ai-source" key={`${source.source}-${index}`}>
                    <span>{source.source}</span>
                    <small>
                      Distance: {Number(source.distance).toFixed(3)}
                    </small>
                  </div>
                ))
              ) : (
                <p className="ai-muted">No relevant knowledge sources returned.</p>
              )}
            </div>
          </section>

          <section className="ai-panel">
            <div className="ai-panel-heading">
              <div>
                <h2>Customer response draft</h2>
                <p>Review the AI-generated response before approval.</p>
              </div>

              <button
                className="ai-refresh-button"
                onClick={copyResponse}
                disabled={!responseResult?.draft_response}
              >
                <Copy size={15} />
                Copy draft
              </button>
            </div>

            <div className="ai-draft">
              {responseResult?.draft_response || "No response draft returned."}
            </div>

            <div className="ai-approval-notice">
              <ShieldCheck size={18} />
              <div>
                <strong>Human approval required</strong>
                <span>
                  This response is saved for review. It is not automatically
                  sent to the customer.
                </span>
              </div>
            </div>

            <div className="ai-approval-result">
              <span>Approval status</span>
              <strong>
                {approvalResult?.status || "Submitted for review"}
              </strong>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

export default AIAssistantPage;
