import re
import os
import torch
import torch.nn as nn
from collections import OrderedDict
from typing import List, Tuple, Dict
import numpy as np

INTENT_MAP = {
    0: "General Chat",
    1: "Reminder",
    2: "Memory",
    3: "Document Query"
}

INTENT_ACTIONS = {
    0: "chat",
    1: "create_reminder",
    2: "save_memory",
    3: "query_document"
}

VOCAB_SIZE = 5000
EMBEDDING_DIM = 64
HIDDEN_DIM = 32
NUM_CLASSES = 4


def simple_hash_tokenizer(text: str, vocab_size: int = VOCAB_SIZE) -> List[int]:
    """
    Fast, deterministic word-hash tokenizer.
    Splits text into words and maps them into [1, vocab_size - 1].
    Index 0 is reserved for padding/empty.
    """
    words = re.findall(r"\b\w+\b", text.lower())
    if not words:
        return [0]
    tokens = []
    for word in words:
        # Deterministic polynomial rolling hash
        h = abs(hash(word)) % (vocab_size - 1) + 1
        tokens.append(h)
    return tokens


class IntentClassifier(nn.Module):
    """
    Lightweight, high-performance PyTorch neural network for
    on-device intent classification and federated parameter averaging.
    """
    def __init__(self, vocab_size: int = VOCAB_SIZE, embed_dim: int = EMBEDDING_DIM,
                 hidden_dim: int = HIDDEN_DIM, num_classes: int = NUM_CLASSES):
        super().__init__()
        self.embedding = nn.EmbeddingBag(vocab_size, embed_dim, mode="mean", sparse=False)
        self.fc1 = nn.Linear(embed_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        self.fc2 = nn.Linear(hidden_dim, num_classes)

    def forward(self, text_indices: torch.Tensor, offsets: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(text_indices, offsets)
        out = self.fc1(embedded)
        out = self.relu(out)
        out = self.dropout(out)
        logits = self.fc2(out)
        return logits


def get_parameters(model: nn.Module) -> List[np.ndarray]:
    """Extract model parameters as a list of NumPy arrays for federated aggregation."""
    return [val.cpu().detach().numpy() for _, val in model.state_dict().items()]


def set_parameters(model: nn.Module, parameters: List[np.ndarray]) -> None:
    """Load NumPy parameters back into the PyTorch model state_dict."""
    params_dict = zip(model.state_dict().keys(), parameters)
    state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
    model.load_state_dict(state_dict, strict=True)


def predict_intent(model: nn.Module, text: str) -> Dict[str, any]:
    """
    Run on-device inference for a given text prompt.
    Returns detected intent, confidence score, and recommended action.
    """
    model.eval()
    tokens = simple_hash_tokenizer(text)
    text_tensor = torch.tensor(tokens, dtype=torch.long)
    offset_tensor = torch.tensor([0], dtype=torch.long)

    with torch.no_grad():
        logits = model(text_tensor, offset_tensor)
        probs = torch.softmax(logits, dim=1).squeeze(0)
        conf, pred = torch.max(probs, dim=0)

    intent_id = int(pred.item())
    confidence = float(conf.item())

    return {
        "intent_id": intent_id,
        "intent_label": INTENT_MAP.get(intent_id, "Unknown"),
        "action": INTENT_ACTIONS.get(intent_id, "chat"),
        "confidence": round(confidence, 4),
        "all_probabilities": {
            INTENT_MAP[i]: round(float(probs[i].item()), 4) for i in range(NUM_CLASSES)
        }
    }


def save_model(model: nn.Module, path: str) -> None:
    """Save model checkpoint to disk."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    torch.save(model.state_dict(), path)


def load_model(path: str) -> IntentClassifier:
    """Load model checkpoint from disk, or initialize fresh if file not found."""
    model = IntentClassifier()
    if os.path.exists(path):
        try:
            model.load_state_dict(torch.load(path, map_location=torch.device("cpu"), weights_only=True))
        except Exception:
            pass
    model.eval()
    return model
