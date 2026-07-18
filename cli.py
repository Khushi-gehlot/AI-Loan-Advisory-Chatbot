"""Command-line interface for the Loan Advisory Chatbot.

Usage:
    python cli.py                 # interactive chat loop
    python cli.py "What is the max home loan tenure?"   # one-shot question
"""

from __future__ import annotations

import sys

from src.llm import LLMError
from src.rag import LoanAdvisor


def _ask_and_print(advisor, question: str) -> None:
    """Ask a question and print the result, showing LLM errors cleanly."""
    try:
        _print_response(advisor.ask(question))
    except LLMError as exc:
        print(f"\n[!] {exc}\n")


def _print_response(resp) -> None:
    print("\n" + "-" * 70)
    print(resp.answer)
    print("-" * 70)

    if resp.sources:
        print("Sources:")
        for s in resp.sources:
            print(f"  - {s.name}  (relevance {s.score})")

    if resp.faithful is not None:
        status = "PASSED" if resp.faithful else "WARNING: not fully supported"
        print(f"Faithfulness check: {status}")
        if not resp.faithful and resp.faithfulness_reason:
            print(f"  reason: {resp.faithfulness_reason}")
    print()


def main() -> None:
    print("Loading Loan Advisor (first run downloads the embedding model)...")
    advisor = LoanAdvisor()

    # One-shot mode: question passed as a command-line argument.
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        _ask_and_print(advisor, question)
        return

    # Interactive mode.
    print("\nLoan Advisory Chatbot — ask a loan question ('quit' to exit).\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if question.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break
        if not question:
            continue

        _ask_and_print(advisor, question)


if __name__ == "__main__":
    main()
