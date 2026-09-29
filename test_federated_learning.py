from backend.services.federated_learning import (
    aggregate_model_updates,
    get_global_model,
    initialize_global_model,
    submit_client_update,
)


def test_aggregate_model_updates_averages_weights():
    updates = [
        {"weights": {"w1": 1.0, "w2": 2.0}, "samples": 2},
        {"weights": {"w1": 3.0, "w2": 4.0}, "samples": 4},
    ]

    result = aggregate_model_updates(updates)

    assert result == {"w1": 2.3333333333333335, "w2": 3.3333333333333335}


def test_submit_client_update_updates_global_round_state():
    initialize_global_model({"w1": 0.0, "w2": 0.0})

    submit_client_update(
        client_id="client-1",
        weights={"w1": 1.0, "w2": 2.0},
        samples=2,
        round_number=1,
    )

    submit_client_update(
        client_id="client-2",
        weights={"w1": 3.0, "w2": 4.0},
        samples=4,
        round_number=1,
    )

    model = get_global_model()

    assert model["round"] == 1
    assert model["weights"] == {"w1": 2.3333333333333335, "w2": 3.3333333333333335}
