# Progress

## Done
- Scaffolded deps: `requirements.txt` (langfuse>=4.12,<5.0, pytest), `.gitignore`.

## Remaining
- workflow.py (instrumented answer_question) + judge.py (score_output stub)
- eval_dataset.py (EvalCase dataclass, 10 cases incl. 3 traps)
- run_eval.py (CI gate + Langfuse score submission + optional dataset sync)
- no_eval.py (vibes baseline)
- compare.py (before/after demo)
- tests (pytest)
- README.md
