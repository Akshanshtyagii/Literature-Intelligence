#!/usr/bin/env python3
"""
Test script to validate the complete Drug Discovery Literature Intelligence pipeline.
"""

import os
from dotenv import load_dotenv
from src.clients.pubmed_client import PubMedClient
from src.clients.biorxiv_client import BioRxivClient
from src.embedder import PaperEmbedder
from src.storage import PaperStorage

load_dotenv()


def test_pubmed_client():
    """Test PubMed client with a sample query."""
    print("\n" + "="*80)
    print("TESTING PUBMED CLIENT")
    print("="*80)

    email = os.getenv("PUBMED_EMAIL", "user@example.com")
    api_key = os.getenv("PUBMED_API_KEY")
    verify_ssl = os.getenv("VERIFY_SSL", "false").lower() == "true"

    client = PubMedClient(email=email, api_key=api_key, verify_ssl=verify_ssl)

    query = "EGFR inhibitor cancer"
    print(f"\nSearching PubMed for: '{query}'")
    print("Fetching up to 5 papers from the last 90 days...")

    papers = client.search(query=query, max_results=5, days_back=90)

    print(f"\nResults: Found {len(papers)} papers")

    if papers:
        print("\nFirst paper details:")
        paper = papers[0]
        print(f"  ID: {paper['paper_id']}")
        print(f"  Title: {paper['title']}")
        print(f"  Authors: {', '.join(paper['authors'][:3])}...")
        print(f"  Date: {paper['publication_date']}")
        print(f"  Source: {paper['source']}")
        print(f"  Keywords: {', '.join(paper['keywords'][:5])}...")
        print(f"  Abstract (first 200 chars): {paper['abstract'][:200]}...")

    return papers


def test_biorxiv_client():
    """Test bioRxiv client with a sample query."""
    print("\n" + "="*80)
    print("TESTING BIORXIV CLIENT")
    print("="*80)

    client = BioRxivClient()

    query = "CRISPR"
    print(f"\nSearching bioRxiv for: '{query}'")
    print("Fetching up to 5 papers from the last 90 days...")

    papers = client.search(query=query, max_results=5, days_back=90)

    print(f"\nResults: Found {len(papers)} papers")

    if papers:
        print("\nFirst paper details:")
        paper = papers[0]
        print(f"  DOI: {paper['paper_id']}")
        print(f"  Title: {paper['title']}")
        print(f"  Authors: {', '.join(paper['authors'][:3])}...")
        print(f"  Date: {paper['publication_date']}")
        print(f"  Source: {paper['source']}")
        print(f"  Abstract (first 200 chars): {paper['abstract'][:200]}...")

    return papers


def test_embedder(papers):
    """Test embedder with sample papers."""
    print("\n" + "="*80)
    print("TESTING EMBEDDER")
    print("="*80)

    if not papers:
        print("\nNo papers to embed. Skipping embedder test.")
        return None, None

    model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    embedder = PaperEmbedder(model_name=model_name)

    print(f"\nGenerating embeddings for {len(papers)} papers...")
    embeddings = embedder.embed_batch([p['abstract'] for p in papers])

    print(f"\nResults:")
    print(f"  Number of embeddings: {len(embeddings)}")
    print(f"  Embedding dimension: {len(embeddings[0]) if embeddings else 0}")

    if len(embeddings) >= 2:
        similarity = embedder.compute_similarity(embeddings[0], embeddings[1])
        print(f"  Similarity between first two papers: {similarity:.4f}")

    return embeddings, embedder


def test_storage(papers, embeddings, embedder):
    """Test storage with sample papers."""
    print("\n" + "="*80)
    print("TESTING STORAGE")
    print("="*80)

    if not papers or not embeddings:
        print("\nNo papers or embeddings to store. Skipping storage test.")
        return

    persist_dir = "./test_chroma_db"
    storage = PaperStorage(persist_directory=persist_dir)

    print(f"\nAdding {len(papers)} papers to database...")
    added_count = storage.add_papers(papers, embeddings)

    print(f"\nResults:")
    print(f"  Papers added: {added_count}")

    stats = storage.get_database_stats()
    print(f"  Total papers in DB: {stats['total_papers']}")
    print(f"  By source: {stats['by_source']}")

    print("\nTesting semantic search...")
    search_query = "cancer treatment"
    query_embedding = embedder.embed_text(search_query)

    results = storage.search_papers(query_embedding=query_embedding, n_results=3)

    print(f"\nSearch query: '{search_query}'")
    print(f"Found {len(results)} results:")

    for i, paper in enumerate(results):
        print(f"\n  {i+1}. {paper['title']}")
        print(f"     Similarity: {paper['similarity_score']:.4f}")
        print(f"     Source: {paper['source']}")

    print(f"\nCleaning up test database...")
    import shutil
    shutil.rmtree(persist_dir, ignore_errors=True)


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("DRUG DISCOVERY LITERATURE INTELLIGENCE - PIPELINE TEST")
    print("="*80)

    pubmed_papers = test_pubmed_client()

    biorxiv_papers = test_biorxiv_client()

    all_papers = (pubmed_papers or []) + (biorxiv_papers or [])

    embeddings, embedder = test_embedder(all_papers[:5])

    if all_papers and embeddings and embedder:
        test_storage(all_papers[:5], embeddings, embedder)

    print("\n" + "="*80)
    print("ALL TESTS COMPLETED")
    print("="*80)
    print("\nNext steps:")
    print("1. Configure your .env file with PUBMED_EMAIL and optionally PUBMED_API_KEY")
    print("2. Run the application: streamlit run app.py")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
