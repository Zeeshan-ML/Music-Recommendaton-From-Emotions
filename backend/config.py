# File: backend/config.py
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env file from the parent directory
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Access environment variables
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")

def validate_settings():
    if not SPOTIFY_CLIENT_ID:
        raise ValueError("SPOTIFY_CLIENT_ID is required")
    if not SPOTIFY_CLIENT_SECRET:
        raise ValueError("SPOTIFY_CLIENT_SECRET is required")
    if not SPOTIFY_REDIRECT_URI:
        raise ValueError("SPOTIFY_REDIRECT_URI is required")

# ✅ Create a settings object to import
class Settings:
    def __init__(self):
        self.SPOTIFY_CLIENT_ID = SPOTIFY_CLIENT_ID
        self.SPOTIFY_CLIENT_SECRET = SPOTIFY_CLIENT_SECRET
        self.SPOTIFY_REDIRECT_URI = SPOTIFY_REDIRECT_URI

settings = Settings()
