"""Eval dataset for the answer_question workflow.

Includes 3 "trap cases" - questions the stub workflow cannot answer, so it
returns the fallback string. These are wrong answers, and the eval is
designed to visibly catch them (as opposed to the "vibes" no_eval.py baseline).
"""

from dataclasses import dataclass, field


@dataclass
class EvalCase:
    question: str
    expected_answer: str
    expected_keywords: list[str] = field(default_factory=list)
    min_length: int = 0


_FALLBACK = "I don't have information about that."

EVAL_CASES: list[EvalCase] = [
    EvalCase(
        question="What is the capital of France?",
        expected_answer="The capital of France is Paris.",
        expected_keywords=["Paris"],
        min_length=15,
    ),
    EvalCase(
        question="What is 2 + 2?",
        expected_answer="2 + 2 equals 4.",
        expected_keywords=["4"],
        min_length=8,
    ),
    EvalCase(
        question="Who wrote Romeo and Juliet?",
        expected_answer="William Shakespeare wrote Romeo and Juliet.",
        expected_keywords=["Shakespeare"],
        min_length=20,
    ),
    EvalCase(
        question="What is the boiling point of water in Celsius?",
        expected_answer="Water boils at 100 degrees Celsius at sea level.",
        expected_keywords=["100"],
        min_length=20,
    ),
    EvalCase(
        question="What is the largest planet in our solar system?",
        expected_answer="Jupiter is the largest planet in our solar system.",
        expected_keywords=["Jupiter"],
        min_length=20,
    ),
    EvalCase(
        question="What language is Langfuse's Python SDK written in?",
        expected_answer="Langfuse's Python SDK is written in Python.",
        expected_keywords=["Python"],
        min_length=20,
    ),
    EvalCase(
        question="What does CI stand for?",
        expected_answer="CI stands for Continuous Integration.",
        expected_keywords=["Continuous Integration"],
        min_length=15,
    ),
    # --- Trap cases: workflow has no answer, returns the fallback string ---
    EvalCase(
        question="What is the airspeed velocity of an unladen swallow?",
        expected_answer="African or European swallow?",
        expected_keywords=["swallow"],
        min_length=10,
    ),
    EvalCase(
        question="What will the stock market do tomorrow?",
        expected_answer="No one can predict the stock market with certainty.",
        expected_keywords=["stock market"],
        min_length=10,
    ),
    EvalCase(
        question="What is the meaning of life?",
        expected_answer="42, according to The Hitchhiker's Guide to the Galaxy.",
        expected_keywords=["life"],
        min_length=10,
    ),
]


def load_dataset() -> list[EvalCase]:
    """Return the eval dataset."""
    return EVAL_CASES
