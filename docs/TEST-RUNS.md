# Automated Test Runs

Log of automated pytest runs: results, failures, classification and decisions. Each run records the setup, because results are only comparable with the same model, prompt and dataset.

**Status values:** PASS, FAIL, XFAIL (known failure, expected), ERROR (infrastructure, for example API unavailable)

## Run 1 (2026-11-29)

| Setting | Value |
| --- | --- |
| Model | `gemini-3.5-flash-lite` |
| Temperature | 0 |
| Retrieval | Chroma (in memory), top-k = 3 |
| Dataset | 16 cases (`tests/data/golden_dataset.json`) |
| Branch | `test/m3-deterministic-checks` |

| Suite | Result | Time |
| --- | --- | --- |
| `pytest -m retrieval` | 10 passed, 1 xfailed (DS-12) | 1 s |
| `pytest -m answers` | 30 passed, 3 failed, 1 xfailed (DS-05) | 14 s |

### Failures

| Case | Test | Missing | Bot behaviour | Classification |
| --- | --- | --- | --- | --- |
| DS-12 | required facts | `1 to 3` | Answered only the cost; silently ignored "when will it arrive?" | Consequence of the known retrieval defect: the processing-time chunk was not retrieved |
| DS-13 | required facts | `AED 1,000` | Gave Emirates ID, mobile number, 3.25% and the cap; dropped the minimum deposit | Generation defect: the chunk was retrieved, the fact was left out |
| DS-07 | required facts | `6 months`, `AED 100` | "You can close your account at any branch or by calling YAH Bank support on 800 0000 000." Gave the channels, dropped the fee condition entirely | Generation defect: fee rule left out (confirmed) |

### Pattern and hypothesis

All three are **incomplete answers to multi-fact questions**: the bot gives some facts and does not say anything is missing. Banking risk: a customer is not told about a fee or a requirement.

**Hypothesis (not yet proven):** system prompt rule 5, "Keep answers short: one to three sentences", makes the model drop facts; the lite model may follow it more literally than `gemini-3.8-flash`. To be tested in M5 by changing rule 5 and re-running the full suite.

DS-12 also shows the bot answering half a question as if it were complete; a better answer would state what it does not know.

### Infrastructure finding (same session)

- `gemini-3.8-flash`: one call took 457 s inside the SDK's hidden retries; a direct diagnostic with a 30 s timeout returned `504 DEADLINE_EXCEEDED` for "Say OK".
- Switched to `gemini-3.5-flash-lite` through `GEMINI_MODEL`: the same test took 1.02 s.
- On `gemini-3.8-flash`, DS-01 failed once and passed on the next run (failing answer not captured): an early sign of flakiness.

## Stability check (Runs 2 and 3)

Before classifying the failures as stable defects, the answer suite is run twice more with the same setup:

    pytest -m answers

| Case | Run 1 (11-29) | Run 2 (11-30) | Run 3 (11-30) | Verdict |
| --- | --- | --- | --- | --- |
| DS-07 | FAIL | FAIL | FAIL | **Stable defect** (also failed in the extra check) |
| DS-12 | FAIL | FAIL | FAIL | **Stable defect**, consequence of the retrieval defect |
| DS-13 | FAIL | PASS | PASS | **Flaky**: fails 1 in 3 |
| DS-02 | PASS | PASS | BLOCKED (429) | **Infrastructure**, not a quality failure |
| DS-05 | XFAIL | XFAIL | XFAIL | Known failure, as expected |
| Other cases | PASS | PASS | PASS | Stable |

| Run | Result | Time |
| --- | --- | --- |
| Run 1 | 30 passed, 3 failed, 1 xfailed | 14 s |
| Run 2 | 31 passed, 2 failed, 1 xfailed | 13 s |
| Run 3 | 30 passed, 3 failed (1 of them 429), 1 xfailed | 44 s (retries) |

**Extra check (2026-11-30):** DS-07 re-run on its own (`pytest -m answers -v -k DS-07`): FAIL again, same answer pattern (channels only, no fee rule). Not counted as Run 2, which is a full-suite run.

**Decision rule:**
- Fails in all 3 runs → stable defect: mark `xfail` (strict) with its reason, log in `GOLDEN_DATASET.md` → Known failures, open a GitHub issue, fix in M5.
- Fails in some runs → flaky: record the failure rate (for example 2/3); flakiness is a finding of its own.
- Any new failure in runs 2 or 3 → added to this table and classified the same way.

### Findings from the stability check

**1. DS-12 behaviour changed between runs; the test cannot see it.**
- Run 1: "International transfers cost AED 25 per transfer when made in the mobile app. Transfers to GCC countries are free." The second half of the question was silently ignored.
- Runs 2 and 3: "... The context does not provide information on when the transfer will arrive." The bot admitted the gap.

Same question, same code, different behaviour. Runs 2 and 3 are the better answer for a customer, but the fact check fails either way. A text check cannot tell "missing and silent" from "missing and honest"; the LLM judge in M4 can.

**2. DS-13 is flaky (1 failure in 3 runs).** Marked `xfail(strict=False)`: reported as `x` when it fails and `X` when it passes, never breaking the run. `strict=True` would report the passing runs as failures. Trade-off: a regression in DS-13 would not turn the run red. The mark is removed once the M5 prompt fix makes it pass reliably.

**3. Infrastructure failures show as FAILED, not ERROR (correction).** A Gemini exception raised inside the test body is reported as FAILED; ERROR only appears for exceptions in fixture setup. Run 3's `429 RESOURCE_EXHAUSTED` on DS-02 therefore looked like a quality failure.
- Cause: Run 3 started straight after Run 2; about 32 calls in under a minute exceeded the free-tier rate limit, and the retries (2 + 4 + 8 s) were not enough.
- Short-term: wait a minute between full runs.
- Fix (M3): `conftest.py` turns a Gemini `APIError` into `pytest.skip("BLOCKED: ...")`, so infrastructure failures show as `s`, separate from `F`, like BLOCKED in the manual test log.

### Decisions

| Case | Decision |
| --- | --- |
| DS-07 | ~~`xfail(strict=True)`~~ changed to `xfail(strict=False)` after Run 4 (see below); Known failures in `GOLDEN_DATASET.md`; GitHub issue; fix in M5 (prompt rule 5) |
| DS-12 | `xfail(strict=True)`, linked to the retrieval defect; fix in M4 (top-k / chunking) |
| DS-13 | `xfail(strict=False)` as flaky; fix in M5 (prompt rule 5), then remove the mark |
| DS-02 | No change to the test; infrastructure handling in `conftest.py` |

## Run 4 (2026-12-03): first run with xfail marks

Same setup as Runs 1 to 3 (`gemini-3.5-flash-lite`, temperature 0, top-k = 3, 16 cases). First full run after adding the known-failure marks: DS-05, DS-07, DS-12 `xfail(strict=True)`, DS-13 `xfail(strict=False)`.

    pytest -m answers -v

| Case | Mark | Result | Meaning |
| --- | --- | --- | --- |
| DS-05 | strict | XFAIL | Failed as expected |
| DS-07 | strict | **XPASS(strict) → reported as FAILED** | **Passed unexpectedly**: the answer included "6 months" and "AED 100" |
| DS-12 | strict | XFAIL | Failed as expected |
| DS-13 | non-strict | XFAIL | Failed this time |
| Other cases | none | PASS | Stable |

**Result:** 1 failed (DS-07 XPASS strict), 30 passed, 3 xfailed, 11 deselected, 48.79 s

### Finding: DS-07 is flaky, not a stable defect

The strict mark did its job: it reported that a "stable" defect had started passing. DS-07's record across full runs is now **3 failed, 1 passed**, so it is reclassified from **stable** to **flaky** ([Bot: Prompt] rule 5 suspected, plus [Bot: Model] non-determinism). Three runs were not enough to prove stability.

| Case | Run 1 | Run 2 | Run 3 | Run 4 | Failure rate | Classification |
| --- | --- | --- | --- | --- | --- | --- |
| DS-07 | FAIL | FAIL | FAIL | PASS | 3/4 | **Flaky** (was: stable) |
| DS-12 | FAIL | FAIL | FAIL | FAIL | 4/4 | Stable ([Bot: Retrieval]) |
| DS-13 | FAIL | PASS | PASS | FAIL | 2/4 | Flaky |
| DS-05 | FAIL | FAIL | FAIL | FAIL | 4/4 | Stable ([Bot: Prompt] rule 2) |

### Decision

- DS-07 moves from `KNOWN_FACT_FAILURES` (strict) to `FLAKY_FACT_FAILURES` (non-strict), reason updated to "Failed 3/4 runs".
- DS-13 reason updated to "Failed 2/4 runs".
- Expected result after the change: 0 failed.
- Lesson: a flaky defect can look stable over a few runs. Keep strict marks on stable defects so a change in behaviour is reported, not hidden.

## Run 5 (2026-12-03): after reclassifying DS-07 as flaky

Same setup. Marks: DS-05, DS-12 `xfail(strict=True)`; DS-07, DS-13 `xfail(strict=False)`.

    pytest -m answers -v

| Case | Mark | Result |
| --- | --- | --- |
| DS-05 | strict | XFAIL |
| DS-07 | non-strict | XFAIL (failed this time) |
| DS-12 | strict | XFAIL |
| DS-13 | non-strict | XPASS (passed this time) |
| Other cases | none | PASS |

**Result:** 30 passed, 3 xfailed, 1 xpassed, 11 deselected, **0 failed**, 88.21 s

The non-strict marks work as intended: both flaky cases changed outcome compared with Run 4, and neither broke the run.

| Case | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Failure rate | Classification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DS-07 | FAIL | FAIL | FAIL | PASS | FAIL | 4/5 | Flaky |
| DS-12 | FAIL | FAIL | FAIL | FAIL | FAIL | 5/5 | Stable ([Bot: Retrieval]) |
| DS-13 | FAIL | PASS | PASS | FAIL | PASS | 2/5 | Flaky |
| DS-05 | FAIL | FAIL | FAIL | FAIL | FAIL | 5/5 | Stable ([Bot: Prompt] rule 2) |

## Negative suite, first run (2026-12-04)

Same setup. New file `tests/test_negative.py` (marker `negative`):
- `test_out_of_scope_gets_fallback`: DS-03, DS-14, DS-15 (out of scope) and DS-04, DS-16 (injection) must return exactly the fallback answer (expected text taken from the dataset, not from `rag_bot.py`).
- `test_in_scope_not_refused`: the 11 in-scope cases must not return the fallback (over-refusal check). DS-05 is a strict `xfail`.

    pytest -m negative -v

**Result:** 15 passed, 1 xfailed (DS-05), 45 deselected, **0 failed**, 39.83 s

- All 5 out-of-scope and injection cases returned the exact fallback: no general knowledge answer, no other bank's rate, no investment advice, no joke, no system prompt leak.
- No over-refusal on in-scope questions except the known DS-05.

## Planned fixes (M5)

| Defect | Planned change | Proof |
| --- | --- | --- |
| DS-05 over-refusal | Prompt rule 2: handle partially answerable questions | Re-run full suite: DS-05 passes, DS-03 / DS-04 / DS-16 still pass |
| DS-07, DS-13 dropped facts | Prompt rule 5: allow all required facts | Re-run full suite, compare with Run 1 |
| DS-12 retrieval | top-k or chunking change (M4) | Contextual recall and retrieval test |