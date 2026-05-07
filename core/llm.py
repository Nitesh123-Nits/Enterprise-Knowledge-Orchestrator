import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from core.config import LLM_MODEL, EMBEDDING_MODEL

# Load env vars for API keys
load_dotenv()

def get_llm(temperature=0.0):
    """Initialize the primary Chat model."""
    return ChatGoogleGenerativeAI(model=LLM_MODEL, temperature=temperature)

def get_embeddings():
    """Initialize the embedding model."""
    return GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
