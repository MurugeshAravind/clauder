"""Gemini configuration for LLM-backed explanation nodes.

Loads GOOGLE_API_KEY from .env file or environment variable.
Falls back gracefully when no key is available.
"""

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


def get_gemini_api_key() -> str | None:
    """Return the Gemini API key from env, or None if not configured."""
    return os.getenv("GOOGLE_API_KEY")


def create_gemini_chat(model: str = DEFAULT_GEMINI_MODEL) -> ChatGoogleGenerativeAI | None:
    """Create a Gemini chat model. Returns None if GOOGLE_API_KEY is not set."""
    key = get_gemini_api_key()
    if not key:
        return None
    return ChatGoogleGenerativeAI(model=model, google_api_key=key)
