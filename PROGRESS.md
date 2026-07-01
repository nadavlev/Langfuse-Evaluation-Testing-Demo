# Progress

## Done
- Scaffolded deps: `requirements.txt` (langfuse>=4.12,<5.0, pytest), `.gitignore`.
- `workflow.py`: `answer_question`, instrumented with `@observe`. Verified
  empirically (SDK 4.12.0) that `@observe` and `get_client()` no-op cleanly
  with no Langfuse credentials set - no exceptions.
- `judge.py`: `score_output` heuristic stub (keywords + min_length).

## Remaining
- eval_dataset.py (EvalCase dataclass, 10 cases incl. 3 traps)
- run_eval.py (CI gate + Langfuse score submission + optional dataset sync)
- no_eval.py (vibes baseline)
- compare.py (before/after demo)
- tests (pytest)
- README.md
