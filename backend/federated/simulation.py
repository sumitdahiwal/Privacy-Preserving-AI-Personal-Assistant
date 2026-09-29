import os
import torch
from backend.federated.model import (
    IntentClassifier,
    get_parameters,
    set_parameters,
    save_model,
    predict_intent
)
from backend.federated.data import IntentDataset, create_dataloader
from backend.federated.client import AssistantFLClient
from backend.federated.server import coordinate_in_process_round


def generate_simulated_client_datasets():
    """Generates non-IID partitioned private datasets for 3 distinct clients."""
    # Client 1: Task/Reminder heavy (e.g. Student)
    client_1_data = [
        ("Remind me to study biology at 4 PM", 1),
        ("Set alarm for morning exam at 6 AM", 1),
        ("Don't let me forget the homework deadline tonight", 1),
        ("Alert me when it is time to submit assignment", 1),
        ("Add a reminder to return library books", 1),
        ("Schedule a reminder for chemistry quiz tomorrow", 1),
        ("Remember that I am majoring in Computer Science", 2),
        ("What is the derivative of sin(x)?", 0),
        ("Can you explain how a binary search tree works?", 0),
        ("Query document: syllabus.pdf", 3),
    ]

    # Client 2: Memory & Preference heavy (e.g. Executive / Professional)
    client_2_data = [
        ("Remember that I prefer morning meetings before 11 AM", 2),
        ("Keep in mind my assistant name is Sarah", 2),
        ("Store this memory: I do not eat dairy products", 2),
        ("Remember my office address is 450 Lexington Ave", 2),
        ("Remember that quarterly review is with Alex", 2),
        ("Remind me to review the quarterly revenue numbers tomorrow", 1),
        ("What does the uploaded quarterly_financials.pdf conclude?", 3),
        ("Extract action items from team_meeting.pdf", 3),
        ("Draft an executive summary for this business plan", 0),
        ("How does compound interest work?", 0),
    ]

    # Client 3: Knowledge & General Exploration heavy (e.g. Casual User)
    client_3_data = [
        ("Tell me an interesting fact about deep sea creatures", 0),
        ("Who wrote the play Hamlet?", 0),
        ("Write a poem about the autumn leaves and mountain mist", 0),
        ("How far is Mars from Earth during closest approach?", 0),
        ("Explain Einstein's theory of general relativity simply", 0),
        ("What are three delicious dinner recipes using chicken and rice?", 0),
        ("Remind me to check the oven in 30 minutes", 1),
        ("Remember my favorite writer is Haruki Murakami", 2),
        ("Summarize the history of ancient Rome", 0),
        ("Does my uploaded book.pdf mention the Roman Senate?", 3),
    ]

    return [client_1_data, client_2_data, client_3_data]


def run_federated_simulation(rounds: int = 5, epochs_per_round: int = 4):
    """
    Simulates a multi-client federated training cycle using FedAvg.
    Demonstrates model convergence without centralizing user datasets.
    """
    print("=" * 65)
    print("  FEDERATED LEARNING SIMULATION (FedAvg)")
    print("  Privacy Guarantee: Zero raw text or user logs leave client nodes")
    print("=" * 65)

    client_data_partitions = generate_simulated_client_datasets()
    clients = []

    for idx, partition in enumerate(client_data_partitions, 1):
        dataloader = create_dataloader(partition, batch_size=4, shuffle=True)
        client = AssistantFLClient(dataloader=dataloader, client_id=f"Client-{idx}")
        clients.append(client)
        print(f"[*] Registered Client-{idx} with {len(partition)} private local samples.")

    # Initialize Global Model
    global_model = IntentClassifier()
    global_params = get_parameters(global_model)
    print(f"\n[+] Global Model Initialized (Parameters: {sum(p.size for p in global_params):,})")

    # Run Federated Training Rounds
    for r in range(1, rounds + 1):
        print(f"\n--- Round {r}/{rounds} ---")
        global_params, metrics = coordinate_in_process_round(
            clients=clients,
            current_parameters=global_params,
            epochs=epochs_per_round,
            lr=0.015,
            dp_epsilon=1.0  # Differential privacy enabled
        )
        print(
            f"    -> FedAvg Aggregation Complete | "
            f"Aggregated Loss: {metrics['aggregated_loss']} | "
            f"Aggregated Accuracy: {metrics['aggregated_accuracy'] * 100:.1f}% | "
            f"DP Applied: {metrics['dp_applied']}"
        )

    # Save aggregated global weights
    set_parameters(global_model, global_params)
    checkpoint_dir = os.path.join(os.path.dirname(__file__), "..", "database")
    checkpoint_path = os.path.join(checkpoint_dir, "global_fl_model.pt")
    save_model(global_model, checkpoint_path)
    print(f"\n[OK] Global model checkpoint successfully saved to: {checkpoint_path}")

    # Validate Global Model Predictions on test queries
    test_queries = [
        "Remind me to call the dentist tomorrow at 2 PM",
        "Remember that I am allergic to gluten and dairy",
        "What does the uploaded PDF say about company policy?",
        "Can you explain the difference between speed and velocity?"
    ]

    print("\n--- Testing Global Intent Classifier Inference ---")
    for query in test_queries:
        result = predict_intent(global_model, query)
        print(f"Query: \"{query}\"")
        print(f"  -> Predicted Intent: [{result['intent_label']}] (Confidence: {result['confidence'] * 100:.1f}%) | Action: {result['action']}\n")

    return global_model, metrics


if __name__ == "__main__":
    run_federated_simulation()
