import os
from dotenv import load_dotenv

load_dotenv()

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