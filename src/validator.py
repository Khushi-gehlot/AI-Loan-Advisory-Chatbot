"""Output validation (Week 7: LLM Evaluation).

Two lightweight checks keep the assistant honest:

1. Retrieval-confidence gate (cheap, no LLM call): if the best retrieved chunk
   is not relevant enough, the question probably isn't covered by the docs.
2. Faithfulness check (optional, one LLM call): ask the model whether the
   generated answer is actually supported by the retrieved context.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import config, prompts


@dataclass
class FaithfulnessResult:
    supported: bool
    reason: str


def is_confident(scored_chunks) -> bool:
    """True if at least one retrieved chunk clears the relevance threshold."""
    if not scored_chunks:
        return False
    best_score = max(score for _, score in scored_chunks)
    return best_score >= config.MIN_RELEVANCE


def check_faithfulness(llm, answer: str, context: str) -> FaithfulnessResult:
    """Ask the LLM whether the answer is grounded in the context."""
    prompt = prompts.build_faithfulness_prompt(answer=answer, context=context)
    raw = llm.complete(prompts.FAITHFULNESS_SYSTEM, prompt)

    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    verdict = lines[0].upper() if lines else ""
    reason = lines[1] if len(lines) > 1 else raw.strip()

    supported = verdict.startswith("SUPPORTED")
    return FaithfulnessResult(supported=supported, reason=reason)
