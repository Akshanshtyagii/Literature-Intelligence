#!/usr/bin/env python3
"""
Utility script to reset the ChromaDB database.
Use this when changing embedding models or experiencing dimension mismatch errors.
"""

import os
import shutil
from dotenv import load_dotenv

load_dotenv()


def reset_database():
    """Delete and reset the ChromaDB database."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    if os.path.exists(persist_dir):
        print(f"Deleting database at: {persist_dir}")
        shutil.rmtree(persist_dir)
        print("Database deleted successfully!")
    else:
        print(f"No database found at: {persist_dir}")

    print("\nDatabase reset complete.")
    print("You can now run the application with a fresh database.")
    print("\nNote: All previously indexed papers will be lost.")


if __name__ == "__main__":
    print("="*80)
    print("RESET CHROMADB DATABASE")
    print("="*80)
    print("\nWARNING: This will delete all indexed papers!")

    response = input("\nAre you sure you want to continue? (yes/no): ")

    if response.lower() in ['yes', 'y']:
        reset_database()
    else:
        print("\nReset cancelled.")
