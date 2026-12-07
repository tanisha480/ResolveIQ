
import "./App.css";
import { useCallback, useEffect, useMemo, useState } from "react";
import api from "./api";
import SignalMeshPage from "./SignalMeshPage";
import AIAssistantPage from "./AIAssistantPage";

import {
  Activity, ArrowUpRight, Bell, Bot, Check, ChevronDown,
  CircleAlert, Command, LayoutDashboard, LifeBuoy, Menu,
  MessageSquare, MoreHorizontal, Search, ShieldCheck,
  Sparkles, Ticket, TrendingUp, X, Zap,
} from "lucide-react";

import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer,
  Tooltip, XAxis, YAxis, BarChart, Bar, Cell,
} from "recharts";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Tickets", icon: Ticket },
  { label: "SignalMesh", icon: Activity },
  { label: "AI Assistant", icon: Bot },
  { label: "Approvals", icon: ShieldCheck },
];

const priorityColors = {
  critical: "#f87171",
  high: "#fb923c",
  medium: "#a78bfa",
  low: "#38bdf8",
};

function StatCard({ title, value, change, icon: Icon, tone, description }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span className="stat-label">{title}</span>
        <span className={`stat-icon ${tone}`}>
          <Icon size={19} />
        </span>
      </div>

      <div className="stat-value">{value}</div>

      <div className="stat-bottom">
        <span className="stat-change">{change}</span>
        <span className="stat-description">{description}</span>
      </div>
    </div>
  );
}

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [search, setSearch] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);

  const [tickets, setTickets] = useState([]);
  const [approvals, setApprovals] = useState([]);
  const [incidentAlerts, setIncidentAlerts] = useState([]);
  const [incidentReports, setIncidentReports] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reviewingId, setReviewingId] = useState(null);

  // Fetch tickets, approvals and SignalMesh results.
  const loadDashboardData = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [
        ticketResponse,
        approvalResponse,
        incidentResponse,
      ] = await Promise.all([
        api.get("/api/v1/tickets/"),
        api.get("/api/v1/approvals/pending"),
        api.get("/api/v1/signalmesh/incidents"),
      ]);

      setTickets(
        Array.isArray(ticketResponse.data)
          ? ticketResponse.data
          : []
      );

      setApprovals(
        Array.isArray(approvalResponse.data?.approvals)
          ? approvalResponse.data.approvals
          : []
      );

      const signalMeshResults = incidentResponse.data?.results || {};

      setIncidentAlerts(
        Array.isArray(signalMeshResults.incident_alerts)
          ? signalMeshResults.incident_alerts
          : []
      );

      setIncidentReports(
        Array.isArray(signalMeshResults.incident_intelligence_reports)
          ? signalMeshResults.incident_intelligence_reports
          : []
      );

    } catch (err) {
      console.error("Dashboard data loading failed:", err);

      setError(
        err.response
          ? `Backend returned an error: ${err.response.status}`
          : "Cannot connect to ResolveIQ backend. Check that port 8001 is running."
      );

    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboardData();
  }, [loadDashboardData]);

  // Search actual tickets.
  const filteredTickets = useMemo(() => {
    const term = search.toLowerCase().trim();

    return tickets.filter((ticket) =>
      [
        ticket.ticket_id,
        ticket.customer_id,
        ticket.customer_message,
        ticket.category,
        ticket.priority,
        ticket.status,
      ].some((field) =>
        String(field ?? "").toLowerCase().includes(term)
      )
    );
  }, [tickets, search]);

  // Calculate actual ticket statistics.
  const totalTickets = tickets.length;

  const resolvedTickets = tickets.filter(
    (ticket) =>
      ["resolved", "closed"].includes(
        String(ticket.status).toLowerCase()
      )
  ).length;

  const pendingApprovals = approvals.length;

  const activeIncidents = incidentAlerts.length;

  // Actual ticket priority distribution.
  const priorityData = useMemo(() => {
    const levels = ["critical", "high", "medium", "low"];

    return levels.map((level) => ({
      name: level.charAt(0).toUpperCase() + level.slice(1),
      value: tickets.filter(
        (ticket) =>
          String(ticket.priority).toLowerCase() === level
      ).length,
      color: priorityColors[level],
    }));
  }, [tickets]);

  // Count tickets by their actual creation date.
  const weeklyData = useMemo(() => {
    const days = [];

    for (let i = 6; i >= 0; i--) {
      const date = new Date();
      date.setHours(0, 0, 0, 0);
      date.setDate(date.getDate() - i);

      const dateKey = date.toLocaleDateString("en-CA");

      const dayTickets = tickets.filter((ticket) => {
        if (!ticket.created_at) return false;

        const created = new Date(ticket.created_at);

        return (
          !Number.isNaN(created.getTime()) &&
          created.toLocaleDateString("en-CA") === dateKey
        );
      });

      days.push({
        day: date.toLocaleDateString("en-US", {
          weekday: "short",
        }),
        tickets: dayTickets.length,
        resolved: dayTickets.filter(
          (ticket) =>
            ["resolved", "closed"].includes(
              String(ticket.status).toLowerCase()
            )
        ).length,
      });
    }

    return days;
  }, [tickets]);

  // Submit real approval decisions to the backend.
  const reviewApproval = async (ticketId, decision) => {
    setReviewingId(ticketId);
    setError("");

    try {
      await api.post(
        `/api/v1/approvals/${encodeURIComponent(ticketId)}/review`,
        {
          decision,
          reviewer: "Support Manager",
          comment: `Reviewed through the ResolveIQ dashboard: ${decision}.`,
        }
      );

      await loadDashboardData();

    } catch (err) {
      console.error("Approval review failed:", err);

      setError(
        err.response?.data?.detail ||
        "Could not submit the approval decision."
      );

    } finally {
      setReviewingId(null);
    }
  };

  const pageTitle =
    activePage === "Overview"
      ? "Dashboard overview"
      : activePage;

  return (
    <div className="app-shell">

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>

        <div className="brand">
          <div className="brand-mark">
            <Command size={23} />
          </div>

          <div>
            <div className="brand-name">
              Resolve<span>IQ</span>
            </div>

            <div className="brand-caption">
              INTELLIGENCE PLATFORM
            </div>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileOpen(false)}
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-switch">
          <div className="workspace-avatar">R</div>

          <div className="workspace-copy">
            <strong>ResolveIQ Workspace</strong>
            <span>Administrator</span>
          </div>

          <ChevronDown size={16} />
        </div>

        <div className="nav-heading">WORKSPACE</div>

        <nav className="nav-list">
          {navigation.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-link ${
                activePage === label ? "active" : ""
              }`}
              onClick={() => {
                setActivePage(label);
                setMobileOpen(false);
              }}
            >
              <Icon size={18} strokeWidth={1.8} />

              <span>{label}</span>

              {label === "Tickets" && (
                <small>{totalTickets}</small>
              )}

              {label === "Approvals" && (
                <small>{pendingApprovals}</small>
              )}

              {label === "SignalMesh" && (
                <small>{activeIncidents}</small>
              )}
            </button>
          ))}
        </nav>

        <div className="nav-heading tools-heading">
          TOOLS
        </div>

        <nav className="nav-list">
          <button
            className={`nav-link ${
              activePage === "Knowledge Base" ? "active" : ""
            }`}
            onClick={() => {
              setActivePage("Knowledge Base");
              setMobileOpen(false);
            }}
          >
            <LifeBuoy size={18} />
            <span>Knowledge Base</span>
          </button>

          <button
            className={`nav-link ${
              activePage === "Analytics" ? "active" : ""
            }`}
            onClick={() => {
              setActivePage("Analytics");
              setMobileOpen(false);
            }}
          >
            <TrendingUp size={18} />
            <span>Analytics</span>
          </button>
        </nav>

        <div className="sidebar-bottom">

          <div className="upgrade-card">
            <div className="upgrade-icon">
              <Sparkles size={17} />
            </div>

            <strong>AI-powered support</strong>

            <p>
              Your support intelligence, all in one place.
            </p>

            <span>
              EXPLORE PLATFORM <ArrowUpRight size={13} />
            </span>
          </div>

          <div className="profile">
            <div className="profile-avatar">T</div>

            <div className="profile-copy">
              <strong>Team Admin</strong>
              <span>admin@resolveiq.ai</span>
            </div>

            <MoreHorizontal size={19} />
          </div>

        </div>
      </aside>

      {mobileOpen && (
        <div
          className="mobile-overlay"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* MAIN CONTENT */}
      <main className="main-area">

        <header className="topbar">

          <div className="topbar-left">

            <button
              className="mobile-menu"
              onClick={() => setMobileOpen(true)}
            >
              <Menu size={21} />
            </button>

            <div className="breadcrumb">
              Workspace <span>/</span>
              <strong>{activePage}</strong>
            </div>

          </div>

          <div className="topbar-actions">

            <div className="system-status">
              <span className="status-dot" />
              Backend connected
            </div>

            <button
              className="icon-button notification-button"
              aria-label="Notifications"
            >
              <Bell size={19} />
              <i />
            </button>

            <div className="top-avatar">T</div>

          </div>
        </header>

        <div className="page-content">

          {/* DEDICATED SIGNALMESH PAGE */}
          {activePage === "SignalMesh" ? (

            <SignalMeshPage />

          ) : activePage === "AI Assistant" ? (

            /* DEDICATED AI ASSISTANT PAGE */
            <AIAssistantPage />

          ) : (

            <>

              {/* WELCOME */}
              <section className="welcome-row">

                <div>
                  <div className="eyebrow">
                    <Sparkles size={14} />
                    YOUR SUPPORT COMMAND CENTER
                  </div>

                  <h1>
                    {pageTitle}
                    <span className="heading-dot">.</span>
                  </h1>

                  <p className="page-subtitle">
                    Live customer operations data from your ResolveIQ backend.
                  </p>
                </div>

                <div className="welcome-actions">

                  <button
                    className="secondary-button"
                    onClick={loadDashboardData}
                    disabled={loading}
                  >
                    <Activity size={16} />
                    {loading ? "Refreshing..." : "Refresh data"}
                  </button>

                  <button
                    className="primary-button"
                    onClick={() => setActivePage("Tickets")}
                  >
                    <Ticket size={16} />
                    Explore tickets
                  </button>

                </div>
              </section>

              {/* ERROR MESSAGE */}
              {error && (
                <div
                  className="panel"
                  style={{ padding: 16, marginBottom: 18 }}
                >
                  <strong>Connection / request error</strong>

                  <p>{error}</p>

                  <button
                    className="secondary-button"
                    onClick={loadDashboardData}
                  >
                    Try again
                  </button>
                </div>
              )}

              {/* LOADING MESSAGE */}
              {loading && (
                <div
                  className="panel"
                  style={{ padding: 18, marginBottom: 18 }}
                >
                  Loading live ResolveIQ data...
                </div>
              )}

              {/* STATISTICS */}
              <section className="stats-grid">

                <StatCard
                  title="Total tickets"
                  value={loading ? "—" : totalTickets}
                  change="Live data"
                  description="Saved in SQLite"
                  icon={Ticket}
                  tone="violet"
                />

                <StatCard
                  title="Resolved tickets"
                  value={loading ? "—" : resolvedTickets}
                  change="Live data"
                  description="Closed or resolved"
                  icon={Check}
                  tone="green"
                />

                <StatCard
                  title="Active incidents"
                  value={loading ? "—" : activeIncidents}
                  change="SignalMesh"
                  description="Detected incident alerts"
                  icon={Zap}
                  tone="orange"
                />

                <StatCard
                  title="Pending approvals"
                  value={loading ? "—" : pendingApprovals}
                  change="Live data"
                  description="Waiting for review"
                  icon={ShieldCheck}
                  tone="blue"
                />

              </section>

              {/* CHARTS */}
              <section className="charts-grid">

                <div className="panel chart-panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Ticket activity</h2>
                      <p>
                        Actual incoming and resolved tickets · Last 7 days
                      </p>
                    </div>
                  </div>

                  <div className="chart-legend">
                    <span>
                      <i className="legend-dot violet-dot" />
                      Incoming tickets
                    </span>

                    <span>
                      <i className="legend-dot blue-dot" />
                      Resolved
                    </span>
                  </div>

                  <div className="activity-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={weeklyData}>

                        <defs>
                          <linearGradient
                            id="ticketGradient"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#9475ff"
                              stopOpacity={0.3}
                            />
                            <stop
                              offset="95%"
                              stopColor="#9475ff"
                              stopOpacity={0}
                            />
                          </linearGradient>

                          <linearGradient
                            id="resolvedGradient"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#38bdf8"
                              stopOpacity={0.18}
                            />
                            <stop
                              offset="95%"
                              stopColor="#38bdf8"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>

                        <CartesianGrid
                          stroke="#24263a"
                          strokeDasharray="4 5"
                          vertical={false}
                        />

                        <XAxis
                          dataKey="day"
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: "#85869b", fontSize: 12 }}
                          dy={10}
                        />

                        <YAxis
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: "#85869b", fontSize: 12 }}
                          allowDecimals={false}
                        />

                        <Tooltip
                          contentStyle={{
                            background: "#17192a",
                            border: "1px solid #34364c",
                            borderRadius: 10,
                            color: "#fff",
                          }}
                        />

                        <Area
                          type="monotone"
                          dataKey="tickets"
                          stroke="#a78bfa"
                          strokeWidth={2.5}
                          fill="url(#ticketGradient)"
                        />

                        <Area
                          type="monotone"
                          dataKey="resolved"
                          stroke="#38bdf8"
                          strokeWidth={2}
                          fill="url(#resolvedGradient)"
                        />

                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* PRIORITY CHART */}
                <div className="panel priority-panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Ticket priorities</h2>
                      <p>Distribution by actual urgency</p>
                    </div>

                    <button
                      className="icon-button subtle-button"
                      aria-label="More options"
                    >
                      <MoreHorizontal size={19} />
                    </button>
                  </div>

                  <div className="priority-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={priorityData}
                        layout="vertical"
                        margin={{ left: 0, right: 20 }}
                      >

                        <XAxis
                          type="number"
                          hide
                          allowDecimals={false}
                        />

                        <YAxis
                          type="category"
                          dataKey="name"
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: "#a6a7b9", fontSize: 12 }}
                          width={67}
                        />

                        <Tooltip
                          cursor={{ fill: "#24263a" }}
                          contentStyle={{
                            background: "#17192a",
                            border: "1px solid #34364c",
                            borderRadius: 10,
                            color: "#fff",
                          }}
                        />

                        <Bar
                          dataKey="value"
                          radius={[0, 6, 6, 0]}
                          barSize={13}
                        >
                          {priorityData.map((entry) => (
                            <Cell
                              key={entry.name}
                              fill={entry.color}
                            />
                          ))}
                        </Bar>

                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <div className="priority-foot">
                    <span>
                      <span className="status-dot" />
                      Actual ticket records
                    </span>

                    <strong>{totalTickets} tickets</strong>
                  </div>

                </div>
              </section>

              {/* TICKETS AND SIGNALMESH */}
              <section className="bottom-grid">

                {/* RECENT TICKETS */}
                <div className="panel tickets-panel">

                  <div className="panel-heading tickets-heading">
                    <div>
                      <h2>Recent tickets</h2>
                      <p>Customer conversations from SQLite</p>
                    </div>

                    <button
                      className="text-button"
                      onClick={() => setActivePage("Tickets")}
                    >
                      View all <ArrowUpRight size={15} />
                    </button>
                  </div>

                  <div className="table-toolbar">

                    <div className="search-box">
                      <Search size={16} />

                      <input
                        value={search}
                        onChange={(event) =>
                          setSearch(event.target.value)
                        }
                        placeholder="Search tickets..."
                      />
                    </div>

                    <span className="demo-label">
                      LIVE DATA
                    </span>

                  </div>

                  <div className="table-wrap">
                    <table>

                      <thead>
                        <tr>
                          <th>Ticket / Customer ID</th>
                          <th>Category</th>
                          <th>Priority</th>
                          <th>Status</th>
                        </tr>
                      </thead>

                      <tbody>

                        {filteredTickets.slice(0, 8).map((ticket) => {
                          const priority = String(
                            ticket.priority || "unknown"
                          ).toLowerCase();

                          const status = String(
                            ticket.status || "unknown"
                          ).toLowerCase();

                          return (
                            <tr key={ticket.ticket_id}>

                              <td>
                                <div className="customer-cell">

                                  <div className="customer-avatar purple">
                                    {String(
                                      ticket.customer_id || "C"
                                    ).slice(0, 2)}
                                  </div>

                                  <div>
                                    <strong>
                                      {String(ticket.ticket_id).slice(0, 8)}...
                                    </strong>
                                    <span>{ticket.customer_id}</span>
                                  </div>

                                </div>
                              </td>

                              <td>
                                <span className="category-text">
                                  {ticket.category || "Unclassified"}
                                </span>
                              </td>

                              <td>
                                <span className={`priority-pill ${priority}`}>
                                  {priority}
                                </span>
                              </td>

                              <td>
                                <span
                                  className={`ticket-status ${status.replaceAll(
                                    " ",
                                    "-"
                                  )}`}
                                >
                                  <i />
                                  {status}
                                </span>
                              </td>

                            </tr>
                          );
                        })}

                        {!loading && filteredTickets.length === 0 && (
                          <tr>
                            <td colSpan="4" className="empty-state">
                              No matching tickets found.
                            </td>
                          </tr>
                        )}

                      </tbody>
                    </table>
                  </div>
                </div>

                {/* SIGNALMESH INCIDENTS */}
                <div className="panel incident-panel">

                  <div className="panel-heading">
                    <div>
                      <h2>SignalMesh insights</h2>
                      <p>Live semantic incident intelligence</p>
                    </div>

                    <span className="live-badge">
                      <i />
                      LIVE
                    </span>
                  </div>

                  <div className="incident-list">

                    {incidentReports.slice(0, 3).map((report, index) => {
                      const summary = report.incident_summary || {};
                      const severity = String(
                        summary.severity || "low"
                      ).toLowerCase();

                      return (
                        <div className="incident-item" key={index}>

                          <div
                            className={`incident-symbol ${
                              severity === "critical" || severity === "high"
                                ? "incident-high"
                                : "incident-medium"
                            }`}
                          >
                            <CircleAlert size={18} />
                          </div>

                          <div className="incident-info">

                            <strong>
                              {summary.common_theme || "Related customer complaints"}
                            </strong>

                            <span>
                              {summary.total_related_tickets || 0} related tickets
                              {" · "}
                              {summary.affected_customers || 0} affected customers
                            </span>

                            <div className="incident-meta">
                              <b>
                                {severity.toUpperCase()} severity
                              </b>
                              {" · "}
                              {summary.incident_status || "suspected"}
                            </div>

                          </div>
                        </div>
                      );
                    })}

                    {!loading && incidentReports.length === 0 && (
                      <div className="empty-approvals">
                        No semantic incident clusters detected.
                      </div>
                    )}

                    {incidentAlerts.length > 0 && (
                      <div className="incident-item">

                        <div className="incident-symbol incident-high">
                          <Zap size={18} />
                        </div>

                        <div className="incident-info">
                          <strong>Time-window incident alert</strong>

                          <span>
                            {incidentAlerts[0].incident_type}
                            {" · "}
                            {incidentAlerts[0].ticket_count} tickets
                          </span>

                          <div className="incident-meta">
                            <b>
                              {String(
                                incidentAlerts[0].severity || "unknown"
                              ).toUpperCase()}
                              {" "}
                              SEVERITY
                            </b>
                            {" · "}
                            {incidentAlerts[0].time_window_minutes} minute window
                          </div>
                        </div>

                      </div>
                    )}

                  </div>

                  <button
                    className="incident-footer"
                    onClick={() => setActivePage("SignalMesh")}
                  >
                    Explore incident intelligence
                    <ArrowUpRight size={15} />
                  </button>

                </div>
              </section>

              {/* HUMAN APPROVAL QUEUE */}
              <section className="panel approvals-panel">

                <div className="panel-heading">

                  <div>
                    <h2>Human approval queue</h2>
                    <p>
                      Review AI-generated responses before they reach customers
                    </p>
                  </div>

                  <span className="queue-count">
                    {pendingApprovals} pending
                  </span>

                </div>

                {approvals.map((approval) => (
                  <div
                    className="approval-row"
                    key={approval.ticket_id}
                  >

                    <div className="approval-icon">
                      <MessageSquare size={19} />
                    </div>

                    <div className="approval-copy">
                      <strong>
                        Response for ticket {approval.ticket_id}
                      </strong>

                      <span>
                        {approval.ticket_id} · AI response draft
                      </span>
                    </div>

                    <span className="approval-status pending">
                      Pending
                    </span>

                    <div className="approval-actions">

                      <button
                        className="reject-button"
                        disabled={reviewingId === approval.ticket_id}
                        onClick={() =>
                          reviewApproval(approval.ticket_id, "rejected")
                        }
                      >
                        Reject
                      </button>

                      <button
                        className="approve-button"
                        disabled={reviewingId === approval.ticket_id}
                        onClick={() =>
                          reviewApproval(approval.ticket_id, "approved")
                        }
                      >
                        <Check size={14} />

                        {reviewingId === approval.ticket_id
                          ? "Saving..."
                          : "Approve"}
                      </button>

                    </div>
                  </div>
                ))}

                {!loading && approvals.length === 0 && (
                  <div className="empty-approvals">
                    No pending approval requests.
                  </div>
                )}

              </section>

              {/* FOOTER */}
              <footer className="footer">

                <span>
                  © 2026 ResolveIQ · AI Customer Operations
                </span>

                <span>
                  <span className="status-dot" />
                  Connected to ResolveIQ API
                </span>

              </footer>

            </>

          )}

        </div>
      </main>
    </div>
  );
}

export default App;
