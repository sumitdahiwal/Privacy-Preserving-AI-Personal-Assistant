import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../api/api";

function Assistant() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!user) {
      navigate("/");
    }
  }, [user, navigate]);

  const sendMessage = async () => {
    if (!message.trim()) return;

    const userMessage = message;
    setMessage("");
    setMessages([
      ...messages,
      {
        role: "user",
        text: userMessage,
      },
    ]);

    setLoading(true);

    try {
      const response = await api.post("/chat/", {
        question: userMessage,
        answer: "Response from AI Assistant",
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: response.data.answer || "I received your message. Backend integration in progress.",
        },
      ]);
    } catch (err) {
      console.error("Error sending message:", err);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Sorry, I encountered an error. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f4f7fb",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <header
        style={{
          background: "#111827",
          color: "white",
          padding: "18px 6%",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <h2 style={{ margin: 0 }}>🤖 Privacy AI</h2>

        <button
          onClick={() => navigate("/dashboard")}
          style={{
            background: "#374151",
            color: "white",
            border: "none",
            padding: "10px 18px",
            borderRadius: "8px",
          }}
        >
          Dashboard
        </button>
      </header>

      <main
        style={{
          flex: 1,
          width: "100%",
          maxWidth: "900px",
          margin: "0 auto",
          padding: "35px 20px",
          display: "flex",
          flexDirection: "column",
        }}
      >
        <div style={{ textAlign: "center", marginBottom: "25px" }}>
          <div style={{ fontSize: "45px" }}>🧠</div>

          <h1 style={{ margin: "10px 0 5px" }}>
            Privacy AI Assistant
          </h1>

          <p style={{ color: "#64748b" }}>
            Your intelligent assistant with privacy at its core.
          </p>
        </div>

        <div
          style={{
            flex: 1,
            minHeight: "400px",
            background: "white",
            borderRadius: "16px",
            padding: "25px",
            boxShadow: "0 8px 25px rgba(0,0,0,0.06)",
            overflowY: "auto",
          }}
        >
          {messages.length === 0 ? (
            <div
              style={{
                height: "350px",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                textAlign: "center",
                color: "#64748b",
              }}
            >
              <div>
                <div style={{ fontSize: "45px" }}>💬</div>

                <h3 style={{ color: "#172033" }}>
                  Start a conversation
                </h3>

                <p>
                  Ask your private AI assistant anything.
                </p>
              </div>
            </div>
          ) : (
            messages.map((msg, index) => (
              <div
                key={index}
                style={{
                  display: "flex",
                  justifyContent:
                    msg.role === "user"
                      ? "flex-end"
                      : "flex-start",
                  marginBottom: "15px",
                }}
              >
                <div
                  style={{
                    maxWidth: "70%",
                    padding: "12px 16px",
                    borderRadius: "12px",
                    background:
                      msg.role === "user"
                        ? "#2563eb"
                        : "#e5e7eb",
                    color:
                      msg.role === "user"
                        ? "white"
                        : "#172033",
                  }}
                >
                  {msg.text}
                </div>
              </div>
            ))
          )}
        </div>

        <div
          style={{
            display: "flex",
            gap: "10px",
            marginTop: "20px",
          }}
        >
          <input
            type="text"
            placeholder="Ask your AI assistant..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                sendMessage();
              }
            }}
            style={{
              flex: 1,
              padding: "15px",
              border: "1px solid #cbd5e1",
              borderRadius: "10px",
              fontSize: "15px",
              outline: "none",
            }}
          />

          <button
            onClick={sendMessage}
            disabled={loading}
            style={{
              background: loading ? "#9ca3af" : "#2563eb",
              color: "white",
              border: "none",
              padding: "0 25px",
              borderRadius: "10px",
              fontWeight: "600",
              cursor: loading ? "not-allowed" : "pointer",
            }}
          >
            {loading ? "Sending..." : "Send"}
          </button>
        </div>
      </main>

      <footer
        style={{
          background: "#111827",
          color: "#cbd5e1",
          textAlign: "center",
          padding: "20px",
          fontSize: "14px",
        }}
      >
        Privacy AI • Your privacy. Your data. Your control.
      </footer>
    </div>
  );
}

export default Assistant;