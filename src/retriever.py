"""Load the saved FAISS index and fetch the most relevant chunks for a query.

This is the "R" (retrieval) at query time in RAG.
"""

from __future__ import annotations

from langchain_community.vectorstores import FAISS

from . import config
from .ingest import build_embeddings


class Retriever:
    """Thin wrapper around a saved FAISS index."""

    def __init__(self) -> None:
        index_file = config.VECTORSTORE_DIR / f"{config.INDEX_NAME}.faiss"
        if not index_file.exists():
            raise FileNotFoundError(
                f"No FAISS index found at {index_file}\n"
                "Build it first with:  python -m src.ingest"
            )

        embeddings = build_embeddings()
        # allow_dangerous_deserialization is safe here: WE created this index.
        self.store = FAISS.load_local(
            str(config.VECTORSTORE_DIR),
            embeddings,
            index_name=config.INDEX_NAME,
            allow_dangerous_deserialization=True,
        )

    def retrieve(self, query: str, k: int | None = None):
        """Return a list of (document, relevance_score) sorted best-first.

        relevance_score is in [0, 1] where higher means more relevant
        (cosine similarity, thanks to normalised embeddings).
        """
        k = k or config.TOP_K
        results = self.store.similarity_search_with_relevance_scores(query, k=k)
        # Guard against occasional tiny negative scores from float math.
        return [(doc, max(0.0, float(score))) for doc, score in results]
