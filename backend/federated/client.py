import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from typing import List, Dict, Tuple
import numpy as np

import flwr as fl
from flwr.common import NDArrays, Scalar

from backend.federated.model import (
    IntentClassifier,
    get_parameters,
    set_parameters
)


class AssistantFLClient(fl.client.NumPyClient):
    """
    Flower Federated Learning Client for the Privacy-Preserving Assistant.
    Trains on local on-device interaction data without ever uploading raw text.
    """
    def __init__(self, dataloader: DataLoader, client_id: str = "local_assistant"):
        self.client_id = client_id
        self.dataloader = dataloader
        self.model = IntentClassifier()
        self.device = torch.device("cpu")
        self.model.to(self.device)
        self.criterion = nn.CrossEntropyLoss()

    def get_parameters(self, config: Dict[str, Scalar]) -> NDArrays:
        """Return the current local model parameters."""
        return get_parameters(self.model)

    def fit(
        self, parameters: NDArrays, config: Dict[str, Scalar]
    ) -> Tuple[NDArrays, int, Dict[str, Scalar]]:
        """
        Train local model on local private data for specified epochs.
        Returns updated parameters and local metrics.
        """
        set_parameters(self.model, parameters)

        epochs = int(config.get("epochs", 3))
        lr = float(config.get("lr", 0.01))

        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        self.model.train()

        total_loss = 0.0
        correct = 0
        total_samples = 0

        for epoch in range(epochs):
            epoch_loss = 0.0
            epoch_correct = 0
            epoch_total = 0

            for texts, offsets, labels in self.dataloader:
                texts = texts.to(self.device)
                offsets = offsets.to(self.device)
                labels = labels.to(self.device)

                optimizer.zero_grad()
                outputs = self.model(texts, offsets)
                loss = self.criterion(outputs, labels)
                loss.backward()
                optimizer.step()

                epoch_loss += loss.item() * len(labels)
                _, predicted = torch.max(outputs.data, 1)
                epoch_correct += (predicted == labels).sum().item()
                epoch_total += len(labels)

            total_loss = epoch_loss / max(1, epoch_total)
            correct = epoch_correct
            total_samples = epoch_total

        accuracy = correct / max(1, total_samples)

        metrics = {
            "loss": float(total_loss),
            "accuracy": float(accuracy),
            "samples": int(total_samples),
            "client_id": self.client_id
        }

        return get_parameters(self.model), total_samples, metrics

    def evaluate(
        self, parameters: NDArrays, config: Dict[str, Scalar]
    ) -> Tuple[float, int, Dict[str, Scalar]]:
        """Evaluate parameters on local dataset."""
        set_parameters(self.model, parameters)
        self.model.eval()

        total_loss = 0.0
        correct = 0
        total_samples = 0

        with torch.no_grad():
            for texts, offsets, labels in self.dataloader:
                texts = texts.to(self.device)
                offsets = offsets.to(self.device)
                labels = labels.to(self.device)

                outputs = self.model(texts, offsets)
                loss = self.criterion(outputs, labels)

                total_loss += loss.item() * len(labels)
                _, predicted = torch.max(outputs.data, 1)
                correct += (predicted == labels).sum().item()
                total_samples += len(labels)

        avg_loss = total_loss / max(1, total_samples)
        accuracy = correct / max(1, total_samples)

        return float(avg_loss), total_samples, {"accuracy": float(accuracy)}
