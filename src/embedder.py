from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np


class PaperEmbedder:
    """Generate embeddings for scientific papers using biomedical BERT models."""

    def __init__(self, model_name: str = "pritamdeka/BioBERT-mnli-snli-scinli-scitail-mednli-stsb"):
        """
        Initialize the embedder with a biomedical language model.

        Args:
            model_name: Name of the sentence-transformers model to use.
                       Default is BioBERT fine-tuned for semantic similarity.
        """
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"Model loaded. Embedding dimension: {self.dimension}")

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text to embed (typically paper abstract)

        Returns:
            Embedding vector as list of floats
        """
        if not text or not text.strip():
            return [0.0] * self.dimension

        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Generate embeddings for multiple texts efficiently.

        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        cleaned_texts = [text if text and text.strip() else " " for text in texts]

        embeddings = self.model.encode(
            cleaned_texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 10
        )

        return embeddings.tolist()

    def embed_paper(self, paper: dict) -> List[float]:
        """
        Generate embedding for a paper using its title and abstract.

        Args:
            paper: Paper dictionary with 'title' and 'abstract' fields

        Returns:
            Embedding vector
        """
        title = paper.get('title', '')
        abstract = paper.get('abstract', '')

        combined_text = f"{title}. {abstract}"

        return self.embed_text(combined_text)

    def compute_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector

        Returns:
            Cosine similarity score between -1 and 1
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)

        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))
