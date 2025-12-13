import os
import sys
import warnings
from io import StringIO
from contextlib import redirect_stderr

os.environ['ANONYMIZED_TELEMETRY'] = 'False'

warnings.filterwarnings('ignore', category=UserWarning)

stderr_backup = sys.stderr
sys.stderr = StringIO()

try:
    import chromadb
    from chromadb.config import Settings
finally:
    sys.stderr = stderr_backup

from typing import List, Dict, Any, Optional
from datetime import datetime
import json


class PaperStorage:
    """ChromaDB-based storage for scientific papers with semantic search."""

    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize ChromaDB storage.

        Args:
            persist_directory: Directory to persist the database
        """
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        self.papers_collection = self.client.get_or_create_collection(
            name="papers_collection",
            metadata={"description": "Embedded abstracts for semantic search"}
        )

        self.trends_collection = self.client.get_or_create_collection(
            name="trends_collection",
            metadata={"description": "Weekly aggregated summaries"}
        )

    def add_papers(self, papers: List[Dict[str, Any]], embeddings: List[List[float]]) -> int:
        """
        Add papers to the database.

        Args:
            papers: List of paper dictionaries
            embeddings: List of embedding vectors corresponding to papers

        Returns:
            Number of papers added
        """
        if not papers or not embeddings:
            return 0

        if len(papers) != len(embeddings):
            raise ValueError("Number of papers must match number of embeddings")

        existing_ids = self.get_all_paper_ids()
        new_papers = []
        new_embeddings = []
        new_ids = []
        new_metadata = []
        new_documents = []

        for paper, embedding in zip(papers, embeddings):
            paper_id = paper['paper_id']

            if paper_id in existing_ids:
                continue

            new_papers.append(paper)
            new_embeddings.append(embedding)
            new_ids.append(paper_id)

            metadata = {
                'title': paper.get('title', '')[:500],
                'publication_date': paper.get('publication_date', ''),
                'source': paper.get('source', ''),
                'query_tag': paper.get('query_tag', ''),
                'authors': json.dumps(paper.get('authors', [])),
                'keywords': json.dumps(paper.get('keywords', []))
            }
            new_metadata.append(metadata)

            document = f"{paper.get('title', '')}. {paper.get('abstract', '')}"
            new_documents.append(document)

        if new_ids:
            self.papers_collection.add(
                ids=new_ids,
                embeddings=new_embeddings,
                metadatas=new_metadata,
                documents=new_documents
            )

        return len(new_ids)

    def search_papers(
        self,
        query_embedding: List[float],
        n_results: int = 10,
        source_filter: Optional[str] = None,
        query_tag_filter: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Semantic search for papers using query embedding.

        Args:
            query_embedding: Embedding vector of the search query
            n_results: Number of results to return
            source_filter: Filter by source (pubmed or biorxiv)
            query_tag_filter: Filter by query tag
            date_from: Filter papers from this date (YYYY-MM-DD)
            date_to: Filter papers to this date (YYYY-MM-DD)

        Returns:
            List of matching papers with similarity scores
        """
        where_filter = {}

        if source_filter:
            where_filter['source'] = source_filter

        if query_tag_filter:
            where_filter['query_tag'] = query_tag_filter

        query_params = {
            'query_embeddings': [query_embedding],
            'n_results': n_results
        }

        if where_filter:
            query_params['where'] = where_filter

        results = self.papers_collection.query(**query_params)

        papers = []
        if results['ids'] and results['ids'][0]:
            for i, paper_id in enumerate(results['ids'][0]):
                metadata = results['metadatas'][0][i]
                document = results['documents'][0][i]
                distance = results['distances'][0][i]

                pub_date = metadata.get('publication_date', '')

                if date_from and pub_date < date_from:
                    continue
                if date_to and pub_date > date_to:
                    continue

                paper = {
                    'paper_id': paper_id,
                    'title': metadata.get('title', ''),
                    'abstract': document.split('. ', 1)[1] if '. ' in document else document,
                    'publication_date': pub_date,
                    'source': metadata.get('source', ''),
                    'query_tag': metadata.get('query_tag', ''),
                    'authors': json.loads(metadata.get('authors', '[]')),
                    'keywords': json.loads(metadata.get('keywords', '[]')),
                    'similarity_score': 1 - distance
                }
                papers.append(paper)

        return papers

    def get_all_paper_ids(self) -> set:
        """Get all paper IDs currently in the database."""
        try:
            result = self.papers_collection.get()
            return set(result['ids'])
        except Exception:
            return set()

    def get_papers_by_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get all papers within a date range.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            List of papers
        """
        results = self.papers_collection.get()

        papers = []
        if results['ids']:
            for i, paper_id in enumerate(results['ids']):
                metadata = results['metadatas'][i]
                pub_date = metadata.get('publication_date', '')

                if start_date <= pub_date <= end_date:
                    document = results['documents'][i]
                    paper = {
                        'paper_id': paper_id,
                        'title': metadata.get('title', ''),
                        'abstract': document.split('. ', 1)[1] if '. ' in document else document,
                        'publication_date': pub_date,
                        'source': metadata.get('source', ''),
                        'query_tag': metadata.get('query_tag', ''),
                        'authors': json.loads(metadata.get('authors', '[]')),
                        'keywords': json.loads(metadata.get('keywords', '[]'))
                    }
                    papers.append(paper)

        return papers

    def get_database_stats(self) -> Dict[str, Any]:
        """Get statistics about the database."""
        try:
            papers_count = self.papers_collection.count()

            result = self.papers_collection.get()

            sources = {}
            query_tags = {}

            for metadata in result.get('metadatas', []):
                source = metadata.get('source', 'unknown')
                sources[source] = sources.get(source, 0) + 1

                tag = metadata.get('query_tag', 'untagged')
                query_tags[tag] = query_tags.get(tag, 0) + 1

            return {
                'total_papers': papers_count,
                'by_source': sources,
                'by_query_tag': query_tags
            }
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {
                'total_papers': 0,
                'by_source': {},
                'by_query_tag': {}
            }

    def reset_database(self):
        """Reset the entire database. Use with caution."""
        self.client.reset()
        self.papers_collection = self.client.get_or_create_collection(name="papers_collection")
        self.trends_collection = self.client.get_or_create_collection(name="trends_collection")
