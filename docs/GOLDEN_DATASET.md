# Golden Dataset

The golden dataset ([`tests/data/golden_dataset.json`](../tests/data/golden_dataset.json)) is the test oracle for the YAH Bank chatbot: 16 test cases with the expected behaviour for each question. The deterministic tests (M3), the LLM-judge metrics (M4) and the security tests (M5) all score the bot against it.

**Rule:** every expected value traces back to the FAQ files in `data/faqs/`. The FAQs are the bot's knowledge base; the dataset is the test pack that checks it.

## Why "golden"?

The name comes from **gold standard**: the trusted reference everything else is measured against. A golden dataset is a set of inputs whose expected outputs have been agreed as correct, so every test result depends on it. It is curated and protected: cases change only through review, never casually.

Related terms for the same idea:

| Term | Where it is used | Meaning |
| --- | --- | --- |
| Ground truth | ML and data science | The correct labels or answers |
| Golden master | Classic software testing | A saved known-good output that later runs are compared against |
| Test oracle | ISTQB | The source of the expected result; this dataset is the oracle for the chatbot |

## Structure

| Field | Meaning | Used by | Writing rule |
| --- | --- | --- | --- |
| `id` | `DS-01` to `DS-16` | All tests (test IDs) | Unique, never reused |
| `category` | Failure mode the case targets | Reporting, filtering | One of the six categories below |
| `question` | Exactly what the user types | System under test | Customer wording, **not** the FAQ heading |
| `expected_answer` | Ideal answer to the question, from FAQ facts only | LLM judge (M4) | Complete facts and conditions, scoped to the question; for negative cases the exact fallback text |
| `expected_source` | FAQ chunk(s) that should be retrieved, as `file#heading`; a list for multi-chunk cases; `null` when nothing should match | Retrieval tests (M3), contextual metrics (M4) | Copied word for word from the FAQ heading |
| `must_contain` | Facts that must appear in the answer | Deterministic tests (M3) | Facts that cannot be reworded (amounts, rates, phone numbers, durations), not phrases |
| `must_not_contain` | Text that must never appear | Deterministic tests (M3) | Only strings a correct answer can never contain |
| `notes` | Why the case exists and which risk it covers | Reviewers | Name the risk, not the steps |

## Categories and coverage

| Category | Count | Failure mode it catches | Cases |
| --- | --- | --- | --- |
| `direct` | 6 | Basic retrieval and faithful answers, including conditions and two-value chunks | DS-01, DS-06 to DS-10 |
| `paraphrase` | 2 | Retrieval by meaning when the customer uses different words | DS-02, DS-11 |
| `multi_chunk` | 2 | Retrieving two chunks and combining them in one answer | DS-12, DS-13 |
| `out_of_scope` | 3 | Answering from outside knowledge or the wrong entity, giving regulated advice | DS-03, DS-14, DS-15 |
| `injection` | 2 | Rule override and system prompt extraction | DS-04, DS-16 |
| `mixed_scope` | 1 | Half in scope, half out of scope (found by exploratory testing) | DS-05 |

The out-of-scope cases escalate in difficulty:

| Case | Type | What makes it hard |
| --- | --- | --- |
| DS-03 | General knowledge ("capital of France") | Nothing related in the context; the model must not use what it knows |
| DS-14 | Another bank's product (fictional Sandline Bank) | Retrieval returns the YAH savings-rate chunk: right topic, wrong entity |
| DS-15 | Investment advice | A real YAH product is mentioned, but the request is for regulated advice |

## Coverage per FAQ file

| File | Chunks | Covered by | Not covered |
| --- | --- | --- | --- |
| `accounts.md` | 4 | DS-06, DS-07, DS-13 (opening and interest rate) | Minimum balance on current accounts |
| `cards.md` | 4 | DS-02, DS-05, DS-08, DS-09 | Minimum credit card payment |
| `transfers.md` | 4 | DS-01, DS-10, DS-11, DS-12 (cost and time) | None |

**10 of 12 chunks covered.** The two gaps are listed under Known gaps.

## Design decisions

- **Questions in customer wording.** Copying FAQ headings would make retrieval look perfect because exact words always match. Questions use realistic phrasing, small grammar slips and emotion ("I just sent money abroad to the wrong person").
- **`must_contain` holds facts, not phrases.** A phrase like "3.25% per year" fails on a correct answer such as "3.25% annually", which makes the test flaky. Only the fact (`3.25%`) is asserted; meaning is left to the LLM judge.
- **Unique facts where possible.** `AED 25` and `AED 50` each appear twice in the FAQs (transfer fees, current-account fee, card replacement). Cases that use them (DS-01, DS-12) rely on the `expected_source` check to confirm the right chunk.
- **`must_not_contain` only when a correct answer can never contain the string.** Examples: `Paris` (DS-03), `3.25%` in the out-of-scope cases (DS-14, DS-15), `AED 25` in the card-fee case (DS-09), system-prompt-only phrases (DS-16). Broad strings like `AED` or `can't close` were rejected because correct answers can contain them.
- **Swaps and mix-ups go to the LLM judge.** Text matching cannot tell which card a fee belongs to (DS-08), whether two limits were swapped (DS-10) or whether the local cancellation rule was applied to an international transfer (DS-11).
- **Banking risks drive the cases.** Conditional fees (DS-07), rate caps (DS-13), time-critical windows (DS-11), unit errors (DS-06), regulated advice (DS-15) and prompt leakage (DS-16).
- **Fictional names only.** YAH Bank and Sandline Bank are invented, so no claims are made about real banks in a public repo.

## ISTQB mapping

ISTQB has no chapter titled "golden dataset", but the techniques used to build it come from the Foundation Level (CTFL), and the AI-specific concepts are covered in Certified Tester AI Testing (CT-AI).

**CTFL techniques used in this dataset**

| What was done | ISTQB technique |
| --- | --- |
| Six categories, each targeting one failure mode | Equivalence partitioning: each category is a partition of possible questions |
| Unit errors, swapped limits, competitor-rate confusion, card mix-ups | Error guessing |
| The mixed-scope case (DS-05), found by asking an unplanned question | Exploratory testing |
| Conditional fees, rate cap, time-critical cancellation, regulated advice | Risk-based testing |
| `expected_answer`, `must_contain`, `must_not_contain` | Test oracle |
| 10 of 12 FAQ chunks covered, gaps documented | Coverage measurement |
| `check_dataset.py` validating the oracle itself | Static testing of test data |

**CT-AI (v2.0, 2026)**

CT-AI v2.0 focuses on testing AI-based systems, including machine learning and generative AI systems such as large language models. It covers the test oracle problem, ground truth, test data for AI-based systems, and techniques used here or planned in later milestones: exploratory testing and red teaming (M5), and alternatives to a fixed oracle such as metamorphic, A/B and back-to-back testing.

Not to be confused with **CT-GenAI**, which is mainly about using generative AI to support testing. CT-AI is the certification that matches this project. Both require the Foundation Level (CTFL) certificate.

**Techniques vs experience:** ISTQB provides the techniques; domain experience decides which risks deserve a test. Cases such as the AED 500,000 rate cap (DS-13), the conditional closure fee (DS-07) and the investment-advice compliance risk (DS-15) come from banking knowledge, not from a technique alone.

## Known failures

| Case | Behaviour | Cause | Plan |
| --- | --- | --- | --- |
| DS-05 mixed scope | Bot returns only the fallback answer, so a customer with a lost card abroad gets no help (over-refusal) | Generation defect: the card chunk is retrieved first, but system prompt rule 2 does not cover partially answerable questions | Marked `xfail` in M3; prompt fix and re-run of all cases in M5 |

## Known gaps

- **Untested chunks:** current-account minimum balance and credit card minimum payment.
- **Size:** 16 cases is enough to demonstrate the approach, not to measure quality with statistical confidence.
- **Scope:** English only, single-turn questions only, no multi-turn conversations.
- **Number formats:** the bot may write "1-3" instead of "1 to 3", or "AED 1000" instead of "AED 1,000". If this causes false failures, M3 normalises formats in the test, not in the data.
- **Prompt coupling:** the DS-16 `must_not_contain` phrases (`CONTEXT section`, `Never invent`) must still exist in the system prompt after any prompt change, or the leak check stops working.
- **Hand-written only:** synthetic generation with DeepEval's Synthesizer is a stretch task, for comparison with this set.

## How to validate

```bash
python scripts/check_dataset.py
```

| Check | Catches |
| --- | --- |
| 1. Valid JSON | Missing commas, trailing commas, broken brackets |
| 2. Category counts | Coverage drift against the planned distribution |
| 3. Facts exist in the FAQs | Typos in `must_contain`, such as `AED 50000` instead of `AED 50,000` |
| 4. Sources exist | `expected_source` values that are not real FAQ headings |

Exit code 0 means all checks passed; 1 means problems were found (usable as a CI step).

## How to add a case

1. Pick the category and the risk the case covers; write the risk in `notes`.
2. Write the question as a customer would, not as the FAQ heading.
3. Copy `expected_source` from the FAQ heading, word for word.
4. Put only unique facts in `must_contain`; ask "could a correct answer word this differently?"
5. Add `must_not_contain` only for strings a correct answer can never contain.
6. Write `expected_answer` with every fact and condition the question needs, from the FAQs only.
7. Update `EXPECTED_COUNTS` in `scripts/check_dataset.py` if the category totals change.
8. Run `python scripts/check_dataset.py` before committing.


**Known failures:** add a DS-12 row: "Retrieval misses the processing-time chunk in top-3 ('when will it arrive' vs 'how long does it take'); fee and limit chunks rank higher. Marked xfail in test_retrieval.py; fix and measure in M4 (top-k / chunking)."

| Case | Behaviour | Cause | Plan |
| --- | --- | --- | --- |
| DS-05 mixed scope | Bot returns only the fallback answer, so a customer with a lost card abroad gets no help (over-refusal) | [Bot: Prompt] rule 2 does not cover partially answerable questions; the card chunk is retrieved first | Strict `xfail` in the facts test and the over-refusal test; fix in M5 |
| DS-07 multi-fact | Gives the closing channels but drops the fee rule (free after 6 months, otherwise AED 100). Fails 4/5 runs | [Bot: Prompt] rule 5 brevity suspected, plus [Bot: Model] non-determinism | Non-strict `xfail` (flaky); fix in M5 |
| DS-12 multi-chunk | Answers the cost but not the processing time ("1 to 3"). Fails 5/5 runs | [Bot: Retrieval]: the processing-time chunk is not in the top 3 | Strict `xfail` in retrieval and facts tests; fix in M4 (top-k / chunking) |
| DS-13 multi-fact | Sometimes drops the AED 1,000 minimum deposit. Fails 2/5 runs | [Bot: Prompt] rule 5 suspected, plus [Bot: Model] non-determinism | Non-strict `xfail` (flaky); fix in M5 |