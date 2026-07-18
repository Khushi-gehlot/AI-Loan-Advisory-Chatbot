"""Central configuration.

Everything tunable lives here so the rest of the code stays clean.
Values are read from a .env file (see .env.example) with sensible defaults,
so the project still runs even if you don't create a .env.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a local .env file if present.
load_dotenv()

# --- Project paths --------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data" / "documents"      # where the loan PDFs live
VECTORSTORE_DIR = ROOT_DIR / "vectorstore"      # where the FAISS index is saved
INDEX_NAME = "loan_faiss_index"

# --- Chunking (RAG document splitting) ------------------------------------
CHUNK_SIZE = 800          # characters per chunk
CHUNK_OVERLAP = 150       # overlap keeps sentences from being cut awkwardly

# --- Embeddings (run LOCALLY -> data privacy) -----------------------------
# Small, fast, downloads once (~80 MB). No API key, no data leaves the machine.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# --- Retrieval ------------------------------------------------------------
TOP_K = 4                 # how many chunks to feed the LLM
# If the best chunk's relevance is below this, we treat the question as
# "not covered by the documents" and refuse to answer (anti-hallucination).
MIN_RELEVANCE = 0.30      # cosine relevance in [0, 1]; higher = stricter

# --- LLM backend ----------------------------------------------------------
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mistral_api").strip().lower()

# Mistral cloud API
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "").strip()
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest").strip()

# Ollama (local)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral").strip()
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()

# Generation settings — low temperature = more factual, less "creative".
TEMPERATURE = 0.1
MAX_TOKENS = 700

# --- Validation (Week 7: LLM Evaluation) ----------------------------------
# Run a second LLM call that checks whether the answer is supported by the
# retrieved context. Costs one extra call; turn off to save quota/time.
ENABLE_FAITHFULNESS_CHECK = True
