import os
from typing import List, Dict, Tuple
import numpy as np

import flwr as fl
from flwr.server.strategy import FedAvg

from backend.federated.strategy import federated_averaging
from backend.federated.client import AssistantFLClient


def create_flower_fedavg_strategy(min_clients: int = 2) -> FedAvg:
    """Configures Flower's FedAvg strategy with custom weighted evaluation."""
    def weighted_average(metrics: List[Tuple[int, Dict[str, float]]]) -> Dict[str, float]:
        accuracies = [num_examples * m["accuracy"] for num_examples, m in metrics if "accuracy" in m]
        examples = [num_examples for num_examples, m in metrics if "accuracy" in m]
        if not examples:
            return {}
        return {"accuracy": sum(accuracies) / sum(examples)}

    return FedAvg(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=min_clients,
        min_evaluate_clients=min_clients,
        min_available_clients=min_clients,
        evaluate_metrics_aggregation_fn=weighted_average,
    )


def start_flower_grpc_server(
    server_address: str = "0.0.0.0:8080",
    num_rounds: int = 3,
    min_clients: int = 2
):
    """Starts a standalone gRPC Flower aggregation server."""
    strategy = create_flower_fedavg_strategy(min_clients=min_clients)
    print(f"Starting Flower Federated Aggregation Server on {server_address}...")
    fl.server.start_server(
        server_address=server_address,
        config=fl.server.ServerConfig(num_rounds=num_rounds),
        strategy=strategy,
    )


def coordinate_in_process_round(
    clients: List[AssistantFLClient],
    current_parameters: List[np.ndarray],
    epochs: int = 3,
    lr: float = 0.01,
    dp_epsilon: float = 0.0
) -> Tuple[List[np.ndarray], Dict[str, any]]:
    """
    Executes an in-process federated learning round across participating clients.
    Clients receive current global weights, train strictly on their local partition,
    and return weight tensors which are aggregated via FedAvg.
    """
    config = {"epochs": epochs, "lr": lr}
    client_results = []

    for client in clients:
        updated_weights, num_samples, metrics = client.fit(current_parameters, config)
        client_results.append((updated_weights, num_samples, metrics))

    new_global_parameters, round_metrics = federated_averaging(
        client_results, dp_epsilon=dp_epsilon
    )

    return new_global_parameters, round_metrics
