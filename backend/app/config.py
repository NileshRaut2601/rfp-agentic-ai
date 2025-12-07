import os
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

# ---------------------------
# ENSURE .env IS LOADED
# ---------------------------

# Path of current file (backend/app/config.py)
current_dir = os.path.dirname(__file__)

# Path to backend/.env  (one level above /app)
root_env_path = os.path.join(current_dir, "..", ".env")

# Normalize path
root_env_path = os.path.abspath(root_env_path)

# Load the .env file from backend/
if os.path.exists(root_env_path):
    load_dotenv(root_env_path)
else:
    print("⚠️ WARNING: .env NOT found at:", root_env_path)

# ---------------------------
# SETTINGS MODEL
# ---------------------------

class Settings(BaseSettings):
    DATABASE_URL: str = Field(...)

    class Config:
        env_file = root_env_path
        extra = "allow"


settings = Settings()
