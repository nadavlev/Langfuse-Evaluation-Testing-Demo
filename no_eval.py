"""The "vibes" baseline: runs the workflow, eyeballs a few outputs, ships it.

No scoring, no dataset, no CI gate - this is the mistake run_eval.py exists
to catch.
"""

import random

from eval_dataset import load_dataset
from workflow import answer_question


def main() -> None:
    cases = load_dataset()
    answers = [answer_question(case.question) for case in cases]

    print("Ran", len(cases), "questions through the workflow.")
    print("Spot-checking a random sample of 3 outputs:\n")

    for case, answer in random.sample(list(zip(cases, answers)), 3):
        print(f"Q: {case.question}")
        print(f"A: {answer}\n")

    print("looks good!")


if __name__ == "__main__":
    main()
