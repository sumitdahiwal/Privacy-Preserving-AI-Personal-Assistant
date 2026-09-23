import { useEffect, useState } from "react";
import {
  getMemories,
  createMemory,
  deleteMemory,
} from "../api/memory";

function Memories() {
  const [memories, setMemories] = useState([]);
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingMemories, setLoadingMemories] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadMemories = async () => {
    try {
      setLoadingMemories(true);
      setError("");

      const response = await getMemories();

      console.log("MEMORY RESPONSE:", response);

      // Handle:
      // { memories: [...] }
      //
      // OR:
      // [...]
      //
      // OR:
      // { data: [...] }

      let memoryList = [];

      if (Array.isArray(response)) {
        memoryList = response;
      } else if (Array.isArray(response?.memories)) {
        memoryList = response.memories;
      } else if (Array.isArray(response?.data)) {
        memoryList = response.data;
      }

      console.log("MEMORY LIST:", memoryList);

      setMemories(memoryList);
    } catch (err) {
      console.error("GET MEMORIES ERROR:", err);

      if (err.response?.status === 401) {
        setError("Authentication failed. Please login again.");
      } else {
        setError(
          err.response?.data?.detail ||
            "Could not load memories."
        );
      }
    } finally {
      setLoadingMemories(false);
    }
  };

  useEffect(() => {
    loadMemories();
  }, []);

  const handleCreateMemory = async (e) => {
    e.preventDefault();

    const text = content.trim();

    if (!text || loading) {
      return;
    }

    try {
      setLoading(true);
      setError("");
      setSuccess("");

      console.log("CREATING MEMORY:", text);

      const response = await createMemory(text);

      console.log("MEMORY CREATED:", response);

      setContent("");
      setSuccess("Memory saved successfully.");

      // Reload from backend
      await loadMemories();
    } catch (err) {
      console.error("CREATE MEMORY ERROR:", err);

      if (err.response?.status === 401) {
        setError("Authentication failed. Please login again.");
      } else {
        setError(
          err.response?.data?.detail ||
            "Could not save memory."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteMemory = async (memoryId) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this memory?"
    );

    if (!confirmed) {
      return;
    }

    try {
      setError("");
      setSuccess("");

      console.log("DELETING MEMORY:", memoryId);

      await deleteMemory(memoryId);

      setMemories((previousMemories) =>
        previousMemories.filter(
          (memory) => memory.id !== memoryId
        )
      );

      setSuccess("Memory deleted successfully.");
    } catch (err) {
      console.error("DELETE MEMORY ERROR:", err);

      if (err.response?.status === 401) {
        setError("Authentication failed. Please login again.");
      } else {
        setError(
          err.response?.data?.detail ||
            "Could not delete memory."
        );
      }
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f7f7f8",
        fontFamily: "Arial, sans-serif",
        padding: "30px",
        boxSizing: "border-box",
      }}
    >
      <div
        style={{
          maxWidth: "900px",
          margin: "0 auto",
        }}
      >
        {/* HEADER */}

        <div
          style={{
            background: "white",
            padding: "25px",
            borderRadius: "12px",
            border: "1px solid #ddd",
            marginBottom: "20px",
          }}
        >
          <h1
            style={{
              margin: "0 0 8px",
              fontSize: "28px",
            }}
          >
            🧠 Memories
          </h1>

          <p
            style={{
              margin: 0,
              color: "#666",
              lineHeight: "1.5",
            }}
          >
            Save information about yourself that your AI
            assistant should remember.
          </p>
        </div>

        {/* ERROR */}

        {error && (
          <div
            style={{
              background: "#fee2e2",
              color: "#b91c1c",
              padding: "12px 15px",
              borderRadius: "8px",
              marginBottom: "15px",
            }}
          >
            {error}
          </div>
        )}

        {/* SUCCESS */}

        {success && (
          <div
            style={{
              background: "#dcfce7",
              color: "#166534",
              padding: "12px 15px",
              borderRadius: "8px",
              marginBottom: "15px",
            }}
          >
            {success}
          </div>
        )}

        {/* ADD MEMORY */}

        <div
          style={{
            background: "white",
            padding: "25px",
            borderRadius: "12px",
            border: "1px solid #ddd",
            marginBottom: "25px",
          }}
        >
          <h2
            style={{
              marginTop: 0,
              marginBottom: "15px",
              fontSize: "20px",
            }}
          >
            Add a Memory
          </h2>

          <form onSubmit={handleCreateMemory}>
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Example: I am learning Python and FastAPI."
              rows={4}
              style={{
                width: "100%",
                boxSizing: "border-box",
                resize: "vertical",
                padding: "12px",
                border: "1px solid #ccc",
                borderRadius: "8px",
                fontSize: "15px",
                marginBottom: "12px",
              }}
            />

            <button
              type="submit"
              disabled={loading || !content.trim()}
              style={{
                padding: "11px 20px",
                border: "none",
                borderRadius: "8px",
                background:
                  loading || !content.trim()
                    ? "#aaa"
                    : "#2563eb",
                color: "white",
                cursor:
                  loading || !content.trim()
                    ? "not-allowed"
                    : "pointer",
                fontSize: "15px",
              }}
            >
              {loading ? "Saving..." : "Save Memory"}
            </button>
          </form>
        </div>

        {/* SAVED MEMORIES */}

        <div
          style={{
            background: "white",
            padding: "25px",
            borderRadius: "12px",
            border: "1px solid #ddd",
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: "20px",
            }}
          >
            <h2
              style={{
                margin: 0,
                fontSize: "20px",
              }}
            >
              Saved Memories
            </h2>

            <span
              style={{
                color: "#666",
                fontSize: "14px",
              }}
            >
              {memories.length}{" "}
              {memories.length === 1
                ? "memory"
                : "memories"}
            </span>
          </div>

          {loadingMemories ? (
            <p
              style={{
                textAlign: "center",
                color: "#666",
                padding: "30px",
              }}
            >
              Loading memories...
            </p>
          ) : memories.length === 0 ? (
            <div
              style={{
                textAlign: "center",
                padding: "40px 20px",
                color: "#666",
              }}
            >
              <div
                style={{
                  fontSize: "40px",
                  marginBottom: "10px",
                }}
              >
                🧠
              </div>

              <h3
                style={{
                  margin: "0 0 8px",
                  color: "#333",
                }}
              >
                No memories yet
              </h3>

              <p style={{ margin: 0 }}>
                Add something you want your AI assistant
                to remember.
              </p>
            </div>
          ) : (
            memories.map((memory) => (
              <div
                key={memory.id}
                style={{
                  border: "1px solid #e5e7eb",
                  borderRadius: "10px",
                  padding: "15px",
                  marginBottom: "12px",
                  background: "#fafafa",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    gap: "15px",
                  }}
                >
                  <div
                    style={{
                      flex: 1,
                    }}
                  >
                    <p
                      style={{
                        margin: 0,
                        color: "#222",
                        lineHeight: "1.5",
                        whiteSpace: "pre-wrap",
                        wordBreak: "break-word",
                      }}
                    >
                      {memory.content}
                    </p>

                    {memory.created_at && (
                      <small
                        style={{
                          display: "block",
                          color: "#888",
                          marginTop: "8px",
                        }}
                      >
                        Saved{" "}
                        {new Date(
                          memory.created_at
                        ).toLocaleString()}
                      </small>
                    )}
                  </div>

                  <button
                    onClick={() =>
                      handleDeleteMemory(memory.id)
                    }
                    style={{
                      alignSelf: "flex-start",
                      border: "none",
                      background: "transparent",
                      color: "#dc2626",
                      cursor: "pointer",
                      fontSize: "14px",
                    }}
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default Memories;