"""
Federated Learning Package for Privacy-Preserving AI Personal Assistant.
"""
from backend.federated.model import (
    IntentClassifier,
    predict_intent,
    load_model,
    save_model
)
from backend.federated.client import AssistantFLClient
from backend.federated.strategy import federated_averaging
