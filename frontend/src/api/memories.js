import api from "./api";

export const getMemories = async () => {
  const response = await api.get("/memories");

  console.log("RAW MEMORY API RESPONSE:", response.data);

  return response.data;
};

export const createMemory = async (content) => {
  const response = await api.post("/memories", {
    content,
  });

  console.log("CREATE MEMORY RESPONSE:", response.data);

  return response.data;
};

export const deleteMemory = async (memoryId) => {
  const response = await api.delete(`/memories/${memoryId}`);

  console.log("DELETE MEMORY RESPONSE:", response.data);

  return response.data;
};