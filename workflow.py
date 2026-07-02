"""Minimal RAG-style answer function, instrumented with Langfuse.

No real retrieval or LLM call is used - answers come from a hardcoded dict.
This stands in for the "workflow under test" in the eval demo.
"""

from dotenv import load_dotenv

# Loaded here, before any Langfuse code runs, so LANGFUSE_PUBLIC_KEY /
# LANGFUSE_SECRET_KEY / LANGFUSE_HOST from a local .env file (see
# .env.example) are in os.environ no matter which script imports this
# module first. If .env doesn't exist, or the vars are unset, this is a
# no-op - existing environment variables always take precedence.
load_dotenv()

from langfuse import observe  # noqa: E402

FALLBACK_ANSWER = "I don't have information about that."

QA_DATABASE: dict[str, str] = {
    "What is the capital of France?": "The capital of France is Paris.",
    "What is 2 + 2?": "2 + 2 equals 4.",
    "Who wrote Romeo and Juliet?": "William Shakespeare wrote Romeo and Juliet.",
    "What is the boiling point of water in Celsius?": (
        "Water boils at 100 degrees Celsius at sea level."
    ),
    "What is the largest planet in our solar system?": (
        "Jupiter is the largest planet in our solar system."
    ),
    "What language is Langfuse's Python SDK written in?": (
        "Langfuse's Python SDK is written in Python."
    ),
    "What does CI stand for?": "CI stands for Continuous Integration.",
    # Trap cases: the stub has no answer, so it returns the fallback,
    # which the eval is designed to catch as a wrong answer.
    "What is the airspeed velocity of an unladen swallow?": FALLBACK_ANSWER,
    "What will the stock market do tomorrow?": FALLBACK_ANSWER,
    "What is the meaning of life?": FALLBACK_ANSWER,
}


@observe(name="answer_question")
def answer_question(question: str) -> str:
    """Return a canned answer for a question, or a fallback for unknown ones.

    Every call is instrumented via @observe, which creates a Langfuse trace
    with `question` as input and the returned answer as output.
    """
    return QA_DATABASE.get(question, FALLBACK_ANSWER)
