"""
embedding_model.py
-----------------------------------------
Semantic Embedding Engine

Uses:
- Sentence Transformers
- Cosine Similarity

Author:
Atimad BEL CAID
"""

import os
import numpy as np

from typing import List, Tuple

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import (
    EMBEDDING_MODEL,
    EMBEDDINGS_FILE,
    TOP_K
)


class EmbeddingModel:
    """
    Sentence Transformer embedding engine.
    """

    def __init__(
        self,
        model_name: str = EMBEDDING_MODEL,
        cache_file: str = EMBEDDINGS_FILE
    ):

        self.model_name = model_name
        self.cache_file = cache_file
        self.embeddings = None

        print("=" * 60)
        print("Loading Sentence Transformer...")
        print(f"Model : {self.model_name}")

        try:
            self.model = SentenceTransformer(self.model_name)
            print("Model loaded successfully.")
        except Exception as e:
            raise RuntimeError(
                f"Unable to load SentenceTransformer model:\n{e}"
            )

        print("=" * 60)

    # =====================================================
    # Build Embeddings
    # =====================================================

    def build_embeddings(
        self,
        sentences: List[str]
    ) -> np.ndarray:

        if len(sentences) == 0:
            raise ValueError("No FAQ questions found.")

        print(f"\nEncoding {len(sentences)} FAQ questions...")

        self.embeddings = self.model.encode(
            sentences,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return self.embeddings

    # =====================================================
    # Encode Query
    # =====================================================

    def encode(self, sentence: str) -> np.ndarray:

        sentence = sentence.strip()

        if sentence == "":
            raise ValueError("Empty query.")

        embedding = self.model.encode(
            sentence,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding

    # =====================================================
    # Save Embeddings
    # =====================================================

    def save_embeddings(self):

        if self.embeddings is None:
            return

        np.save(
            self.cache_file,
            self.embeddings
        )

        print(f"\nEmbeddings saved -> {self.cache_file}")

    # =====================================================
    # Load Embeddings
    # =====================================================

    def load_embeddings(self) -> bool:

        if not os.path.exists(self.cache_file):
            return False

        self.embeddings = np.load(
            self.cache_file,
            allow_pickle=False
        )

        print(f"\nEmbeddings loaded from {self.cache_file}")

        return True

    # =====================================================
    # Search
    # =====================================================

    def search(
        self,
        query: str,
        top_k: int = TOP_K
    ) -> List[Tuple[int, float]]:

        if self.embeddings is None:
            raise RuntimeError(
                "Embeddings are not loaded."
            )

        query_embedding = self.encode(query)

        similarities = cosine_similarity(
            [query_embedding],
            self.embeddings
        )[0]

        indices = np.argsort(similarities)[::-1][:top_k]

        results = []

        for index in indices:
            results.append(
                (
                    int(index),
                    float(similarities[index])
                )
            )

        return results

    # =====================================================
    # Best Match
    # =====================================================

    def best_match(
        self,
        query: str
    ) -> Tuple[int, float]:

        return self.search(
            query,
            top_k=1
        )[0]

    # =====================================================
    # Similarity Scores
    # =====================================================

    def similarity_scores(
        self,
        query: str
    ) -> np.ndarray:

        query_embedding = self.encode(query)

        scores = cosine_similarity(
            [query_embedding],
            self.embeddings
        )[0]

        return scores

    # =====================================================
    # Embedding Dimension
    # =====================================================

    def embedding_dimension(self) -> int:

        if self.embeddings is None:
            return 0

        return self.embeddings.shape[1]

    # =====================================================
    # Number of Embeddings
    # =====================================================

    def __len__(self):

        if self.embeddings is None:
            return 0

        return len(self.embeddings)

    # =====================================================
    # Representation
    # =====================================================

    def __repr__(self):

        return (
            f"EmbeddingModel("
            f"model='{self.model_name}', "
            f"embeddings={len(self)})"
        )


# ==========================================================
# TEST
# ==========================================================

if __name__ == "__main__":

    questions = [
        "How do I open a bank account?",
        "How do I reset my password?",
        "How can I apply for a mortgage?",
        "How do I activate my debit card?",
        "How do I transfer money internationally?"
    ]

    engine = EmbeddingModel()

    engine.build_embeddings(questions)

    engine.save_embeddings()

    query = "I forgot my banking password."

    results = engine.search(
        query,
        top_k=3
    )

    print("\nQuery :", query)

    for index, score in results:
        print("-" * 50)
        print("Question :", questions[index])
        print("Similarity :", round(score, 4))