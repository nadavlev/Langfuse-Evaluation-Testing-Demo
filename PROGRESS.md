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
- `run_eval.py`: `CI_GATE_THRESHOLD = 0.8` constant, `evaluate()` runs each
  case through `answer_question` inside a Langfuse span, scores it via
  `score_output`, and submits the score to the trace with
  `client.create_score(...)`. Optional dataset sync to `step3-eval-set` when
  credentials are present (skipped + warning logged otherwise).
  Verified: exits 1 with mean score 0.700 (3 trap-case failures pull it
  below 0.8), with no credentials set.
- `no_eval.py`: runs all 10 questions, spot-checks 3 random outputs, prints
  "looks good!" - no scoring, no gate.
- `compare.py`: runs `no_eval.main()` then `run_eval.evaluate(...)`, prints
  both, and calls out the failure count + mean score no_eval.py would have
  missed.

## Remaining
- tests (pytest)
- README.md
