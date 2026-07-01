"""Before/after demo: the "vibes" baseline vs. the scored eval + CI gate.

Runs no_eval.py first (declares "looks good!" with no scoring), then
run_eval.py (scores every case and enforces the CI gate). The output makes
it obvious that no_eval.py would have shipped the 3 trap-case failures that
run_eval.py catches.
"""

import sys

from langfuse import get_client

import no_eval
from run_eval import CI_GATE_THRESHOLD, compute_exit_code, evaluate, print_summary_table


def main() -> int:
    print("=" * 70)
    print("BASELINE: no_eval.py  (the 'vibes' approach - no scoring, no gate)")
    print("=" * 70)
    no_eval.main()

    print("\n" + "=" * 70)
    print("SCORED: run_eval.py  (eval dataset + LLM-as-judge + CI gate)")
    print("=" * 70)
    client = get_client()
    rows, scores = evaluate(client)
    print_summary_table(rows)

    mean_score = sum(scores) / len(scores) if scores else 0.0
    failure_count = sum(1 for score in scores if score < CI_GATE_THRESHOLD)
    exit_code = compute_exit_code(scores)
    decision = "PASS" if exit_code == 0 else "FAIL"

    print(f"\nMean score: {mean_score:.3f} (CI gate threshold: {CI_GATE_THRESHOLD})")
    print(f"Failing cases: {failure_count}/{len(scores)}")
    print(f"CI gate: {decision}")

    print("\n" + "=" * 70)
    print(
        "no_eval.py said 'looks good!' with no idea anything was wrong.\n"
        f"run_eval.py caught {failure_count} failing case(s) and a mean "
        f"score of {mean_score:.3f}, below the {CI_GATE_THRESHOLD} gate -> "
        f"CI gate {decision}."
    )
    print("=" * 70)

    client.flush()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
