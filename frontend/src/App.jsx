
import { useCallback, useEffect, useState } from "react";
import "./App.css";

const API_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function fetchJson(endpoint) {
  const response = await fetch(`${API_URL}${endpoint}`);

  if (!response.ok) {
    throw new Error(`Request failed: ${endpoint}`);
  }

  return response.json();
}

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking");

  const [conversations, setConversations] = useState([]);
  const [conversationLoading, setConversationLoading] = useState(true);

  const [alerts, setAlerts] = useState([]);
  const [alertsLoading, setAlertsLoading] = useState(true);

  const [invariantSummary, setInvariantSummary] = useState(null);
  const [invariantLoading, setInvariantLoading] = useState(true);

  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState(null);

  const loadDashboard = useCallback(async () => {
    setRefreshing(true);
    setBackendStatus("Checking");

    setConversationLoading(true);
    setAlertsLoading(true);
    setInvariantLoading(true);

    const results = await Promise.allSettled([
      fetchJson("/health"),
      fetchJson("/conversations"),
      fetchJson("/safety/dashboard-alerts"),
      fetchJson("/safety/dashboard-invariants"),
    ]);

    const [healthResult, conversationResult, alertResult, invariantResult] =
      results;

    if (healthResult.status === "fulfilled") {
      setBackendStatus(
        healthResult.value.status === "healthy"
          ? "Connected"
          : "Unavailable"
      );
    } else {
      console.error("Backend health check error:", healthResult.reason);
      setBackendStatus("Unavailable");
    }

    if (conversationResult.status === "fulfilled") {
      setConversations(
        conversationResult.value.conversations ?? []
      );
    } else {
      console.error(
        "Conversation loading error:",
        conversationResult.reason
      );
    }

    if (alertResult.status === "fulfilled") {
      setAlerts(alertResult.value.alerts ?? []);
    } else {
      console.error("Safety alert loading error:", alertResult.reason);
    }

    if (invariantResult.status === "fulfilled") {
      setInvariantSummary(invariantResult.value);
    } else {
      console.error(
        "Invariant summary loading error:",
        invariantResult.reason
      );
    }

    setConversationLoading(false);
    setAlertsLoading(false);
    setInvariantLoading(false);
    setLastUpdated(new Date());
    setRefreshing(false);
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const totalViolations =
    invariantSummary?.total_violations ?? 0;

  const totalVerifications =
    invariantSummary?.total_verifications ?? 0;

  const totalChecks =
    invariantSummary?.total_checks ?? 0;

  const totalBlocked =
    invariantSummary?.total_blocked ?? 0;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">V</div>
          <div>
            <h2>VoiceGuard</h2>
            <span>AI SAFETY PLATFORM</span>
          </div>
        </div>

        <nav className="navigation">
          <p className="nav-heading">MONITORING</p>

          <button className="nav-item active">
            <span>▦</span> Overview
          </button>

          <button className="nav-item">
            <span>◉</span> Conversations
          </button>

          <button className="nav-item">
            <span>⚠</span> Safety Alerts
          </button>

          <p className="nav-heading">SECURITY</p>

          <button className="nav-item">
            <span>✓</span> Invariant Checks
          </button>

          <button className="nav-item">
            <span>▤</span> Audit History
          </button>
        </nav>

        <div className="sidebar-footer">
          <div
            className={`status-dot ${
              backendStatus === "Connected" ? "" : "offline"
            }`}
          />
          Backend connection
          <span className="status-label">{backendStatus}</span>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">SAFETY OPERATIONS</p>
            <h1>Dashboard Overview</h1>
          </div>

          <div className="topbar-right">
            <span className="environment">DEVELOPMENT</span>

            <button
              className="refresh-button"
              onClick={loadDashboard}
              disabled={refreshing}
            >
              {refreshing ? "Refreshing..." : "↻ Refresh"}
            </button>

            <div className="avatar">VG</div>
          </div>
        </header>

        <section className="welcome-section">
          <div>
            <h2>Welcome to VoiceGuard</h2>
            <p>
              Monitor AI conversations, detect risks, and verify safety
              invariants in one place.
            </p>
            {lastUpdated && (
              <p className="last-updated">
                Last updated: {lastUpdated.toLocaleTimeString()}
              </p>
            )}
          </div>

          <div className="live-indicator">
            <span className="status-dot" />
            System monitoring
          </div>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <p>Total Conversations</p>
            <h2>{conversationLoading ? "..." : conversations.length}</h2>
            <span className="stat-note">
              {conversationLoading
                ? "Loading conversations..."
                : "Conversations loaded"}
            </span>
          </div>

          <div className="stat-card">
            <p>Safety Alerts</p>
            <h2>{alertsLoading ? "..." : alerts.length}</h2>
            <span className="stat-note">
              {alertsLoading
                ? "Scanning messages..."
                : "Flagged messages"}
            </span>
          </div>

          <div className="stat-card">
            <p>Invariant Violations</p>
            <h2>{invariantLoading ? "..." : totalViolations}</h2>
            <span className="stat-note">
              {invariantLoading
                ? "Loading audit history..."
                : "Failed invariant entries"}
            </span>
          </div>

          <div className="stat-card">
            <p>Verification Status</p>
            <h2
              className={
                backendStatus === "Connected" ? "healthy-text" : ""
              }
            >
              {backendStatus === "Connected"
                ? "Ready"
                : backendStatus}
            </h2>
            <span className="stat-note">
              Backend health check
            </span>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel">
            <div className="panel-header">
              <div>
                <h3>Recent Conversations</h3>
                <p>Latest monitored AI interactions</p>
              </div>

              <span className="panel-tag">SNAPSHOT</span>
            </div>

            {conversationLoading ? (
              <div className="empty-state">
                <h4>Loading conversations...</h4>
              </div>
            ) : conversations.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">◉</div>
                <h4>No conversations yet</h4>
                <p>
                  Conversations will appear here when they are sent
                  to the VoiceGuard backend.
                </p>
              </div>
            ) : (
              <div className="conversation-list">
                {conversations.map((conversation) => (
                  <div
                    className="conversation-item"
                    key={conversation.call_id}
                  >
                    <div>
                      <strong>{conversation.call_id}</strong>
                      <p>{conversation.message_count} messages</p>
                    </div>

                    <span className="conversation-date">
                      {conversation.created_at
                        ? new Date(
                            conversation.created_at
                          ).toLocaleString()
                        : ""}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="panel">
            <div className="panel-header">
              <div>
                <h3>Safety Overview</h3>
                <p>Current verification summary</p>
              </div>
            </div>

            <div className="safety-row">
              <span className="safety-indicator safe" />
              <div>
                <strong>Policy Detection</strong>
                <p>
                  {alertsLoading
                    ? "Analyzing messages..."
                    : `${alerts.length} flagged messages`}
                </p>
              </div>
              <span className="safety-status">
                {alertsLoading ? "LOADING" : "READY"}
              </span>
            </div>

            <div className="safety-row">
              <span className="safety-indicator safe" />
              <div>
                <strong>Invariant Verification</strong>
                <p>
                  {invariantLoading
                    ? "Loading verification history..."
                    : `${totalChecks} checks recorded`}
                </p>
              </div>
              <span className="safety-status">
                {invariantLoading ? "LOADING" : "READY"}
              </span>
            </div>

            <div className="safety-row">
              <span className="safety-indicator pending" />
              <div>
                <strong>Audit Logging</strong>
                <p>
                  {invariantLoading
                    ? "Loading audit history..."
                    : `${totalVerifications} verification events`}
                </p>
              </div>
              <span className="safety-status pending-text">
                {invariantLoading ? "LOADING" : "ACTIVE"}
              </span>
            </div>
          </div>
        </section>

        <section className="panel audit-summary">
          <div className="panel-header">
            <div>
              <h3>Invariant Audit Summary</h3>
              <p>Historical verification results from the audit log</p>
            </div>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <p>Total Checks</p>
              <h2>{invariantLoading ? "..." : totalChecks}</h2>
            </div>

            <div className="stat-card">
              <p>Blocked Events</p>
              <h2>{invariantLoading ? "..." : totalBlocked}</h2>
            </div>

            <div className="stat-card">
              <p>Failed Invariants</p>
              <h2>{invariantLoading ? "..." : totalViolations}</h2>
            </div>
          </div>

          {!invariantLoading &&
            invariantSummary?.violation_counts &&
            Object.keys(invariantSummary.violation_counts).length > 0 && (
              <div className="conversation-list">
                {Object.entries(
                  invariantSummary.violation_counts
                ).map(([invariant, count]) => (
                  <div
                    className="conversation-item"
                    key={invariant}
                  >
                    <strong>{invariant}</strong>
                    <span>{count} failures</span>
                  </div>
                ))}
              </div>
            )}
        </section>

        <footer className="footer">
          VoiceGuard AI <span>•</span> Safety through verification
        </footer>
      </main>
    </div>
  );
}

export default App;
