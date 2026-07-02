# Langfuse Evaluation Testing Demo

## The mistake being demonstrated

Teams ship agentic/LLM workflows after checking that they "worked" on a
handful of examples - a quick vibe check, not a systematic measurement of
success rate. Nothing catches a regression until a user does. `no_eval.py`
in this repo is that mistake: it runs 10 questions through the workflow,
eyeballs 3 random outputs, and declares `looks good!`. It never notices that
3 of the 10 questions get a wrong (fallback) answer.

## The three-part fix

1. **Eval dataset** (`eval_dataset.py`) - a fixed, versioned set of
   question/expected-answer pairs, including "trap cases" specifically
   chosen to fail with the current workflow. A dataset turns "does it work"
   into "does it work on this the same list every time."
2. **LLM-as-judge scoring** (`judge.py`) - every output gets a score against
   the case's expectations, not a human glance. This demo uses a
   deterministic heuristic judge (keyword + length checks) so the tests are
   fast and reproducible; swap `score_output`'s body for a real LLM call in
   production without changing its signature or any caller.
3. **CI gate** (`run_eval.py`) - the mean score is compared against a named
   threshold constant (`CI_GATE_THRESHOLD`). Below it, the process exits
   with code 1 and CI fails the build. No human has to remember to check.

## How Langfuse operationalizes each part

- **Tracing**: `workflow.py`'s `answer_question` is instrumented with
  Langfuse's `@observe` decorator, so every call creates a trace with the
  question as input and the answer as output - visible in the Langfuse UI
  when real credentials are configured.
- **Scoring**: `run_eval.py` submits each case's judge score back to the
  matching trace via `client.create_score(...)`, so scores show up
  alongside the traces they graded.
- **Datasets**: if Langfuse credentials are present, `run_eval.py` also
  pushes the eval cases to a named Langfuse dataset (`step3-eval-set`) via
  `client.create_dataset` / `client.create_dataset_item`, so the same case
  list is versioned and reusable across runs. Without credentials, this
  step is skipped with a logged warning - it never blocks the eval.
- **Offline mode**: the Langfuse SDK does not require an explicit
  "offline"/"mock" flag. If `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY`
  aren't set, the client logs a warning, disables itself, and all tracing
  and scoring calls become no-ops - the workflow and eval run exactly the
  same either way. This was verified empirically against SDK 4.12.0 (see
  "SDK version" below).

## Tech stack

- Python 3.11+
- [`langfuse`](https://pypi.org/project/langfuse/) - pinned to
  `>=4.12,<5.0`. **Installed version: 4.12.0** (verified current stable on
  PyPI at the time this was built; the SDK line is v4.x, not the older
  v2.x API - method names like `get_client()`, `@observe`, and
  `create_score()` are v4-specific).
- `pytest` for the test suite.
- `python-dotenv`, to load `LANGFUSE_*` credentials from a local `.env` file
  if one exists.
- No other dependencies. No real LLM calls, no real retrieval, no web UI.

## Run instructions

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env  # optional - only needed for real Langfuse tracing, see below

python compare.py   # vibes approach vs. scored eval, side by side, with CI result
python run_eval.py  # exits 0 if the gate passes, 1 if it fails
pytest -q           # all tests pass
```

`run_eval.py` is designed to **fail** (exit code 1) out of the box: 7 of
the 10 eval cases pass with a perfect score, but the 3 trap cases return
the workflow's fallback answer, scoring 0.0. Mean score is 0.700, which is
below the `CI_GATE_THRESHOLD` of 0.8. That's the point - this is the
regression that `no_eval.py`'s vibe check would have missed and shipped.

### Optional: real Langfuse tracing

If `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST` are set
- as real environment variables, or loaded from a `.env` file - traces,
scores, and the eval dataset sync all flow to that real Langfuse instance.
If they're not set, everything above still runs and passes - the SDK just
no-ops instead of sending data.

#### Getting the API keys

1. Create a free account at [cloud.langfuse.com/auth/sign-up](https://cloud.langfuse.com/auth/sign-up)
   (or [self-host Langfuse](https://langfuse.com/self-hosting) instead of
   using the managed cloud).
2. Create a project (or use an existing one).
3. In the project, go to **Settings -> API Keys** and create a new API key
   pair. This gives you a **public key** (`pk-lf-...`) and a **secret key**
   (`sk-lf-...`) - the secret key is only shown once, so copy it
   immediately.
4. Note the region your project lives in - it determines `LANGFUSE_HOST`:
   - EU: `https://cloud.langfuse.com`
   - US: `https://us.cloud.langfuse.com`
   - Japan: `https://jp.cloud.langfuse.com`
   - HIPAA: `https://hipaa.cloud.langfuse.com`
   (Region is chosen when you create the account/project - check the URL
   you're logged in under if unsure.)

#### Loading the keys via `.env`

The repo ships an `.env.example` template. Copy it to `.env` and fill in
the three values from the steps above:

```bash
cp .env.example .env
```

Then edit `.env`:

```bash
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com   # match your region
```

`workflow.py` calls `load_dotenv()` on import (before any Langfuse code
runs), so every script (`run_eval.py`, `no_eval.py`, `compare.py`) and the
test suite picks up `.env` automatically - no extra flags needed:

```bash
python run_eval.py
```

`.env` is listed in `.gitignore` and is never committed - only
`.env.example` (with placeholder values) is checked in. Real exported
environment variables (`export LANGFUSE_PUBLIC_KEY=...`) still work too and
take precedence over `.env` if both are present.

## Acceptance checklist

- [x] `pytest` passes with **no** Langfuse credentials set.
- [x] `run_eval.py` exits with code **1** (gate fails) because the 3 trap
      cases pull the mean score (0.700) below 0.8.
- [x] A test verifies `score_output` returns `1.0` for a passing case and
      `0.0` for a missing-keyword case (`tests/test_judge.py`).
- [x] A test verifies `answer_question` is correctly instrumented - it can
      be called and returns a string, with trace creation exercised in
      offline mode (`tests/test_workflow.py`).
- [x] A test verifies `run_eval.py`'s gate logic: a mock score list with
      mean 0.75 returns exit code 1; mean 0.85 returns exit code 0
      (`tests/test_run_eval.py`).
- [x] `compare.py` output clearly shows `no_eval.py` declaring `looks
      good!` while `run_eval.py` shows 3 failures and a below-threshold
      mean score.

## Not included but could be added

This demo deliberately stays narrow (eval dataset + trace instrumentation +
LLM-as-judge scoring + a CI gate). Langfuse has a lot more surface area that
wasn't touched here:

- **Real LLM-as-judge / managed evaluators** - `judge.py` is a deterministic
  heuristic stub. Langfuse can run LLM-based evaluators (its own hosted
  ones, or a custom one calling out to a real model) automatically on
  incoming traces, instead of a separate eval script driving the scoring.
- **Prompt management** - versioned, centrally-managed prompts fetched at
  runtime via `client.get_prompt(...)`, with prompt-level tracing linkage.
  `workflow.py` hardcodes its answers directly, no prompts involved.
- **Sessions and users** - grouping multiple traces under a `session_id` /
  `user_id` to analyze multi-turn conversations or per-user behavior. Every
  trace here is a single, independent question/answer pair.
- **Cost and token usage tracking** - Langfuse aggregates `usage_details` /
  `cost_details` per trace and rolls them up into dashboards. There's
  nothing to track here since no real LLM calls are made.
- **Human annotation queues** - manual review/labeling of traces in the
  Langfuse UI, useful for building or auditing an eval set. This demo's
  dataset is hand-written instead.
- **Alerting** - notifying a channel (e.g. Slack) when scores or error
  rates cross a threshold, as a complement to (or instead of) a hard CI
  gate.
- **Dataset experiment runs** (`run_experiment` / dataset run linkage) -
  Langfuse can formally group a full eval pass as a named "run" against a
  dataset, with per-item pass/fail visible in the UI and easy run-over-run
  comparison. `run_eval.py` pushes dataset items and per-trace scores but
  doesn't use this run-grouping API.
- **Framework integrations** - drop-in instrumentation for LangChain,
  LlamaIndex, the OpenAI SDK, etc. `workflow.py` uses the plain `@observe`
  decorator since there's no framework in the loop.
- **Media/attachment tracking** - logging images, audio, or other binary
  attachments alongside a trace.
- **Multi-tenant access control** - project-level roles/permissions for
  teams sharing a Langfuse instance.

## Learn more

- [Langfuse docs](https://langfuse.com/docs)
- [Langfuse repo](https://github.com/langfuse/langfuse)
- [Langfuse Python SDK](https://langfuse.com/docs/sdk/python)
