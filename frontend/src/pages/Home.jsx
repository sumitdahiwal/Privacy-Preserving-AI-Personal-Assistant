import { Link } from "react-router-dom";

function Home() {
  return (
    <div className="home-page">
      <h1>Privacy-Preserving AI Personal Assistant</h1>

      <p>
        A secure AI assistant designed to protect your personal data.
      </p>

      <div className="home-actions">
        <Link to="/assistant">
          Open AI Assistant
        </Link>

        <Link to="/privacy">
          Privacy Center
        </Link>

        <Link to="/memory">
          Manage Memory
        </Link>

        <Link to="/profile">
          My Profile
        </Link>
      </div>
    </div>
  );
}

export default Home;