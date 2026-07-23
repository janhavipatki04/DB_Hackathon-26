import os
from dotenv import load_dotenv
from google import genai


def get_gemini_client() -> genai.Client:
    """Read API key from .env and return an initialized google-genai Client."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key.strip() == "" or api_key == "your_api_key_here":
        raise ValueError("GEMINI_API_KEY is not set or valid in .env file.")
    
    return genai.Client(api_key=api_key)
