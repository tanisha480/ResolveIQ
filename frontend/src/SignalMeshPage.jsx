
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  RefreshCw,
  ShieldAlert,
  Ticket,
  Users,
  Zap,
} from "lucide-react";

import { getIncidents } from "./api";
import "./SignalMeshPage.css";

function formatValue(value, fallback = "—") {
  if (value === null || value === undefined || value === "") {
    return fallback;
  }

  return value;
}

function formatList(value) {
  if (!Array.isArray(value)) return [];

  return value.map((item) => {
    if (typeof item === "string") return item;

    if (item && typeof item === "object") {
      return (
        item.keyword ||
        item.category ||
        item.name ||
        item.label ||
        item.ticket_id ||
        item.recommendation ||
        JSON.stringify(item)
      );
    }

    return String(item);
  });
}

function getSeverityClass(severity) {
  const value = String(severity || "unknown").toLowerCase();

  if (value === "critical") return "severity-critical";
  if (value === "high") return "severity-high";
  if (value === "medium") return "severity-medium";
  if (value === "low") return "severity-low";

  return "severity-unknown";
}

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString();
}

export default function SignalMeshPage() {
  const [incidentData, setIncidentData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadIncidents = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getIncidents();
      setIncidentData(response?.results || response);
    } catch (err) {
      console.error("Could not load SignalMesh data:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to load incident data. Check that the ResolveIQ backend is running."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadIncidents();
  }, [loadIncidents]);

  // Read incident alerts from the backend response.
  const alerts = useMemo(() => {
    return incidentData?.incident_alerts || [];
  }, [incidentData]);

  // The backend stores complete incident reports here.
  const reports = useMemo(() => {
    return incidentData?.incident_intelligence_reports || [];
  }, [incidentData]);

  const totalTickets = formatValue(
    incidentData?.total_tickets_analyzed,
    0
  );

  // Each report stores customer counts inside incident_summary.
  const affectedCustomers = useMemo(() => {
    return reports.reduce((total, report) => {
      return (
        total +
        Number(
          report?.incident_summary?.affected_customers || 0
        )
      );
    }, 0);
  }, [reports]);

  // Count all tickets represented by the incident reports.
  const relatedTickets = useMemo(() => {
    return reports.reduce((total, report) => {
      return (
        total +
        Number(
          report?.incident_summary?.total_related_tickets || 0
        )
      );
    }, 0);
  }, [reports]);

  // Recommendations are stored directly on each incident report.
  const recommendations = useMemo(() => {
    const allRecommendations = reports.flatMap((report) =>
      Array.isArray(report?.recommended_actions)
        ? report.recommended_actions
        : []
    );

    return [
      ...new Set(
        allRecommendations
          .map((item) => {
            if (typeof item === "string") return item;

            return (
              item?.recommendation ||
              item?.action ||
              item?.description ||
              ""
            );
          })
          .filter(Boolean)
      ),
    ];
  }, [reports]);

  return (
    <main className="signalmesh-page">
      <div className="signalmesh-heading">
        <div>
          <div className="signalmesh-eyebrow">
            <Zap size={15} />
            YOUR SUPPORT COMMAND CENTER
          </div>

          <h1>
            SignalMesh<span>.</span>
          </h1>

          <p>
            Detect customer complaint patterns, investigate incidents,
            and identify emerging support issues.
          </p>
        </div>

        <button
          className="signalmesh-refresh"
          onClick={loadIncidents}
          disabled={loading}
        >
          <RefreshCw
            size={16}
            className={loading ? "spin" : ""}
          />
          {loading ? "Refreshing..." : "Refresh data"}
        </button>
      </div>

      {error && (
        <div className="signalmesh-error">
          <AlertTriangle size={18} />
          <span>{error}</span>
          <button onClick={loadIncidents}>Try again</button>
        </div>
      )}

      <section className="signalmesh-stats">
        <div className="signalmesh-stat-card">
          <div className="signalmesh-stat-top">
            <span>Total tickets analyzed</span>
            <span className="signalmesh-stat-icon purple">
              <Ticket size={19} />
            </span>
          </div>

          <strong>{loading ? "..." : totalTickets}</strong>
          <small>Tickets examined by SignalMesh</small>
        </div>

        <div className="signalmesh-stat-card">
          <div className="signalmesh-stat-top">
            <span>Active incident alerts</span>
            <span className="signalmesh-stat-icon orange">
              <ShieldAlert size={19} />
            </span>
          </div>

          <strong>{loading ? "..." : alerts.length}</strong>
          <small>Detected incident alerts</small>
        </div>

        <div className="signalmesh-stat-card">
          <div className="signalmesh-stat-top">
            <span>Semantic clusters</span>
            <span className="signalmesh-stat-icon blue">
              <Activity size={19} />
            </span>
          </div>

          <strong>{loading ? "..." : reports.length}</strong>
          <small>Related complaint groups</small>
        </div>

        <div className="signalmesh-stat-card">
          <div className="signalmesh-stat-top">
            <span>Affected customers</span>
            <span className="signalmesh-stat-icon green">
              <Users size={19} />
            </span>
          </div>

          <strong>{loading ? "..." : affectedCustomers}</strong>
          <small>Customers across incident reports</small>
        </div>
      </section>

      <section className="signalmesh-section">
        <div className="signalmesh-section-heading">
          <div>
            <h2>Incident alerts</h2>
            <p>
              Time-based patterns detected across incoming tickets.
            </p>
          </div>

          <span className="signalmesh-count">
            {alerts.length} alerts
          </span>
        </div>

        {loading ? (
          <div className="signalmesh-empty">
            Loading incident alerts...
          </div>
        ) : alerts.length === 0 ? (
          <div className="signalmesh-empty">
            <CheckCircle2 size={22} />
            <div>
              <strong>No active incident alerts</strong>
              <p>
                SignalMesh did not return any time-window alerts.
              </p>
            </div>
          </div>
        ) : (
          <div className="signalmesh-alert-list">
            {alerts.map((alert, index) => (
              <article
                className="signalmesh-alert-card"
                key={alert.alert_id || alert.incident_id || index}
              >
                <div className="signalmesh-alert-icon">
                  <AlertTriangle size={20} />
                </div>

                <div className="signalmesh-alert-content">
                  <div className="signalmesh-alert-title-row">
                    <h3>
                      {formatValue(
                        alert.incident_type ||
                          alert.domain ||
                          alert.alert_type,
                        "Detected customer incident"
                      )}
                    </h3>

                    <span
                      className={`signalmesh-severity ${getSeverityClass(
                        alert.severity
                      )}`}
                    >
                      {formatValue(alert.severity, "Unknown")} severity
                    </span>
                  </div>

                  <p>
                    {formatValue(
                      alert.alert ||
                        alert.message ||
                        alert.description ||
                        alert.recommendation,
                      "SignalMesh detected a ticket pattern that may require investigation."
                    )}
                  </p>

                  <div className="signalmesh-alert-meta">
                    <span>
                      <Ticket size={14} />
                      {formatValue(alert.ticket_count, 0)} tickets
                    </span>

                    <span>
                      <Users size={14} />
                      {formatValue(
                        alert.unique_customer_count,
                        0
                      )} customers
                    </span>

                    <span>
                      <Clock3 size={14} />
                      {formatValue(
                        alert.time_window_minutes,
                        "—"
                      )}
                      {alert.time_window_minutes
                        ? " min window"
                        : ""}
                    </span>
                  </div>

                  {Array.isArray(alert.ticket_ids) &&
                    alert.ticket_ids.length > 0 && (
                      <div className="signalmesh-ticket-tags">
                        {alert.ticket_ids.slice(0, 8).map((ticketId) => (
                          <span key={ticketId}>
                            {ticketId}
                          </span>
                        ))}

                        {alert.ticket_ids.length > 8 && (
                          <span>
                            +{alert.ticket_ids.length - 8} more
                          </span>
                        )}
                      </div>
                    )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="signalmesh-section">
        <div className="signalmesh-section-heading">
          <div>
            <h2>Semantic incident reports</h2>
            <p>
              Complaints grouped by meaning and related customer issues.
            </p>
          </div>

          <span className="signalmesh-count">
            {reports.length} clusters
          </span>
        </div>

        {loading ? (
          <div className="signalmesh-empty">
            Loading semantic reports...
          </div>
        ) : reports.length === 0 ? (
          <div className="signalmesh-empty">
            No semantic incident reports were returned.
          </div>
        ) : (
          <div className="signalmesh-report-grid">
            {reports.map((report, index) => {
              const summary = report?.incident_summary || {};
              const timeline = report?.timeline || {};

              const keywords = formatList(
                report?.common_keywords
              );

              const categories = formatList(
                report?.category_distribution
              );

              // Ticket IDs are included in the evidence objects.
              const ticketIds = formatList(
                report?.evidence
              );

              const severity = summary?.severity;

              return (
                <article
                  className="signalmesh-report-card"
                  key={report.report_id || index}
                >
                  <div className="signalmesh-report-top">
                    <span className="signalmesh-cluster-label">
                      CLUSTER {index + 1}
                    </span>

                    <span
                      className={`signalmesh-severity ${getSeverityClass(
                        severity
                      )}`}
                    >
                      {formatValue(severity, "Unrated")}
                    </span>
                  </div>

                  <h3>
                    {formatValue(
                      summary?.common_theme,
                      "Customer complaint cluster"
                    )}
                  </h3>

                  <p className="signalmesh-report-description">
                    {formatValue(
                      summary?.incident_status,
                      "Incident investigation pending"
                    )}
                    {" · "}
                    {formatValue(
                      summary?.severity,
                      "Unknown"
                    )}{" "}
                    severity
                  </p>

                  <div className="signalmesh-report-metrics">
                    <div>
                      <strong>
                        {formatValue(
                          summary?.total_related_tickets,
                          0
                        )}
                      </strong>
                      <small>Related tickets</small>
                    </div>

                    <div>
                      <strong>
                        {formatValue(
                          summary?.unique_complaint_count,
                          0
                        )}
                      </strong>
                      <small>Unique complaints</small>
                    </div>

                    <div>
                      <strong>
                        {formatValue(
                          summary?.duplicate_ticket_count,
                          0
                        )}
                      </strong>
                      <small>Duplicates</small>
                    </div>

                    <div>
                      <strong>
                        {formatValue(
                          summary?.affected_customers,
                          0
                        )}
                      </strong>
                      <small>Customers</small>
                    </div>
                  </div>

                  {(timeline.first_reported_at ||
                    timeline.latest_reported_at) && (
                    <div className="signalmesh-report-detail">
                      <span>Incident timeline</span>
                      <p>
                        First reported:{" "}
                        {formatDate(timeline.first_reported_at)}
                      </p>
                      <p>
                        Latest reported:{" "}
                        {formatDate(timeline.latest_reported_at)}
                      </p>
                    </div>
                  )}

                  {categories.length > 0 && (
                    <div className="signalmesh-report-detail">
                      <span>Categories</span>
                      <div className="signalmesh-tags">
                        {categories.map((category, categoryIndex) => (
                          <span key={`${category}-${categoryIndex}`}>
                            {category}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {keywords.length > 0 && (
                    <div className="signalmesh-report-detail">
                      <span>Common keywords</span>
                      <div className="signalmesh-tags">
                        {keywords.map((keyword, keywordIndex) => (
                          <span key={`${keyword}-${keywordIndex}`}>
                            {keyword}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {ticketIds.length > 0 && (
                    <div className="signalmesh-report-detail">
                      <span>Evidence ticket IDs</span>
                      <div className="signalmesh-ticket-tags">
                        {ticketIds.slice(0, 6).map((ticketId) => (
                          <span key={ticketId}>
                            {ticketId}
                          </span>
                        ))}

                        {ticketIds.length > 6 && (
                          <span>
                            +{ticketIds.length - 6} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {summary?.incident_status && (
                    <div className="signalmesh-report-detail">
                      <span>Investigation status</span>
                      <div className="signalmesh-tags">
                        <span>{summary.incident_status}</span>
                      </div>
                    </div>
                  )}

                  {report?.human_review_required && (
                    <div className="signalmesh-report-detail">
                      <span>
                        <AlertTriangle size={14} /> Human review required
                      </span>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </section>

      <section className="signalmesh-section">
        <div className="signalmesh-section-heading">
          <div>
            <h2>Recommended actions</h2>
            <p>
              Suggested next steps returned by the incident reports.
            </p>
          </div>

          <Zap size={19} />
        </div>

        {loading ? (
          <div className="signalmesh-empty">
            Loading recommended actions...
          </div>
        ) : recommendations.length === 0 ? (
          <div className="signalmesh-empty">
            No recommendations were returned in the current incident reports.
          </div>
        ) : (
          <div className="signalmesh-recommendations">
            {recommendations.map((recommendation, index) => (
              <div
                className="signalmesh-recommendation"
                key={`${index}-${recommendation}`}
              >
                <span>{index + 1}</span>
                <p>{recommendation}</p>
                <ArrowRight size={17} />
              </div>
            ))}
          </div>
        )}
      </section>

      <div className="signalmesh-footer-note">
        <Activity size={16} />
        <span>
          SignalMesh analyzed {formatValue(totalTickets, 0)} tickets
          and identified {relatedTickets} tickets across its incident
          reports. Refresh to run the incident analysis again.
        </span>
      </div>
    </main>
  );
}
