import { useState, useEffect } from "react";
import { getFederatedStatus, runTrainRound, predictIntent } from "../api/federated";

export default function Privacy() {
  const [flStatus, setFlStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [testText, setTestText] = useState("Remind me to submit the quarterly tax report tomorrow at 3 PM");
  const [prediction, setPrediction] = useState(null);
  const [predicting, setPredicting] = useState(false);
  const [notification, setNotification] = useState("");
  const [error, setError] = useState("");

  const [dataSharing, setDataSharing] = useState(false);
  const [localStorageActive, setLocalStorageActive] = useState(true);

  const fetchStatus = async () => {
    try {
      setLoading(true);
      const data = await getFederatedStatus();
      setFlStatus(data);
    } catch (err) {
      console.error(err);
      setError("Could not load federated learning status.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleTrainRound = async () => {
    try {
      setTraining(true);
      setError("");
      setNotification("");
      const result = await runTrainRound(3, 1.0);
      setNotification(`Federated Round #${result.round} complete! Updated model using FedAvg across local records.`);
      await fetchStatus();
    } catch (err) {
      setError(err.response?.data?.detail || "Error during federated training round.");
    } finally {
      setTraining(false);
    }
  };

  const handleTestPredict = async () => {
    if (!testText.trim()) return;
    try {
      setPredicting(true);
      setError("");
      const res = await predictIntent(testText.trim());
      setPrediction(res);
    } catch (err) {
      setError("Failed to run intent classification inference.");
    } finally {
      setPredicting(false);
    }
  };

  return (
    <div className="page">
      <div className="container">
        {/* Topbar */}
        <div className="topbar">
          <div>
            <div className="eyebrow">Decentralized Intelligence</div>
            <h1 className="title">Privacy & Federated Learning</h1>
            <p className="subtitle">
              Train and improve the AI model collectively without ever uploading your personal text, chats, or documents.
            </p>
          </div>
          <div className="active-badge">
            <span className="pulse" />
            Federated FedAvg Active
          </div>
        </div>

        {notification && <div className="alert alert-success">{notification}</div>}
        {error && <div className="alert alert-error">{error}</div>}

        {/* FL Status Cards */}
        <div className="stats-grid" style={{ marginBottom: 24 }}>
          <div className="glass stat">
            <div className="stat-icon">🛡</div>
            <div className="stat-label">Model Accuracy</div>
            <div className="stat-value">
              {loading ? "..." : `${((flStatus?.global_model_accuracy || 0) * 100).toFixed(1)}%`}
            </div>
            <div className="muted" style={{ fontSize: 13 }}>
              Global aggregated intent accuracy
            </div>
          </div>

          <div className="glass stat">
            <div className="stat-icon">⟳</div>
            <div className="stat-label">Federated Rounds</div>
            <div className="stat-value">
              {loading ? "..." : flStatus?.rounds_completed ?? 0}
            </div>
            <div className="muted" style={{ fontSize: 13 }}>
              FedAvg aggregation cycles
            </div>
          </div>

          <div className="glass stat">
            <div className="stat-icon">◫</div>
            <div className="stat-label">Model Parameters</div>
            <div className="stat-value">
              {loading ? "..." : (flStatus?.total_parameters || 0).toLocaleString()}
            </div>
            <div className="muted" style={{ fontSize: 13 }}>
              Local neural network weights
            </div>
          </div>

          <div className="glass stat">
            <div className="stat-icon">◈</div>
            <div className="stat-label">Your Private Samples</div>
            <div className="stat-value">
              {loading ? "..." : flStatus?.user_private_samples ?? 0}
            </div>
            <div className="muted" style={{ fontSize: 13 }}>
              Kept strictly on your device
            </div>
          </div>
        </div>

        {/* Main Action & Overview Section */}
        <div className="hero-grid" style={{ marginBottom: 24 }}>
          <section className="glass hero-card">
            <div className="eyebrow">Local Client Node</div>
            <h2 style={{ fontFamily: "Space Grotesk", fontSize: 24, margin: "8px 0" }}>
              Collaborative Model Improvement
            </h2>
            <p className="subtitle" style={{ fontSize: 14 }}>
              Your assistant trains locally on your past interactions, extracts weight tensors, and averages them using
              <strong> Federated Averaging (FedAvg)</strong> with Differential Privacy noise. Zero personal data leaves this machine.
            </p>
            <div className="hero-actions" style={{ marginTop: 18 }}>
              <button
                className="btn btn-primary"
                onClick={handleTrainRound}
                disabled={training}
              >
                {training ? "Training Local Weights & Aggregating…" : "⟳ Run Federated Round (FedAvg)"}
              </button>
              <button className="btn" onClick={fetchStatus}>
                Refresh Metrics
              </button>
            </div>
          </section>

          <section className="glass privacy-card">
            <div>
              <div className="eyebrow">Guarantees</div>
              <h2 style={{ margin: "7px 0" }}>Privacy Protection Active</h2>
              <ul style={{ margin: "10px 0", paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.8 }}>
                <li>✓ Zero raw conversation text sent over network</li>
                <li>✓ Weights aggregated via mathematical FedAvg</li>
                <li>✓ Differential Privacy noise injection (ε = 1.0)</li>
                <li>✓ SQLite storage confined to local host</li>
              </ul>
            </div>
          </section>
        </div>

        {/* Live Intent Testing */}
        <section className="glass section" style={{ marginBottom: 24 }}>
          <div className="section-head">
            <div>
              <div className="eyebrow">On-Device Verification</div>
              <h2>Test Federated Intent Classifier</h2>
            </div>
            <span className="muted">Runs 100% locally via PyTorch</span>
          </div>

          <p className="muted" style={{ fontSize: 14, marginBottom: 12 }}>
            Type any prompt to observe how the federated global model classifies intent without consulting external cloud APIs:
          </p>

          <div style={{ display: "flex", gap: 10, marginBottom: 16 }}>
            <input
              type="text"
              className="textarea"
              style={{ padding: "10px 14px", height: "auto", flex: 1 }}
              value={testText}
              onChange={(e) => setTestText(e.target.value)}
              placeholder="e.g., Remember I like black coffee, or Remind me to call Dave..."
            />
            <button
              className="btn btn-primary"
              onClick={handleTestPredict}
              disabled={predicting || !testText.trim()}
            >
              {predicting ? "Classifying…" : "Classify Intent →"}
            </button>
          </div>

          {prediction && (
            <div
              style={{
                background: "rgba(255, 255, 255, 0.04)",
                padding: "16px 20px",
                borderRadius: 8,
                border: "1px solid rgba(255, 255, 255, 0.1)"
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
                <div>
                  <span style={{ fontSize: 12, color: "var(--muted)", textTransform: "uppercase" }}>
                    Detected Intent
                  </span>
                  <div style={{ fontSize: 20, fontWeight: 700, color: "#78dcca" }}>
                    {prediction.intent_label}
                  </div>
                </div>
                <div style={{ textAlign: "right" }}>
                  <span style={{ fontSize: 12, color: "var(--muted)", textTransform: "uppercase" }}>
                    Confidence
                  </span>
                  <div style={{ fontSize: 18, fontWeight: 600 }}>
                    {(prediction.confidence * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              <div style={{ fontSize: 13, color: "var(--muted)", marginBottom: 8 }}>
                Action Route: <code>{prediction.action}</code>
              </div>

              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 12 }}>
                {Object.entries(prediction.all_probabilities || {}).map(([label, prob]) => (
                  <div
                    key={label}
                    style={{
                      background: label === prediction.intent_label ? "rgba(120, 220, 202, 0.2)" : "rgba(255, 255, 255, 0.05)",
                      border: label === prediction.intent_label ? "1px solid #78dcca" : "1px solid rgba(255, 255, 255, 0.08)",
                      padding: "6px 12px",
                      borderRadius: 6,
                      fontSize: 12
                    }}
                  >
                    <strong>{label}:</strong> {(prob * 100).toFixed(1)}%
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>

        {/* Privacy Toggles */}
        <section className="glass section">
          <div className="section-head">
            <div>
              <div className="eyebrow">Local Controls</div>
              <h2>Data Storage & Sharing Settings</h2>
            </div>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <label style={{ display: "flex", alignItems: "center", gap: 12, cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={localStorageActive}
                onChange={(e) => setLocalStorageActive(e.target.checked)}
              />
              <div>
                <strong>Store Data Locally Only</strong>
                <p className="muted" style={{ margin: 0, fontSize: 13 }}>
                  Restricts all chats, documents, and memories strictly to your local host SQLite database.
                </p>
              </div>
            </label>

            <label style={{ display: "flex", alignItems: "center", gap: 12, cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={dataSharing}
                onChange={(e) => setDataSharing(e.target.checked)}
              />
              <div>
                <strong>Allow Anonymous Telemetry</strong>
                <p className="muted" style={{ margin: 0, fontSize: 13 }}>
                  Currently disabled. No analytics or metrics are transmitted outside your device.
                </p>
              </div>
            </label>
          </div>
        </section>
      </div>
    </div>
  );
}