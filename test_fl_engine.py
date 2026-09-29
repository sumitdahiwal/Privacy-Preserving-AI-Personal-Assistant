import torch
import numpy as np
from backend.federated.model import (
    IntentClassifier,
    get_parameters,
    set_parameters,
    predict_intent
)
from backend.federated.data import SEED_DATA, create_dataloader
from backend.federated.client import AssistantFLClient
from backend.federated.strategy import federated_averaging
from backend.federated.server import coordinate_in_process_round


def test_intent_classifier_forward():
    model = IntentClassifier()
    tokens = torch.tensor([1, 45, 120, 300], dtype=torch.long)
    offsets = torch.tensor([0], dtype=torch.long)
    logits = model(tokens, offsets)
    assert logits.shape == (1, 4)


def test_intent_prediction():
    model = IntentClassifier()
    result = predict_intent(model, "Remind me to call the doctor tomorrow")
    assert "intent_label" in result
    assert "confidence" in result
    assert "action" in result
    assert 0.0 <= result["confidence"] <= 1.0


def test_parameter_extraction_and_restoration():
    model = IntentClassifier()
    params = get_parameters(model)
    assert len(params) > 0
    assert isinstance(params[0], np.ndarray)

    # Modify parameters and restore
    modified_params = [p * 2.0 for p in params]
    set_parameters(model, modified_params)
    restored_params = get_parameters(model)
    np.testing.assert_allclose(restored_params[0], modified_params[0], rtol=1e-5)


def test_assistant_fl_client_fit_and_evaluate():
    dataloader = create_dataloader(SEED_DATA[:8], batch_size=4, shuffle=False)
    client = AssistantFLClient(dataloader=dataloader, client_id="test_client")
    model = IntentClassifier()
    initial_params = get_parameters(model)

    updated_params, num_samples, metrics = client.fit(
        initial_params, {"epochs": 1, "lr": 0.01}
    )
    assert num_samples == 8
    assert "accuracy" in metrics
    assert "loss" in metrics

    loss, eval_samples, eval_metrics = client.evaluate(
        updated_params, {}
    )
    assert eval_samples == 8
    assert "accuracy" in eval_metrics


def test_federated_averaging_strategy():
    # 2 clients
    w1 = [np.array([[1.0, 2.0], [3.0, 4.0]])]
    w2 = [np.array([[3.0, 4.0], [5.0, 6.0]])]
    client_results = [
        (w1, 10, {"loss": 0.5, "accuracy": 0.8}),
        (w2, 10, {"loss": 0.3, "accuracy": 0.9}),
    ]

    aggregated_weights, metrics = federated_averaging(client_results, dp_epsilon=0.0)
    expected_weight = np.array([[2.0, 3.0], [4.0, 5.0]])
    np.testing.assert_allclose(aggregated_weights[0], expected_weight, rtol=1e-5)
    assert metrics["aggregated_accuracy"] == 0.85
    assert metrics["total_participating_samples"] == 20
    assert metrics["participating_clients"] == 2


def test_coordinate_in_process_round():
    d1 = create_dataloader(SEED_DATA[:6], batch_size=2)
    d2 = create_dataloader(SEED_DATA[6:12], batch_size=2)
    c1 = AssistantFLClient(d1, "Client1")
    c2 = AssistantFLClient(d2, "Client2")

    model = IntentClassifier()
    initial_params = get_parameters(model)

    new_params, metrics = coordinate_in_process_round(
        clients=[c1, c2],
        current_parameters=initial_params,
        epochs=1,
        lr=0.01,
        dp_epsilon=0.0
    )

    assert len(new_params) == len(initial_params)
    assert metrics["participating_clients"] == 2
    assert metrics["total_participating_samples"] == 12
