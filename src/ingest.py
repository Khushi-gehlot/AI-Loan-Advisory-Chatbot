"""Ingestion pipeline: documents -> chunks -> embeddings -> FAISS index.

This is the "R" setup step of RAG. Run it once (and re-run whenever you add
or change documents):

    python -m src.ingest

It reads every .pdf and .txt file in data/documents, splits them into
overlapping chunks, embeds each chunk locally, and saves a FAISS index to
the vectorstore/ folder.
"""

from __future__ import annotations

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from . import config


def load_documents():
    """Load every PDF and TXT file from the data directory."""
    if not config.DATA_DIR.exists():
        raise FileNotFoundError(
            f"Data folder not found: {config.DATA_DIR}\n"
            "Run:  python -m src.generate_sample_data"
        )

    docs = []
    files = sorted(config.DATA_DIR.glob("*.pdf")) + sorted(
        config.DATA_DIR.glob("*.txt")
    )
    if not files:
        raise FileNotFoundError(
            f"No .pdf or .txt files in {config.DATA_DIR}\n"
            "Run:  python -m src.generate_sample_data"
        )

    for path in files:
        if path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(path))
        else:
            loader = TextLoader(str(path), encoding="utf-8")

        for doc in loader.load():
            # Keep a clean, human-readable source name for citations later.
            doc.metadata["source"] = path.name
            docs.append(doc)

    print(f"Loaded {len(docs)} pages from {len(files)} file(s).")
    return docs


def split_documents(docs):
    """Split documents into overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks.")
    return chunks


def build_embeddings() -> HuggingFaceEmbeddings:
    """Local embedding model — normalised vectors so we can use cosine scores."""
    return HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )


def main() -> None:
    docs = load_documents()
    chunks = split_documents(docs)

    print(f"Embedding with '{config.EMBEDDING_MODEL}' (first run downloads it)...")
    embeddings = build_embeddings()

    vectorstore = FAISS.from_documents(chunks, embeddings)

    config.VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(
        str(config.VECTORSTORE_DIR), index_name=config.INDEX_NAME
    )
    print(f"Saved FAISS index to {config.VECTORSTORE_DIR}")
    print("Ingestion complete. You can now run the chatbot.")


if __name__ == "__main__":
    main()
