import { useState } from "react";
import { useAuth } from "../context/AuthContext";

function Settings() {
  const { user, logout } = useAuth();

  const [privacyMode, setPrivacyMode] = useState(true);
  const [localProcessing, setLocalProcessing] = useState(true);

  return (
    <div className="settings-page">
      <h1>Settings</h1>

      <p>Manage your Privacy AI Assistant settings.</p>

      <div className="settings-card">
        <h2>Account</h2>

        <p>
          <strong>Name:</strong>{" "}
          {user?.name || user?.username || "User"}
        </p>

        <p>
          <strong>Email:</strong> {user?.email || "Not available"}
        </p>
      </div>

      <div className="settings-card">
        <h2>Privacy Settings</h2>

        <label>
          <input
            type="checkbox"
            checked={privacyMode}
            onChange={(event) => setPrivacyMode(event.target.checked)}
          />
          Privacy Mode
        </label>

        <p>
          {privacyMode
            ? "Privacy protection is enabled."
            : "Privacy protection is disabled."}
        </p>
      </div>

      <div className="settings-card">
        <h2>AI Processing</h2>

        <label>
          <input
            type="checkbox"
            checked={localProcessing}
            onChange={(event) =>
              setLocalProcessing(event.target.checked)
            }
          />
          Prefer Local Processing
        </label>

        <p>
          {localProcessing
            ? "The assistant will prefer privacy-preserving local processing."
            : "The assistant may use other processing methods."}
        </p>
      </div>

      <div className="settings-card">
        <h2>Account Actions</h2>

        <button onClick={logout}>Logout</button>
      </div>
    </div>
  );
}

export default Settings;