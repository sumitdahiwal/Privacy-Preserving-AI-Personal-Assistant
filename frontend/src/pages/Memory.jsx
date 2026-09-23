import { useState } from "react";

function Memory() {
  const [memories, setMemories] = useState([
    {
      id: 1,
      text: "Privacy mode is enabled.",
    },
  ]);

  const [newMemory, setNewMemory] = useState("");

  const addMemory = () => {
    if (!newMemory.trim()) {
      return;
    }

    setMemories((previous) => [
      ...previous,
      {
        id: Date.now(),
        text: newMemory,
      },
    ]);

    setNewMemory("");
  };

  const deleteMemory = (id) => {
    setMemories((previous) =>
      previous.filter((memory) => memory.id !== id)
    );
  };

  return (
    <div className="memory-page">
      <h1>AI Memory</h1>

      <p>
        Manage the information that your private AI assistant remembers.
      </p>

      <div className="memory-input">
        <input
          type="text"
          placeholder="Add something to remember..."
          value={newMemory}
          onChange={(event) => setNewMemory(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              addMemory();
            }
          }}
        />

        <button onClick={addMemory}>Add Memory</button>
      </div>

      <div className="memory-list">
        {memories.length === 0 ? (
          <p>No memories saved.</p>
        ) : (
          memories.map((memory) => (
            <div className="memory-card" key={memory.id}>
              <span>{memory.text}</span>

              <button onClick={() => deleteMemory(memory.id)}>
                Delete
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Memory;