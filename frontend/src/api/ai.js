import api from "./api";

export const sendMessage = async (
  message,
  conversationId = null
) => {
  const response = await api.post("/ai/chat", {
    message,
    conversation_id: conversationId,
  });

  return response.data;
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