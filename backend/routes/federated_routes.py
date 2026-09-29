from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import get_current_user
from backend.services.fl_service import (
    route_user_query,
    run_user_fl_training_round,
    get_fl_status_info
)

router = APIRouter(
    prefix="/federated",
    tags=["Federated Learning"]
)


class PredictIntentRequest(BaseModel):
    text: str


class TrainRoundRequest(BaseModel):
    epochs: int = 3
    dp_epsilon: float = 1.0


@router.get("/status")
def get_status(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Returns real-time status of the federated learning framework."""
    return get_fl_status_info(db=db, user_id=current_user.id)


@router.post("/predict")
def predict_intent_endpoint(
    request: PredictIntentRequest,
    current_user=Depends(get_current_user)
):
    """
    Classifies a query using the on-device federated global model.
    Infers without transmitting prompt to external third parties.
    """
    result = route_user_query(request.text)
    return result


@router.post("/train-round")
def train_round_endpoint(
    request: TrainRoundRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Participates in a Federated Averaging round.
    Trains on local private database records and performs FedAvg parameter aggregation.
    """
    result = run_user_fl_training_round(
        db=db,
        user_id=current_user.id,
        epochs=request.epochs,
        dp_epsilon=request.dp_epsilon
    )
    return result
