import api from "./api";

export const sendMessage = async (
  message,
  conversationId = null,
  mode = "private",
  geminiApiKey = null,
  images = null,
  redactPii = true,
  shareContextInPublic = true
) => {
  const payload = {
    message,
    conversation_id: conversationId,
    mode,
    redact_pii: redactPii,
    share_context_in_public: shareContextInPublic,
  };

  if (mode === "public" && geminiApiKey) {
    payload.gemini_api_key = geminiApiKey;
  }
  if (images && images.length) {
    payload.images = images;
  }

  const response = await api.post("/ai/chat", payload);

  return response.data;
};


export const streamMessage = async ({
  message,
  conversationId = null,
  mode = "private",
  images = null,
  redactPii = true,
  shareContextInPublic = true,
  onToken,
  onDone,
}) => {
  const token = localStorage.getItem("token");
  const payload = {
    message,
    conversation_id: conversationId,
    mode,
    redact_pii: redactPii,
    share_context_in_public: shareContextInPublic,
  };
  if (images && images.length) {
    payload.images = images;
  }

  const resp = await fetch(`${api.defaults.baseURL}/ai/chat/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
  });

  if (!resp.ok || !resp.body) {
    let detail = "AI could not reply. Please try again.";
    try {
      const errData = await resp.json();
      if (errData?.detail) detail = errData.detail;
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(detail);
  }

  const reader = resp.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";
  let donePayload = null;

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line.startsWith("data:")) continue;
      const jsonStr = line.slice(5).trim();
      if (!jsonStr) continue;

      let evt;
      try {
        evt = JSON.parse(jsonStr);
      } catch {
        continue;
      }

      if (evt.type === "token" && evt.text) {
        onToken?.(evt.text);
      } else if (evt.type === "error") {
        throw new Error(evt.detail || "AI could not reply. Please try again.");
      } else if (evt.type === "done") {
        donePayload = evt;
        onDone?.(evt);
      }
    }
  }

  return donePayload;
};


export const getChatHistory = async () => {
  const response = await api.get("/ai/chats");

  return response.data;
};


export const deleteChat = async (conversationId) => {
  const response = await api.delete(
    `/ai/chats/${conversationId}`
  );

  return response.data;
};