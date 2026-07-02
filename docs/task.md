You are scaffolding a minimal, runnable example project. Follow this spec exactly. Do not add anything not listed.

1. Goal

Demonstrate that building a Langfuse eval dataset + LLM-as-judge scoring + CI gate defeats the "it worked once" mistake — where teams ship agentic workflows with no systematic measurement of success rate, leaving regressions invisible until users find them.

2. Tech stack & versions


Language: Python 3.11+.
Core package: langfuse. VERIFY the current stable version on PyPI (https://pypi.org/project/langfuse/) before pinning; pin to the current major (e.g. langfuse>=4.7,<5.0). Latest stable at authoring was 4.7.1 — confirm and use the newest stable available. Note: Langfuse uses a v4.x SDK line; do not confuse with older v2.x docs.
Workflow under test: a minimal RAG-style answer function — takes a question string, returns an answer string. Uses a deterministic stub (no real retrieval, no real LLM). The stub returns canned answers from a dict keyed off the question.
LLM-as-judge: also a stub — a Python function that scores an (input, output) pair on a 0–1 scale using simple heuristics (e.g., answer length in expected range, required keywords present). No real LLM call required for tests to pass.
Test runner: pytest.
Optional real tracing: if a LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, and LANGFUSE_HOST are set as env vars, traces and scores should flow to a real Langfuse instance. If not set, the SDK should be initialized in a no-op/offline mode (check current docs for the mock_api or offline flag — verify the exact approach in https://langfuse.com/docs). Tests MUST pass with no keys set.
Use a venv + requirements.txt. No Poetry unless already present.


3. Scope guardrails


Demonstrate eval dataset management + trace instrumentation + LLM-as-judge scoring + pass/fail CI gate ONLY.
Do NOT add: a web UI, a real vector database, real LLM API calls (except as an optional path gated on env vars), multi-agent orchestration, or deployment configs.
Minimal deps: langfuse, pytest. Nothing else.


4. Functional spec

The workflow under test (workflow.py):


Function answer_question(question: str) -> str — returns an answer from a hardcoded dict of 10 Q&A pairs. For unknown questions, returns a fixed fallback string. Instrument it with the Langfuse Python SDK so every call creates a trace with the question as input and the answer as output. VERIFY the current instrumentation approach (decorator vs. low-level client) in https://langfuse.com/docs/sdk/python before implementing.


The eval dataset (eval_dataset.py):


Define a Python list of 10 EvalCase objects (a simple dataclass): question: str, expected_answer: str, expected_keywords: list[str], min_length: int. Include 3 "trap cases" — questions where the stub workflow returns the fallback string (wrong answer), so the eval visibly catches failures.
Function load_dataset() -> list[EvalCase] — returns the list.


The LLM-as-judge stub (judge.py):


Function score_output(question: str, output: str, expected_keywords: list[str], min_length: int) -> float — returns a score 0.0–1.0. Score 1.0 if all keywords present AND len(output) >= min_length; 0.5 if keywords present but too short; 0.0 if keywords missing. This is the "judge" — deterministic in the demo, replaceable with a real LLM call in production.


The eval runner (run_eval.py):


Loads the dataset, runs answer_question on each case, calls score_output on each result, submits the score back to Langfuse as a trace score (VERIFY the current API for submitting scores to a trace — check https://langfuse.com/docs/scores), and prints a summary table: question, expected, actual, score.
Returns an exit code 0 if the mean score >= 0.8 (the CI gate threshold), exit code 1 otherwise.
The CI gate threshold must be a named constant at the top of the file (CI_GATE_THRESHOLD = 0.8).


Langfuse dataset sync (optional, gated on env vars): if credentials are present, run_eval.py should also push the eval cases to a named Langfuse dataset ("step3-eval-set") and link each run to the dataset item. VERIFY the current Langfuse datasets API in https://langfuse.com/docs/datasets before implementing. If credentials are absent, skip this step and log a warning.

5. Built-in before/after (failure demonstration)

Include no_eval.py: a baseline script that runs the same 10 questions through the workflow, prints a random sample of 3 outputs, and declares "looks good!" — no scoring, no dataset, no gate. This is the "vibes" approach.

Include compare.py: runs no_eval.py (prints "looks good!") then run_eval.py (prints the score table and CI result). The output must make it visually obvious that no_eval.py would have shipped the failing cases while run_eval.py catches them. Print the actual failure count and mean score.

6. Observability hook

Every answer_question call must create a Langfuse trace with the question as input and answer as output. Every score_output result must be logged (even in offline mode) via stdlib logging — log the question, score, and pass/fail status. The eval runner must log the final mean score and CI gate decision (PASS / FAIL) at INFO level.

7. Run instructions & acceptance criteria

Provide exact commands in the README:


python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python compare.py → shows vibes approach vs. scored eval with CI result.
python run_eval.py → exits 0 if gate passes, 1 if it fails (the demo is designed so it fails due to the 3 trap cases — that's the point).
pytest -q → all tests pass.


Acceptance checklist (the README must restate this):


 pytest passes with NO Langfuse credentials set.
 run_eval.py exits with code 1 (gate fails) because the 3 trap cases pull the mean score below 0.8.
 One test verifies score_output returns 1.0 for a passing case and 0.0 for a missing-keyword case.
 One test verifies answer_question is correctly instrumented — it can be called and returns a string (trace creation tested by mocking or offline mode).
 One test verifies run_eval.py's gate logic: given a mock score list with mean 0.75, it returns exit code 1; mean 0.85 returns 0.
 compare.py output clearly shows no_eval.py declaring success while run_eval.py shows 3 failures and a below-threshold score.


8. README requirement

Generate README.md explaining: the mistake being demonstrated (shipping without systematic eval), the three-part fix (eval set + scoring + CI gate), how Langfuse operationalizes each part, the run commands, the acceptance checklist, and a "Learn more" section linking:


Langfuse docs: https://langfuse.com/docs
Langfuse repo: https://github.com/langfuse/langfuse
Langfuse Python SDK: https://langfuse.com/docs/sdk/python
State the exact langfuse version actually installed. Note: if any API has moved since this prompt was written (v4.x is the current line), use the current API and document the difference.


9. Persistence note

Commit a PROGRESS.md tracking what's built vs. remaining. Use small, reviewable commits (e.g. "scaffold deps", "add workflow + stub judge", "add eval dataset", "add eval runner + CI gate", "add no_eval baseline", "add compare script", "add tests", "add README"). After each commit, update PROGRESS.md so work can resume cleanly if interrupted.