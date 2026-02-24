from typing import List, Dict, Any, Optional

from .config import get_settings
from src.clients.pubmed_client import PubMedClient
from src.clients.biorxiv_client import BioRxivClient
from src.embedder import PaperEmbedder
from src.storage import PaperStorage


class PipelineService:
    """Orchestrates the core literature intelligence pipeline for API usage."""

    def __init__(self) -> None:
        settings = get_settings()

        self.pubmed_client = PubMedClient(
            email=settings.pubmed_email,
            api_key=settings.pubmed_api_key,
            verify_ssl=settings.verify_ssl,
        )
        self.biorxiv_client = BioRxivClient()
        self.embedder = PaperEmbedder(model_name=settings.embedding_model)
        self.storage = PaperStorage(persist_directory=settings.chroma_persist_dir)

    # --- Indexing ---
    def fetch_and_index(
        self,
        query: str,
        sources: List[str],
        max_results: int,
        days_back: int,
    ) -> Dict[str, int]:
        all_papers: List[Dict[str, Any]] = []

        if "pubmed" in sources:
            pubmed_papers = self.pubmed_client.search(
                query=query, max_results=max_results, days_back=days_back
            )
            all_papers.extend(pubmed_papers)

        if "biorxiv" in sources:
            biorxiv_papers = self.biorxiv_client.search(
                query=query, max_results=max_results, days_back=days_back
            )
            all_papers.extend(biorxiv_papers)

        if not all_papers:
            return {"total_fetched": 0, "newly_added": 0, "already_existed": 0}

        abstracts = [
            f"{p.get('title', '')}. {p.get('abstract', '')}" for p in all_papers
        ]
        embeddings = self.embedder.embed_batch(abstracts)

        added_count = self.storage.add_papers(all_papers, embeddings)

        return {
            "total_fetched": len(all_papers),
            "newly_added": added_count,
            "already_existed": len(all_papers) - added_count,
        }

    # --- Search ---
    def semantic_search(
        self,
        query: str,
        n_results: int = 10,
        source_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        query_embedding = self.embedder.embed_text(query)
        source = source_filter.lower() if source_filter else None

        results = self.storage.search_papers(
            query_embedding=query_embedding,
            n_results=n_results,
            source_filter=source,
        )
        return results

    # --- Health / stats ---
    def database_stats(self) -> Dict[str, Any]:
        return self.storage.get_database_stats()

