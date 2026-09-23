import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <nav className="navbar">
      <div className="navbar-logo">
        <Link to="/dashboard">
          Privacy AI
        </Link>
      </div>

      {isAuthenticated && (
        <div className="navbar-links">
          <Link to="/dashboard">Dashboard</Link>
          <Link to="/assistant">Assistant</Link>
          <Link to="/memory">Memory</Link>
          <Link to="/privacy">Privacy</Link>
          <Link to="/profile">Profile</Link>
          <Link to="/settings">Settings</Link>

          <span className="navbar-user">
            {user?.name || user?.username || "User"}
          </span>

          <button onClick={handleLogout}>
            Logout
          </button>
        </div>
      )}
    </nav>
  );
}

export default Navbar;