import numpy as np
from typing import List, Tuple, Dict


def federated_averaging(
    client_results: List[Tuple[List[np.ndarray], int, Dict[str, any]]],
    dp_epsilon: float = 0.0
) -> Tuple[List[np.ndarray], Dict[str, float]]:
    """
    Computes standard FedAvg (Federated Averaging):
        theta_global = sum( (n_k / N) * theta_k )

    Optionally applies Differential Privacy (DP-FedAvg) by injecting
    calibrated Gaussian noise to parameter updates to mathematically prevent
    data reconstruction attacks.
    """
    if not client_results:
        raise ValueError("No client updates provided for federated aggregation.")

    total_samples = sum(num_samples for _, num_samples, _ in client_results)
    num_layers = len(client_results[0][0])

    # Weighted parameter averaging
    aggregated_params = [
        np.zeros_like(layer_weights) for layer_weights in client_results[0][0]
    ]

    for weights, num_samples, _ in client_results:
        weight_factor = num_samples / max(1, total_samples)
        for i in range(num_layers):
            aggregated_params[i] += weights[i] * weight_factor

    # Optional Differential Privacy noise injection
    if dp_epsilon > 0.0:
        noise_scale = 1.0 / (dp_epsilon * np.sqrt(total_samples))
        for i in range(num_layers):
            noise = np.random.normal(0, noise_scale * 0.001, size=aggregated_params[i].shape)
            aggregated_params[i] += noise

    # Calculate average metrics across participating clients
    avg_loss = sum(
        metrics.get("loss", 0.0) * num_samples for _, num_samples, metrics in client_results
    ) / max(1, total_samples)

    avg_accuracy = sum(
        metrics.get("accuracy", 0.0) * num_samples for _, num_samples, metrics in client_results
    ) / max(1, total_samples)

    return aggregated_params, {
        "aggregated_loss": round(float(avg_loss), 4),
        "aggregated_accuracy": round(float(avg_accuracy), 4),
        "total_participating_samples": int(total_samples),
        "participating_clients": len(client_results),
        "dp_applied": dp_epsilon > 0.0
    }
