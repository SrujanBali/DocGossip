import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
OLLAMA_KEY = os.getenv("OLLAMA_KEY")

local_client = OpenAI(
    base_url= OLLAMA_BASE_URL,
    api_key= OLLAMA_KEY
)