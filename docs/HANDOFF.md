# Handoff

**Status lives in `docs/RAG-EVAL-ROADMAP.md` and `docs/milestones/`.** This file only keeps background and key decisions; it is not updated per milestone.

Where the project stands and how to continue. Read this first in a new chat or Project, together with [`RAG-EVAL-ROADMAP.md`](RAG-EVAL-ROADMAP.md) and the guide for the current milestone in [`milestones/`](milestones/).

Last updated: 2026-12-02

## Project in one paragraph

A RAG chatbot for the fictional **YAH Bank** (Python, Chroma, Gemini) and the evaluation suite that tests it: a 16-case golden dataset, deterministic pytest checks, DeepEval LLM-judge metrics, security cases and a CI quality gate. Built as a portfolio project for AI Test Lead roles. Repo: `MarwahZain/rag-chatbot-llm-eval`.

## Status

| Milestone | Status |
| --- | --- |
| M0 Bootstrap | Done |
| M1 RAG chatbot | Done (PR #1) |
| M2 Golden dataset | Done (PR #2) |
| M3 Deterministic checks | Done (PR #3) |
| **M4 DeepEval metrics** | **In progress** on branch `test/m4-deepeval-metrics` |
| M5 to M8 | Not started |


## Known defects (to become GitHub issues)

| # | Defect | Cases | Type | Fix planned |
| --- | --- | --- | --- | --- |
| 1 | Retrieval misses the processing-time chunk in top-3 ("when will it arrive" vs "how long does it take") | DS-12 | Retrieval | M4: top-k or chunking, measured with contextual recall |
| 2 | Bot drops facts in multi-fact answers (fee rule, minimum deposit) | DS-07 (stable), DS-13 (flaky) | Generation | M5: prompt rule 5 ("one to three sentences") |
| 3 | Over-refusal on a mixed-scope question: fallback only, although the right chunk is retrieved first | DS-05 | Generation | M5: prompt rule 2 (partially answerable questions) |

Full evidence: `docs/TEST-RUNS.md`, `docs/MANUAL-TESTS.md`, `docs/GOLDEN_DATASET.md`.

## Key decisions

- **Model:** `gemini-3.5-flash-lite` (free tier). `gemini-2.5-flash` returned 404 (retired for new users); `gemini-3.8-flash` returned 504 timeouts under load (one test took 457 s vs 1 s on lite). The model is config (`GEMINI_MODEL`), not code.
- **Gemini client:** 60 s timeout, SDK retries off (`attempts=1`); `generate_with_retry()` retries 429/500/503/504 with visible backoff (2, 4, 8 s).
- **Retrieval:** in-memory Chroma, one chunk per `## ` FAQ question, top-k = 3.
- **Generation:** temperature 0; system prompt restricts answers to the context, with a fixed fallback answer.
- **Dataset:** 16 hand-written cases, 6 categories; `must_contain` holds facts, not phrases; validated by `scripts/check_dataset.py`.
- **Known failures:** marked `xfail` with a reason in the test file; `strict=True` for stable defects, `strict=False` for flaky ones.
- **Fictional names only:** YAH Bank, Sandline Bank, phone `800 0000 000`.
- **Run full suites at least a minute apart** to stay under the free-tier rate limit.

## How we work

- Explain the steps and the logic before implementing code changes.
- Before creating files, show what will be created (file, location, content); Marwa decides who creates it.
- Always give a PR summary (title + description) when there is work to commit or merge.
- Python is basic to intermediate: explain new syntax, with Java comparisons where useful. Notes go in `docs/PYTHON-NOTES.md`.
- One step at a time; wait for confirmation that a step works before moving on.
- Failures are logged and classified before anything is fixed.

## Environment reminders

- Activate the venv in every new terminal: `source .venv/bin/activate` (prompt shows `(.venv)`).
- Validate the dataset: `python scripts/check_dataset.py`
- Run tests: `pytest -m retrieval -v`, `pytest -m answers -v`; add `-s` to see retry messages, `-k DS-07` for one case.

## Background for the CV and interviews (M8)

15 years in test automation: about 3 in banking, 1 in fintech, 7 in telecom, 2 in e-commerce, the rest in logistics. The banking and fintech experience shaped the risk cases in the dataset.
