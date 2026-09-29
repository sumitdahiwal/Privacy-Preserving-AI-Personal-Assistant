from fastapi import APIRouter

from backend.services.federated_learning import (
    finalize_round,
    get_global_model,
    initialize_global_model,
    submit_client_update,
)

router = APIRouter(prefix="/federated", tags=["Federated Learning"])


@router.get("/health")
def federated_health():
    return {"status": "ok", "model": get_global_model()}


@router.post("/initialize")
def initialize_model(payload: dict):
    weights = payload.get("weights", {})
    return initialize_global_model(weights)


@router.post("/client-update")
def client_update(payload: dict):
    client_id = payload.get("client_id")
    weights = payload.get("weights", {})
    samples = payload.get("samples", 0)
    round_number = payload.get("round_number", 0)

    if not client_id:
        return {"error": "client_id is required"}

    return submit_client_update(
        client_id=client_id,
        weights=weights,
        samples=samples,
        round_number=round_number,
    )


@router.post("/finalize-round")
def finalize_model_round(payload: dict):
    round_number = payload.get("round_number", 0)
    return finalize_round(round_number)
