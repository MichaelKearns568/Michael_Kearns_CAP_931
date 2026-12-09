"""Centralized provider configuration. No API calls at import time."""
import os
from pathlib import Path


def get_model():
    from dotenv import load_dotenv
    from langchain_groq import ChatGroq

    # Load from the project root when running the classroom src layout.
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise ValueError("GROQ_API_KEY is missing. Copy .env.example to .env.")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip() or "openai/gpt-oss-20b"
    return ChatGroq(model=model, timeout=90, max_retries=1)
