
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Fetch all saved tickets
export const getTickets = async () => {
  const response = await api.get("/api/v1/tickets/");
  return response.data;
};

// Fetch SignalMesh incident analysis
export const getIncidents = async () => {
  const response = await api.get("/api/v1/signalmesh/incidents");
  return response.data;
};

// Fetch responses waiting for human approval
export const getPendingApprovals = async () => {
  const response = await api.get("/api/v1/approvals/pending");
  return response.data;
};

// Approve or reject a response
export const reviewApproval = async (
  ticketId,
  decision,
  reviewer,
  comment = ""
) => {
  const response = await api.post(
    `/api/v1/approvals/${encodeURIComponent(ticketId)}/review`,
    {
      decision,
      reviewer,
      comment,
    }
  );

  return response.data;
};

export default api;
