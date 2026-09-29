import api from "./api";

export async function getFederatedStatus() {
  const response = await api.get("/federated/status");
  return response.data;
}

export async function predictIntent(text) {
  const response = await api.post("/federated/predict", { text });
  return response.data;
}

export async function runTrainRound(epochs = 3, dpEpsilon = 1.0) {
  const response = await api.post("/federated/train-round", {
    epochs,
    dp_epsilon: dpEpsilon,
  });
  return response.data;
}
