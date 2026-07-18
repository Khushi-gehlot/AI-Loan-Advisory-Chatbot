"""The RAG orchestrator — the heart of the project.

Flow for every question:
    1. RETRIEVE  relevant chunks from the FAISS index
    2. GATE      refuse if nothing relevant was found (anti-hallucination)
    3. GENERATE  a grounded answer with the LLM, citing sources
    4. VALIDATE  (optional) check the answer is supported by the context

Both the CLI and the Streamlit app use this single class.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import config, prompts, validator
from .llm import get_llm
from .retriever import Retriever

REFUSAL = "I could not find this information in the provided loan documents."


@dataclass
class Source:
    name: str
    score: float
    snippet: str


@dataclass
class RAGResponse:
    answer: str
    sources: list[Source] = field(default_factory=list)
    confident: bool = True
    faithful: bool | None = None          # None = check was not run
    faithfulness_reason: str = ""


class LoanAdvisor:
    """Retrieval-Augmented loan Q&A."""

    def __init__(self) -> None:
        self.retriever = Retriever()
        self.llm = get_llm()

    @staticmethod
    def _format_context(scored_chunks) -> str:
        """Turn retrieved chunks into a numbered, source-tagged context block."""
        blocks = []
        for i, (doc, _score) in enumerate(scored_chunks, start=1):
            source = doc.metadata.get("source", "unknown")
            blocks.append(f"[{i}] (source: {source})\n{doc.page_content}")
        return "\n\n".join(blocks)

    @staticmethod
    def _to_sources(scored_chunks) -> list[Source]:
        sources = []
        for doc, score in scored_chunks:
            snippet = doc.page_content.strip().replace("\n", " ")
            if len(snippet) > 220:
                snippet = snippet[:220] + "..."
            sources.append(
                Source(
                    name=doc.metadata.get("source", "unknown"),
                    score=round(score, 3),
                    snippet=snippet,
                )
            )
        return sources

    def ask(self, question: str) -> RAGResponse:
        question = (question or "").strip()
        if not question:
            return RAGResponse(answer="Please enter a question.", confident=False)

        # 1. RETRIEVE
        scored_chunks = self.retriever.retrieve(question)

        # 2. GATE — if nothing is relevant, refuse instead of hallucinating.
        if not validator.is_confident(scored_chunks):
            return RAGResponse(
                answer=REFUSAL,
                sources=self._to_sources(scored_chunks),
                confident=False,
            )

        # 3. GENERATE
        context = self._format_context(scored_chunks)
        prompt = prompts.build_answer_prompt(question=question, context=context)
        answer = self.llm.complete(prompts.SYSTEM_PROMPT, prompt)

        response = RAGResponse(
            answer=answer,
            sources=self._to_sources(scored_chunks),
            confident=True,
        )

        # 4. VALIDATE (optional) — skip if the model already refused.
        if config.ENABLE_FAITHFULNESS_CHECK and REFUSAL.lower() not in answer.lower():
            result = validator.check_faithfulness(self.llm, answer, context)
            response.faithful = result.supported
            response.faithfulness_reason = result.reason

        return response
