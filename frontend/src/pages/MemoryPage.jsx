import { useEffect, useState } from "react";
import {
  getMemories,
  createMemory,
  deleteMemory,
} from "../api/memory";

function MemoryPage() {
  const [memories, setMemories] = useState([]);
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // -----------------------------------------
  // Load memories
  // -----------------------------------------

  const loadMemories = async () => {
    try {
      setError("");

      const response = await getMemories();

      console.log("MEMORIES:", response);

      setMemories(response.memories || []);
    } catch (err) {
      console.error("MEMORY LOAD ERROR:", err);

      if (err.response?.status === 401) {
        setError("Authentication failed. Please login again.");
      } else {
        setError("Could not load memories.");
      }
    }
  };

  // -----------------------------------------
  // Load memories when page opens
  // -----------------------------------------

  useEffect(() => {
    loadMemories();
  }, []);

  // -----------------------------------------
  // Add memory
  // -----------------------------------------

  const handleAddMemory = async () => {
    const text = content.trim();

    if (!text || loading) {
      return;
    }

    try {
      setLoading(true);
      setError("");
      setSuccess("");

      console.log("ADDING MEMORY:", text);

      await createMemory(text);

      setContent("");

      setSuccess("Memory saved successfully.");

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

  // -----------------------------------------
  // Delete memory
  // -----------------------------------------

  const handleDeleteMemory = async (memoryId) => {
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

  // -----------------------------------------
  // UI
  // -----------------------------------------

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f7f7f8",
        fontFamily: "Arial, sans-serif",
      }}
    >
      {/* HEADER */}

      <header
        style={{
          background: "white",
          borderBottom: "1px solid #ddd",
          padding: "20px 30px",
        }}
      >
        <h2 style={{ margin: 0 }}>
          My Memories
        </h2>

        <p
          style={{
            marginTop: "8px",
            color: "#666",
          }}
        >
          These memories help your AI assistant
          personalize conversations.
        </p>
      </header>

      {/* MAIN */}

      <main
        style={{
          maxWidth: "900px",
          margin: "0 auto",
          padding: "30px",
        }}
      >
        {/* ERROR */}

        {error && (
          <div
            style={{
              background: "#fee2e2",
              color: "#b91c1c",
              padding: "12px",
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
              padding: "12px",
              borderRadius: "8px",
              marginBottom: "15px",
            }}
          >
            {success}
          </div>
        )}

        {/* ADD MEMORY */}

        <section
          style={{
            background: "white",
            padding: "20px",
            borderRadius: "10px",
            border: "1px solid #ddd",
            marginBottom: "25px",
          }}
        >
          <h3 style={{ marginTop: 0 }}>
            Add a Memory
          </h3>

          <textarea
            rows={4}
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Example: I am learning React and FastAPI."
            style={{
              width: "100%",
              boxSizing: "border-box",
              resize: "vertical",
              padding: "12px",
              border: "1px solid #ccc",
              borderRadius: "8px",
              fontSize: "15px",
            }}
          />

          <button
            onClick={handleAddMemory}
            disabled={loading || !content.trim()}
            style={{
              marginTop: "12px",
              padding: "10px 20px",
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
            }}
          >
            {loading ? "Saving..." : "Save Memory"}
          </button>
        </section>

        {/* MEMORY LIST */}

        <section>
          <h3>
            Saved Memories ({memories.length})
          </h3>

          {memories.length === 0 ? (
            <div
              style={{
                background: "white",
                padding: "30px",
                borderRadius: "10px",
                border: "1px solid #ddd",
                textAlign: "center",
                color: "#666",
              }}
            >
              No memories saved yet.
            </div>
          ) : (
            memories.map((memory) => (
              <div
                key={memory.id}
                style={{
                  background: "white",
                  padding: "18px",
                  borderRadius: "10px",
                  border: "1px solid #ddd",
                  marginBottom: "12px",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: "20px",
                }}
              >
                <div style={{ flex: 1 }}>
                  <p
                    style={{
                      margin: 0,
                      whiteSpace: "pre-wrap",
                    }}
                  >
                    {memory.content}
                  </p>

                  <small
                    style={{
                      display: "block",
                      marginTop: "8px",
                      color: "#888",
                    }}
                  >
                    {memory.created_at
                      ? new Date(
                          memory.created_at
                        ).toLocaleString()
                      : ""}
                  </small>
                </div>

                <button
                  onClick={() =>
                    handleDeleteMemory(memory.id)
                  }
                  style={{
                    border: "none",
                    background: "#fee2e2",
                    color: "#b91c1c",
                    padding: "8px 12px",
                    borderRadius: "6px",
                    cursor: "pointer",
                  }}
                >
                  Delete
                </button>
              </div>
            ))
          )}
        </section>
      </main>
    </div>
  );
}

export default MemoryPage;