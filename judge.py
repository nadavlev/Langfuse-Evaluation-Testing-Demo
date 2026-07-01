"""LLM-as-judge stub.

Deterministic heuristic scoring in this demo - swap score_output's body for a
real LLM call (e.g. Claude judging against a rubric) in production without
changing its signature or any caller.
"""

import logging

logger = logging.getLogger(__name__)


def score_output(
    question: str,
    output: str,
    expected_keywords: list[str],
    min_length: int,
) -> float:
    """Score an (question, output) pair on a 0.0-1.0 scale.

    1.0 - all expected keywords are present and output meets min_length.
    0.5 - all expected keywords are present but output is too short.
    0.0 - one or more expected keywords are missing.
    """
    keywords_present = all(
        keyword.lower() in output.lower() for keyword in expected_keywords
    )

    if not keywords_present:
        score = 0.0
    elif len(output) >= min_length:
        score = 1.0
    else:
        score = 0.5

    passed = score >= 0.8
    logger.info(
        "judge: question=%r score=%.1f status=%s",
        question,
        score,
        "PASS" if passed else "FAIL",
    )
    return score
