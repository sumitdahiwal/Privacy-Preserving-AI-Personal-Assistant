from __future__ import annotations

from typing import Dict, List, Any


_global_model = {
    "round": 0,
    "weights": {},
    "client_updates": {},
}


def initialize_global_model(initial_weights: Dict[str, float]) -> Dict[str, Any]:
    """Initialize the shared global model."""
    global _global_model
    _global_model = {
        "round": 0,
        "weights": dict(initial_weights),
        "client_updates": {},
    }
    return _global_model


def get_global_model() -> Dict[str, Any]:
    """Return the current global model state."""
    return _global_model


def aggregate_model_updates(updates: List[Dict[str, Any]]) -> Dict[str, float]:
    """Aggregate client updates using sample-weighted federated averaging.

    This keeps the prototype faithful to the standard FL pattern: each client
    contributes according to the size of its local dataset.
    """
    if not updates:
        return {}

    total_samples = sum(int(item.get("samples", 1)) for item in updates)
    if total_samples == 0:
        return {}

    result: Dict[str, float] = {}
    keys = sorted({key for item in updates for key in item.get("weights", {})})

    for key in keys:
        weighted_sum = sum(
            float(item.get("weights", {}).get(key, 0.0)) * int(item.get("samples", 1))
            for item in updates
        )
        result[key] = weighted_sum / total_samples

    return result


def submit_client_update(
    client_id: str,
    weights: Dict[str, float],
    samples: int,
    round_number: int,
) -> Dict[str, Any]:
    """Store a client's model update for the current federation round."""
    global _global_model

    _global_model["client_updates"].setdefault(round_number, {})
    _global_model["client_updates"][round_number][client_id] = {
        "weights": dict(weights),
        "samples": int(samples),
    }

    round_updates = list(_global_model["client_updates"].get(round_number, {}).values())
    if round_updates:
        average_weights = aggregate_model_updates(round_updates)
        _global_model["round"] = round_number
        _global_model["weights"] = average_weights

    return _global_model


def finalize_round(round_number: int) -> Dict[str, Any]:
    """Aggregate all updates for a round and prepare the next round."""
    global _global_model

    round_updates = list(_global_model["client_updates"].get(round_number, {}).values())
    if round_updates:
        _global_model["weights"] = aggregate_model_updates(round_updates)
        _global_model["round"] = round_number

    return _global_model
