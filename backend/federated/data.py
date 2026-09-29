import torch
from torch.utils.data import Dataset, DataLoader
from typing import List, Tuple
from sqlalchemy.orm import Session

from backend.federated.model import simple_hash_tokenizer
from backend.models.chat import Chat
from backend.models.memory import Memory
from backend.models.reminder import Reminder
from backend.models.document import Document

# Base seed dataset covering all assistant task categories
SEED_DATA: List[Tuple[str, int]] = [
    # 0: General Chat
    ("Hello, how are you today?", 0),
    ("What is the capital of France?", 0),
    ("Can you explain how photosynthesis works?", 0),
    ("Write a short poem about the ocean and night sky", 0),
    ("Tell me a funny joke about programming", 0),
    ("Who was the first person to walk on the moon?", 0),
    ("What are the best practices for clean Python code?", 0),
    ("How do airplane wings generate lift?", 0),
    ("Summarize the history of the Renaissance", 0),
    ("Give me three healthy breakfast ideas with eggs", 0),

    # 1: Reminder
    ("Remind me to buy groceries at 6 PM tomorrow", 1),
    ("Set an alarm for 7:30 AM", 1),
    ("Create a reminder to pay the electricity bill on Friday", 1),
    ("Don't let me forget the team standup meeting at 10 AM", 1),
    ("Schedule an alert for my dental appointment next Monday", 1),
    ("Remind me to take my medicine after dinner", 1),
    ("Set a timer for 25 minutes for study session", 1),
    ("Please remind me to call mom this evening", 1),
    ("Alert me when it is time to submit the project report", 1),
    ("Add a reminder to renew car insurance before end of the month", 1),

    # 2: Memory
    ("Remember that I am allergic to peanuts and shellfish", 2),
    ("Keep in mind that my sister's birthday is on August 15th", 2),
    ("Remember that I prefer reading in dark mode theme", 2),
    ("Don't forget my car plate registration number is 8842", 2),
    ("Please remember that I work as a backend software engineer", 2),
    ("Note down that my favorite coffee is oat milk cappuccino", 2),
    ("Remember that I am studying for my master degree in AI", 2),
    ("Store this memory: I speak English, Spanish, and French", 2),
    ("Remember my primary emergency contact is my brother John", 2),
    ("Keep this in your memory: I prefer concise bullet-point answers", 2),

    # 3: Document Query
    ("What does the uploaded document say about annual revenue?", 3),
    ("Can you summarize the PDF report I uploaded yesterday?", 3),
    ("Explain the conclusions mentioned on page 4 of the document", 3),
    ("Does my uploaded file contain any information about GDPR compliance?", 3),
    ("Search my uploaded documents for mentions of project deadlines", 3),
    ("Summarize key findings from the research paper I added", 3),
    ("What does the attached file state about employee benefits?", 3),
    ("Extract the main action items from my uploaded meeting notes", 3),
    ("Check my document for any reference to quarterly budget limits", 3),
    ("According to the PDF, what were the test results in section 3?", 3),
]


class IntentDataset(Dataset):
    """PyTorch Dataset for text intent pairs."""
    def __init__(self, samples: List[Tuple[str, int]]):
        self.samples = samples

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[str, int]:
        return self.samples[idx]


def collate_batch(batch: List[Tuple[str, int]]):
    """Collate function for torch EmbeddingBag text batches."""
    label_list, text_list, offsets = [], [], [0]
    for (_text, _label) in batch:
        label_list.append(_label)
        tokens = simple_hash_tokenizer(_text)
        processed_text = torch.tensor(tokens, dtype=torch.int64)
        text_list.append(processed_text)
        offsets.append(processed_text.size(0))

    label_tensor = torch.tensor(label_list, dtype=torch.int64)
    offsets_tensor = torch.tensor(offsets[:-1]).cumsum(dim=0)
    text_tensor = torch.cat(text_list)
    return text_tensor, offsets_tensor, label_tensor


def get_user_training_data(db: Session, user_id: int) -> List[Tuple[str, int]]:
    """
    Combines general benchmark samples with the user's private local interactions
    extracted directly from SQLite without sending them anywhere.
    """
    samples = list(SEED_DATA)

    # Add user's reminders as class 1
    reminders = db.query(Reminder).filter(Reminder.user_id == user_id).all()
    for r in reminders:
        samples.append((f"Remind me: {r.title}", 1))

    # Add user's memories as class 2
    memories = db.query(Memory).filter(Memory.user_id == user_id).all()
    for m in memories:
        samples.append((f"Remember: {m.content}", 2))

    # Add user's chats as class 0
    chats = db.query(Chat).filter(Chat.user_id == user_id).limit(30).all()
    for c in chats:
        samples.append((c.message, 0))

    # Add user's documents as class 3
    docs = db.query(Document).filter(Document.user_id == user_id).all()
    for d in docs:
        samples.append((f"Query document: {d.filename}", 3))

    return samples


def create_dataloader(samples: List[Tuple[str, int]], batch_size: int = 8, shuffle: bool = True) -> DataLoader:
    """Create a DataLoader ready for local client training."""
    dataset = IntentDataset(samples)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        collate_fn=collate_batch
    )
