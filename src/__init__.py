"""AI Loan Advisory Chatbot — a RAG system built on the internship syllabus.

Package modules:
    config      -> central settings (read from .env)
    generate_sample_data -> create synthetic loan policy PDFs
    ingest      -> load + chunk + embed documents into a FAISS index
    retriever   -> load the FAISS index and fetch relevant chunks
    llm         -> Mistral wrapper (cloud API or local Ollama)
    prompts     -> prompt templates (Week 6: Prompt Engineering)
    validator   -> grounding / faithfulness checks (Week 7: LLM Evaluation)
    rag         -> ties it all together: retrieve -> generate -> validate
"""
