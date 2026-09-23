import { useState } from "react";

function Privacy() {
  const [federatedLearning, setFederatedLearning] = useState(true);
  const [dataSharing, setDataSharing] = useState(false);
  const [localStorage, setLocalStorage] = useState(true);

  return (
    <div className="privacy-page">
      <h1>Privacy Center</h1>

      <p>
        Control how your data is handled by the Privacy-Preserving AI
        Assistant.
      </p>

      <div className="privacy-card">
        <h2>Federated Learning</h2>

        <label>
          <input
            type="checkbox"
            checked={federatedLearning}
            onChange={(event) =>
              setFederatedLearning(event.target.checked)
            }
          />
          Enable Federated Learning
        </label>

        <p>
          {federatedLearning
            ? "Federated learning is enabled. Your data can remain on your device while model improvements are shared securely."
            : "Federated learning is disabled."}
        </p>
      </div>

      <div className="privacy-card">
        <h2>Data Sharing</h2>

        <label>
          <input
            type="checkbox"
            checked={dataSharing}
            onChange={(event) =>
              setDataSharing(event.target.checked)
            }
          />
          Allow Anonymous Data Sharing
        </label>

        <p>
          {dataSharing
            ? "Anonymous data sharing is enabled."
            : "Your data will not be shared for analytics."}
        </p>
      </div>

      <div className="privacy-card">
        <h2>Local Data Storage</h2>

        <label>
          <input
            type="checkbox"
            checked={localStorage}
            onChange={(event) =>
              setLocalStorage(event.target.checked)
            }
          />
          Store Data Locally
        </label>

        <p>
          {localStorage
            ? "Local storage is enabled."
            : "Local storage is disabled."}
        </p>
      </div>

      <div className="privacy-status">
        <h2>Privacy Status</h2>

        <p>✓ Encryption: Enabled</p>
        <p>✓ Privacy Mode: Enabled</p>
        <p>✓ Federated Learning: {federatedLearning ? "Enabled" : "Disabled"}</p>
        <p>✓ Anonymous Data Sharing: {dataSharing ? "Enabled" : "Disabled"}</p>
      </div>
    </div>
  );
}

export default Privacy;