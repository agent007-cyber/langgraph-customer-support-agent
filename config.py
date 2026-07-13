"""Shared config: local LLM setup, constants and file paths."""

import os
from dotenv import load_dotenv

load_dotenv()

# Local model served by Ollama. Override via .env if needed.
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:latest")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


def get_llm(temperature=0.3):
    """Return a ChatOllama instance for the configured local model."""
    # Import lazily so config and database utilities remain usable without
    # loading the LLM integration during lightweight tooling and tests.
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=temperature,
    )


DEPARTMENTS = {
    "sales": "Sales",
    "technical": "Technical Support",
    "billing": "Billing",
    "account": "Account",
}

# Keywords that force a request through human approval.
HIGH_RISK_KEYWORDS = [
    "refund",
    "cancel",
    "cancellation",
    "close account",
    "account closure",
    "delete account",
    "compensation",
    "escalate",
    "escalation",
    "speak to manager",
    "talk to manager",
]

# RAG settings
KNOWLEDGE_BASE_DIR = os.path.join(os.path.dirname(__file__), "knowledge_base")
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
RETRIEVAL_K = 3

# Memory database location
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), "memory", "memory.db")
