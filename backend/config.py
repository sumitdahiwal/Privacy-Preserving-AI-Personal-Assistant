import os
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

# ==========================================
# JWT Configuration
# ==========================================

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "sumit_vit_2026_super_secret_key"
)

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60


# ==========================================
# AI Model
# ==========================================

MODEL_NAME = "google/gemma-2-2b-it"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()