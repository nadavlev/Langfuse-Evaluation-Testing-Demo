"""Eval runner: runs the eval dataset, scores it, and enforces a CI gate.

Usage: python run_eval.py
Exit code 0 if the mean score >= CI_GATE_THRESHOLD, 1 otherwise.
"""

import logging
import os
import sys

from langfuse import get_client

from eval_dataset import EvalCase, load_dataset
from judge import score_output
from workflow import answer_question

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

CI_GATE_THRESHOLD = 0.8

DATASET_NAME = "step3-eval-set"

HAS_LANGFUSE_CREDENTIALS = bool(
    os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY")
)


def sync_dataset_to_langfuse(client, cases: list[EvalCase]) -> None:
    """Push eval cases to a named Langfuse dataset, if credentials are present."""
    if not HAS_LANGFUSE_CREDENTIALS:
        logger.warning(
            "No Langfuse credentials set - skipping dataset sync to %r", DATASET_NAME
        )
        return

    try:
        client.create_dataset(name=DATASET_NAME)
    except Exception as exc:  # dataset may already exist
        logger.info("Dataset %r sync note: %s", DATASET_NAME, exc)

    for case in cases:
        try:
            client.create_dataset_item(
                dataset_name=DATASET_NAME,
                input=case.question,
                expected_output=case.expected_answer,
            )
        except Exception as exc:
            logger.warning("Failed to sync dataset item %r: %s", case.question, exc)


def run_case(client, case: EvalCase) -> tuple[str, float]:
    """Run one eval case, score it, and submit the score back to Langfuse."""
    with client.start_as_current_observation(
        as_type="span", name="eval-case", input=case.question
    ) as span:
        actual_answer = answer_question(case.question)
        span.update(output=actual_answer)

        score = score_output(
            question=case.question,
            output=actual_answer,
            expected_keywords=case.expected_keywords,
            min_length=case.min_length,
        )

        trace_id = span.trace_id
        client.create_score(
            name="judge_score",
            value=score,
            trace_id=trace_id,
            data_type="NUMERIC",
            comment=f"expected_keywords={case.expected_keywords}",
        )

    return actual_answer, score


def compute_exit_code(scores: list[float]) -> int:
    """Return 0 if the mean of scores meets the CI gate threshold, else 1."""
    mean_score = sum(scores) / len(scores) if scores else 0.0
    return 0 if mean_score >= CI_GATE_THRESHOLD else 1


def print_summary_table(rows: list[tuple[str, str, str, float]]) -> None:
    print(f"{'Question':<55} {'Expected':<40} {'Actual':<40} {'Score'}")
    print("-" * 145)
    for question, expected, actual, score in rows:
        print(f"{question[:53]:<55} {expected[:38]:<40} {actual[:38]:<40} {score:.1f}")


def evaluate(client) -> tuple[list[tuple[str, str, str, float]], list[float]]:
    """Run every eval case, scoring and submitting each result to Langfuse.

    Returns (rows, scores) so callers (main(), compare.py) can report on the
    same run without re-executing the workflow.
    """
    cases = load_dataset()
    sync_dataset_to_langfuse(client, cases)

    rows: list[tuple[str, str, str, float]] = []
    scores: list[float] = []

    for case in cases:
        actual_answer, score = run_case(client, case)
        rows.append((case.question, case.expected_answer, actual_answer, score))
        scores.append(score)

    return rows, scores


def main() -> int:
    client = get_client()
    rows, scores = evaluate(client)

    print_summary_table(rows)

    mean_score = sum(scores) / len(scores) if scores else 0.0
    exit_code = compute_exit_code(scores)
    decision = "PASS" if exit_code == 0 else "FAIL"

    print(f"\nMean score: {mean_score:.3f} (CI gate threshold: {CI_GATE_THRESHOLD})")
    print(f"CI gate: {decision}")

    logger.info(
        "CI gate decision: %s (mean_score=%.3f, threshold=%.2f)",
        decision,
        mean_score,
        CI_GATE_THRESHOLD,
    )

    client.flush()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
