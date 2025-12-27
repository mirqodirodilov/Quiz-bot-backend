import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # project root
env_path = BASE_DIR / ".env"

load_dotenv(env_path)

BOT_TOKEN = os.getenv("BOT_TOKEN")
API_BASE_URL = os.getenv("API_BASE_URL")

if not BOT_TOKEN:
    raise RuntimeError("BOT TOKEN .env faylda ko'rsatilmagan!")
