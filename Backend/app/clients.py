import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
OLLAMA_KEY = os.getenv("OLLAMA_KEY")

GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL")
GEMINI_KEY = os.getenv("GEMINI_KEY")

local_client = OpenAI(
    base_url= OLLAMA_BASE_URL,
    api_key= OLLAMA_KEY
)

cloud_client = OpenAI(
    base_url= GEMINI_BASE_URL,
    api_key= GEMINI_KEY
)