# 💰 AI Loan Advisory Chatbot

An AI-powered loan advisory agent that answers loan questions in natural
language with **accurate, source-backed** responses. It reads financial
documents (policy PDFs), retrieves the most relevant sections, and generates
clear answers about **eligibility, EMIs, and loan rules** — grounding every
answer in the actual documents so it doesn't make things up.

Built end-to-end using only the topics from the internship syllabus
(**Retrieval-Augmented Generation**), no exotic tech.

---

## ✨ Key features

| Feature | How it's done |
|---|---|
| Natural-language Q&A | RAG pipeline (retrieve → generate) |
| Source-backed answers | Every answer cites the document it came from |
| Won't hallucinate | Refuses when the docs don't cover a question |
| Answer validation | LLM faithfulness self-check (LLM Evaluation) |
| **Data privacy** | Embeddings run **locally**; documents never leave your machine |
| Two interfaces | Command line **and** a Streamlit web app |

## 🧱 Architecture

```
                ┌─────────────────────────────────────────────┐
   Loan PDFs ─► │ INGEST: load → chunk → embed (local) → FAISS │  (run once)
                └─────────────────────────────────────────────┘
                                     │
 User question ─► RETRIEVE top-k chunks ─► confidence gate
                                     │
                    (relevant?) ─────┴─────► GENERATE with Mistral
                                                     │
                                            VALIDATE (faithfulness)
                                                     │
                                        Answer + sources + check
```

**Tech stack** (all from the syllabus):
`LangChain` · `FAISS` · `HuggingFace embeddings (all-MiniLM-L6-v2)` ·
`Mistral (free API or local Ollama)` · `Streamlit`

## 🚀 Setup

### 1. Install dependencies

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure the LLM

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Then edit `.env`:

- **Free Mistral API (easiest):** set `LLM_PROVIDER=mistral_api` and paste a
  free key from <https://console.mistral.ai/> into `MISTRAL_API_KEY`.
- **Fully offline (best for the "privacy" requirement):** install
  [Ollama](https://ollama.com), run `ollama pull mistral`, and set
  `LLM_PROVIDER=ollama`.

### 3. Generate data and build the index

```bash
python -m src.generate_sample_data   # creates synthetic loan PDFs in data/documents
python -m src.ingest                 # builds the FAISS index (downloads embed model once)
```

> Want to use your own documents? Drop any `.pdf` or `.txt` files into
> `data/documents/` and re-run `python -m src.ingest`.

### 4. Run it

```bash
# Web app:
streamlit run app.py

# Command line (interactive):
python cli.py

# Command line (one question):
python cli.py "What is the eligibility for a home loan?"
```

## 💬 Example questions

- What is the eligibility for a home loan?
- How is EMI calculated?
- What is the maximum tenure for a personal loan?
- Are there foreclosure charges on a car loan?
- What credit score do I need?

## 📁 Project structure

```
├── app.py                       # Streamlit web app
├── cli.py                       # Command-line chat
├── requirements.txt
├── .env.example
├── data/documents/              # loan PDFs (generated or your own)
├── vectorstore/                 # saved FAISS index (built by ingest)
└── src/
    ├── config.py                # all settings
    ├── generate_sample_data.py  # make synthetic loan PDFs
    ├── ingest.py                # load → chunk → embed → FAISS
    ├── retriever.py             # fetch relevant chunks
    ├── llm.py                   # Mistral (API / Ollama) wrapper
    ├── prompts.py               # prompt templates
    ├── validator.py             # confidence gate + faithfulness check
    └── rag.py                   # orchestrates the whole flow
```

## 🎓 How this maps to the internship syllabus

- **Week 6 — RAG (LangChain), Prompt Engineering:** the core pipeline and prompts
- **Week 7 — Advanced RAG, LLM Evaluation:** retrieval gating + faithfulness check
- **Week 7 — LLM Internals:** using an instruction-tuned model (Mistral) for generation

## ⚠️ Disclaimers

- The documents in `data/documents/` are **synthetic and fictional**, created
  only for testing. "Sample Finance" is not a real company.
- This tool gives **general information from documents, not financial advice**.
