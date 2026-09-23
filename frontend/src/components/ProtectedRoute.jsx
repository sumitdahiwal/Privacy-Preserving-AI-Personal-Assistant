import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  /*
   * Wait until AuthContext finishes checking
   * whether the user is logged in.
   */
  if (loading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "#f4f7fb",
          fontFamily: "Arial, sans-serif",
        }}
      >
        <div
          style={{
            background: "white",
            padding: "30px 40px",
            borderRadius: "12px",
            boxShadow: "0 8px 25px rgba(0,0,0,0.08)",
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontSize: "30px",
              marginBottom: "10px",
            }}
          >
            🔐
          </div>

          <h3
            style={{
              margin: 0,
              color: "#111827",
            }}
          >
            Checking authentication...
          </h3>

          <p
            style={{
              color: "#64748b",
              marginBottom: 0,
            }}
          >
            Please wait.
          </p>
        </div>
      </div>
    );
  }

  /*
   * Only redirect AFTER authentication
   * has finished loading.
   */
  if (!user) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location }}
      />
    );
  }

  return children;
}

export default ProtectedRoute;