"""Configuration centralisée — charge les variables depuis .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
MODEL_DIR = Path(os.getenv("MODEL_DIR", "model"))
if not MODEL_DIR.is_absolute():
    MODEL_DIR = ROOT / MODEL_DIR
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_URL = os.getenv("API_URL", "http://localhost:8000")
