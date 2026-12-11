import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { streamMessage, getChatHistory, deleteChat } from "../api/ai";
import { uploadDocument } from "../api/documents";

function extractText(node) {
  if (typeof node === "string") return node;
  if (Array.isArray(node)) return node.map(extractText).join("");
  if (node && typeof node === "object" && node.props?.children) {
    return extractText(node.props.children);
  }
  return "";
}

function CodeBlock({ children, ...props }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const codeText = extractText(children).replace(/\n$/, "");
    try {
      await navigator.clipboard.writeText(codeText);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // ignore clipboard failures
    }
  };

  return (
    <div className="code-block-wrap">
      <button type="button" className="mini-btn code-copy-btn" onClick={handleCopy}>
        {copied ? "✓ Copied" : "Copy"}
      </button>
      <pre {...props}>{children}</pre>
    </div>
  );
}

const markdownComponents = {
  pre: CodeBlock,
};

function readImageAsAttachment(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      const commaIdx = result.indexOf(",");
      const base64 = commaIdx >= 0 ? result.slice(commaIdx + 1) : result;
      resolve({
        data: base64,
        mime_type: file.type || "image/png",
        name: file.name,
        previewUrl: result,
      });
    };
    reader.onerror = () => reject(new Error(`Could not read ${file.name}`));
    reader.readAsDataURL(file);
  });
}

function ChatPage() {
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [message, setMessage] = useState("");
  const [pendingMessage, setPendingMessage] = useState("");
  const [streamingReply, setStreamingReply] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [statusNote, setStatusNote] = useState("");
  const [copiedId, setCopiedId] = useState(null);
  const [mode, setMode] = useState(() => localStorage.getItem("ai_chat_mode") || "private");
  const [images, setImages] = useState([]);
  const [attachMenuOpen, setAttachMenuOpen] = useState(false);

  const fileInputRef = useRef(null);
  const imageInputRef = useRef(null);
  const attachMenuRef = useRef(null);
  const messagesEndRef = useRef(null);

  const load = async () => {
    try {
      const r = await getChatHistory();
      setConversations(r.chats || []);
    } catch (e) {
      setError(e.response?.data?.detail || "Could not load chat history.");
    }
  };

  useEffect(() => {
    load();
  }, []);

  useEffect(() => {
    const onDocClick = (e) => {
      if (attachMenuRef.current && !attachMenuRef.current.contains(e.target)) {
        setAttachMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  const switchMode = (nextMode) => {
    setMode(nextMode);
    localStorage.setItem("ai_chat_mode", nextMode);
    setError("");
  };

  const active = conversations.find((c) => c.id === activeId);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [active?.messages?.length, pendingMessage, streamingReply, activeId]);

  const sendPrompt = async (promptText, attachedImages = []) => {
    const cleanText = promptText.trim();
    if ((!cleanText && !attachedImages.length) || loading) return;

    const displayPrompt = cleanText || `[${attachedImages.length} image(s) attached]`;
    setPendingMessage(displayPrompt);
    setStreamingReply("");
    setLoading(true);
    setError("");

    try {
      const payloadImages = attachedImages.map(({ data, mime_type, name }) => ({
        data,
        mime_type,
        name,
      }));

      const doneEvt = await streamMessage({
        message: cleanText || "Please analyze the attached image(s).",
        conversationId: activeId,
        mode,
        images: payloadImages.length ? payloadImages : null,
        redactPii: false,
        shareContextInPublic: true,
        onToken: (chunk) => {
          setStreamingReply((prev) => prev + chunk);
        },
      });

      await load();
      if (activeId == null && doneEvt?.conversation_id != null) {
        setActiveId(doneEvt.conversation_id);
      }
      return true;
    } catch (e) {
      setError(e.message || e.response?.data?.detail || "AI could not reply. Please try again.");
      return false;
    } finally {
      setPendingMessage("");
      setStreamingReply("");
      setLoading(false);
    }
  };

  const send = async () => {
    const text = message.trim();
    if ((!text && !images.length) || loading) return;

    const currentImages = images;
    setMessage("");
    setImages([]);

    const ok = await sendPrompt(text, currentImages);
    if (!ok) {
      setMessage(text);
      setImages(currentImages);
    }
  };

  const handleRegenerate = async (item) => {
    if (loading) return;
    await sendPrompt(item.message, []);
  };

  const handleCopyReply = async (id, text) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId((cur) => (cur === id ? null : cur)), 1800);
    } catch {
      // ignore clipboard errors
    }
  };

  const handleUpload = async (e) => {
    const files = Array.from(e.target.files || []);
    if (!files.length) return;
    try {
      setUploading(true);
      setError("");
      setStatusNote("");

      const results = await Promise.allSettled(
        files.map((file) => uploadDocument(file).then(() => file.name))
      );

      const succeeded = results
        .filter((r) => r.status === "fulfilled")
        .map((r) => r.value);
      const failed = results
        .map((r, idx) =>
          r.status === "rejected"
            ? `${files[idx].name}: ${r.reason?.response?.data?.detail || "upload failed"}`
            : null
        )
        .filter(Boolean);

      if (succeeded.length) {
        const names = succeeded.map((n) => `"${n}"`).join(", ");
        setStatusNote(
          `Uploaded ${succeeded.length} ${succeeded.length === 1 ? "document" : "documents"} (${names}) — now available as context in chat.`
        );
      }
      if (failed.length) {
        setError(failed.join(" | "));
      }
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleImageSelect = async (e) => {
    const files = Array.from(e.target.files || []);
    if (!files.length) return;
    try {
      const parsed = await Promise.all(files.map(readImageAsAttachment));
      setImages((prev) => [...prev, ...parsed]);
    } catch (err) {
      setError(err.message || "Could not load selected image.");
    } finally {
      if (imageInputRef.current) imageInputRef.current.value = "";
    }
  };

  const remove = async (id) => {
    try {
      await deleteChat(id);
      setConversations((x) => x.filter((c) => c.id !== id));
      if (activeId === id) setActiveId(null);
    } catch {
      setError("Could not delete conversation.");
    }
  };

  const isPublic = mode === "public";
  const activeMessages = active?.messages || [];

  return (
    <div className="chat-layout">
      <aside className="chat-side">
        <div className="brand">
          <div className="brand-orb">✦</div>
          <div>
            <strong>AI Chat</strong>
            <small>{isPublic ? "Public conversations" : "Private conversations"}</small>
          </div>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => {
            setActiveId(null);
            setMessage("");
            setImages([]);
            setError("");
          }}
        >
          ＋ New conversation
        </button>
        <div className="eyebrow" style={{ margin: "8px 4px" }}>
          History
        </div>
        <div className="chat-list">
          {conversations.length ? (
            conversations.map((c) => (
              <div
                key={c.id}
                className={"chat-item " + (c.id === activeId ? "active" : "")}
                onClick={() => setActiveId(c.id)}
              >
                <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                  <span
                    style={{
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {c.title || c.messages?.[0]?.message || "Conversation"}
                  </span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      remove(c.id);
                    }}
                    style={{
                      background: "none",
                      border: 0,
                      color: "#ef8e8e",
                      cursor: "pointer",
                    }}
                  >
                    ×
                  </button>
                </div>
              </div>
            ))
          ) : (
            <div className="empty" style={{ padding: 20 }}>
              No conversations yet.
            </div>
          )}
        </div>
      </aside>

      <main className="chat-main">
        <header className="chat-header" style={{ alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          <div>
            <div className="eyebrow">{isPublic ? "Public AI" : "Private AI"}</div>
            <strong>Assistant</strong>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
            <div
              style={{
                display: "inline-flex",
                background: "#09191e",
                border: "1px solid rgba(116,229,214,.16)",
                borderRadius: 12,
                padding: 4,
                gap: 4,
              }}
            >
              <button
                type="button"
                onClick={() => switchMode("private")}
                style={{
                  padding: "6px 12px",
                  borderRadius: 9,
                  border: 0,
                  cursor: "pointer",
                  fontSize: 13,
                  fontWeight: 700,
                  background: !isPublic ? "linear-gradient(135deg,#27d3be,#16a9b0)" : "transparent",
                  color: !isPublic ? "#031314" : "#8ea3a7",
                }}
              >
                Private
              </button>
              <button
                type="button"
                onClick={() => switchMode("public")}
                style={{
                  padding: "6px 12px",
                  borderRadius: 9,
                  border: 0,
                  cursor: "pointer",
                  fontSize: 13,
                  fontWeight: 700,
                  background: isPublic ? "linear-gradient(135deg,#f59e0b,#d97706)" : "transparent",
                  color: isPublic ? "#1b1102" : "#8ea3a7",
                }}
              >
                Public
              </button>
            </div>

            <div className="active-badge" style={{ color: isPublic ? "#fcd34d" : "#9ff7e8" }}>
              <span
                className="pulse"
                style={
                  isPublic
                    ? { background: "#f59e0b", boxShadow: "0 0 0 0 rgba(245,158,11,.6)" }
                    : undefined
                }
              />
              {isPublic ? "Cloud" : "Protected"}
            </div>
          </div>
        </header>

        {error && (
          <div className="alert alert-error" style={{ margin: "14px 24px 0" }}>
            {error}
          </div>
        )}

        {statusNote && (
          <div
            className="alert alert-success"
            style={{
              margin: "14px 24px 0",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 12,
            }}
          >
            <span>{statusNote}</span>
            <button
              type="button"
              onClick={() => setStatusNote("")}
              style={{ background: "none", border: 0, color: "inherit", cursor: "pointer", fontWeight: 700 }}
            >
              ×
            </button>
          </div>
        )}

        <div className="messages">
          {!active && !pendingMessage ? (
            <div className="welcome">
              <div className="brand-orb" style={{ margin: "0 auto 18px" }}>
                ✦
              </div>
              <div className="eyebrow">
                {isPublic ? "Your public assistant" : "Your private assistant"}
              </div>
              <h1 className="title" style={{ fontSize: 38 }}>
                What can I help you with?
              </h1>
              <p className="subtitle" style={{ margin: "auto" }}>
                {isPublic
                  ? "Public mode uses cloud responses with optional PII masking and saved context."
                  : "Private mode runs 100% locally. Your messages stay on your device."}
              </p>
            </div>
          ) : (
            <div className="bubble-wrap">
              {activeMessages.map((item, idx) => {
                const msgMode = item.mode === "public" ? "public" : "private";
                const isLast = idx === activeMessages.length - 1 && !pendingMessage;
                return (
                  <div key={item.id}>
                    <div className="bubble user">
                      <div className="bubble-label">You</div>
                      {item.message}
                    </div>
                    <div className="bubble ai">
                      <div className="bubble-head">
                        <div className="bubble-head-left">
                          <span className="bubble-label">AI ✦</span>
                          <span className={`mode-pill ${msgMode}`}>
                            {msgMode === "public" ? "Public" : "Private"}
                          </span>
                        </div>
                        <div className="bubble-actions">
                          <button
                            type="button"
                            className="mini-btn"
                            onClick={() => handleCopyReply(item.id, item.response)}
                          >
                            {copiedId === item.id ? "✓ Copied" : "Copy"}
                          </button>
                          {isLast && (
                            <button
                              type="button"
                              className="mini-btn"
                              disabled={loading}
                              onClick={() => handleRegenerate(item)}
                            >
                              ↻ Regenerate
                            </button>
                          )}
                        </div>
                      </div>
                      <div className="ai-markdown">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={markdownComponents}
                        >
                          {item.response}
                        </ReactMarkdown>
                      </div>
                    </div>
                  </div>
                );
              })}

              {pendingMessage && (
                <div>
                  <div className="bubble user">
                    <div className="bubble-label">You</div>
                    {pendingMessage}
                  </div>
                  <div className="bubble ai">
                    <div className="bubble-head">
                      <div className="bubble-head-left">
                        <span className="bubble-label">AI ✦</span>
                        <span className={`mode-pill ${mode}`}>
                          {isPublic ? "Public" : "Private"}
                        </span>
                      </div>
                    </div>
                    {streamingReply ? (
                      <div className="ai-markdown">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={markdownComponents}
                        >
                          {streamingReply}
                        </ReactMarkdown>
                      </div>
                    ) : (
                      <span style={{ opacity: 0.75 }}>Thinking…</span>
                    )}
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <div className="chat-input">
          {images.length > 0 && (
            <div className="img-preview-strip">
              {images.map((img, idx) => (
                <div key={`${img.name}-${idx}`} className="img-chip">
                  <img src={img.previewUrl} alt={img.name} />
                  <span style={{ fontSize: 12, color: "#dffdfa", maxWidth: 140, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {img.name}
                  </span>
                  <button
                    type="button"
                    className="img-chip-remove"
                    onClick={() => setImages((prev) => prev.filter((_, i) => i !== idx))}
                    title="Remove image"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          )}

          <div className="chat-input-inner" style={{ alignItems: "center" }}>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".txt,.pdf,.docx"
              hidden
              onChange={handleUpload}
              disabled={uploading}
            />
            <input
              ref={imageInputRef}
              type="file"
              multiple
              accept="image/*"
              hidden
              onChange={handleImageSelect}
              disabled={loading}
            />
            <div ref={attachMenuRef} style={{ position: "relative" }}>
              <button
                type="button"
                className="btn"
                disabled={uploading || loading}
                onClick={() => setAttachMenuOpen((o) => !o)}
                title="Attach document or image"
                style={{
                  width: 44,
                  height: 44,
                  padding: 0,
                  display: "grid",
                  placeItems: "center",
                  fontSize: 20,
                  lineHeight: 1,
                }}
              >
                {uploading ? "…" : "＋"}
              </button>
              {attachMenuOpen && (
                <div
                  style={{
                    position: "absolute",
                    bottom: "calc(100% + 10px)",
                    left: 0,
                    minWidth: 190,
                    background: "#0d1d22",
                    border: "1px solid rgba(116,229,214,.2)",
                    borderRadius: 12,
                    padding: 6,
                    boxShadow: "0 12px 30px rgba(0,0,0,.45)",
                    display: "grid",
                    gap: 4,
                    zIndex: 20,
                  }}
                >
                  <button
                    type="button"
                    className="chat-item"
                    style={{ display: "flex", alignItems: "center", gap: 8, padding: "9px 12px", fontSize: 13 }}
                    onClick={() => {
                      setAttachMenuOpen(false);
                      fileInputRef.current?.click();
                    }}
                  >
                    📄 Upload Document
                  </button>
                  <button
                    type="button"
                    className="chat-item"
                    style={{ display: "flex", alignItems: "center", gap: 8, padding: "9px 12px", fontSize: 13 }}
                    onClick={() => {
                      setAttachMenuOpen(false);
                      imageInputRef.current?.click();
                    }}
                  >
                    🖼️ Upload Image
                  </button>
                </div>
              )}
            </div>
            <textarea
              className="textarea"
              rows="2"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  send();
                }
              }}
              placeholder={
                isPublic
                  ? "Message your public AI assistant..."
                  : "Message your private AI assistant..."
              }
            />
            <button
              className="btn btn-primary"
              disabled={loading || (!message.trim() && !images.length)}
              onClick={send}
            >
              {loading ? "Streaming…" : "Send →"}
            </button>
          </div>
          <p className="chat-hint">
            Enter to send · Shift + Enter for a new line · Supports TXT, PDF, DOCX &amp; Images
          </p>
        </div>
      </main>
    </div>
  );
}

export default ChatPage;
