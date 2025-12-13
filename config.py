"""
Configuration settings for the Drug Discovery Literature Intelligence tool.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", "user@example.com")
    PUBMED_API_KEY = os.getenv("PUBMED_API_KEY")

    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "pritamdeka/BioBERT-mnli-snli-scinli-scitail-mednli-stsb"
    )

    DEFAULT_MAX_RESULTS = 100
    DEFAULT_DAYS_BACK = 90

    RATE_LIMIT_DELAY_WITH_KEY = 0.34
    RATE_LIMIT_DELAY_WITHOUT_KEY = 0.34

    BIORXIV_RATE_LIMIT = 1.0

    BATCH_SIZE_EMBEDDING = 32
