# Progress

## Done
- Scaffolded deps: `requirements.txt` (langfuse>=4.12,<5.0, pytest), `.gitignore`.
- `workflow.py`: `answer_question`, instrumented with `@observe`. Verified
  empirically (SDK 4.12.0) that `@observe` and `get_client()` no-op cleanly
  with no Langfuse credentials set - no exceptions.
- `judge.py`: `score_output` heuristic stub (keywords + min_length).
- `eval_dataset.py`: `EvalCase` dataclass + `load_dataset()`. 10 cases: 7
  answerable, 3 trap cases (workflow has no answer for them, so it returns
  the fallback string - designed to fail scoring).

## Remaining
- run_eval.py (CI gate + Langfuse score submission + optional dataset sync)
- no_eval.py (vibes baseline)
- compare.py (before/after demo)
- tests (pytest)
- README.md
