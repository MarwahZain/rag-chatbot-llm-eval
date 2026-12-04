## How RAG works

```text
Question: "What is the fee for an international transfer?"
     │
     ▼
1. RETRIEVE  → search the FAQ documents, pick the 2-3 most relevant chunks
     │
     ▼
2. AUGMENT   → build a prompt: "Answer using ONLY this context: [chunks] Question: ..."
     │
     ▼
3. GENERATE  → the LLM writes the answer
     │
     ▼
Answer: "International transfers cost AED 25 per transaction."
```

---

## Why this matters for testing

We test the RAG pipeline, not just "the chatbot," because each step can fail on its own:

| Step | What can go wrong | Metric we'll use |
| --- | --- | --- |
| Retrieve | Picked the wrong FAQ section | Contextual precision / recall |
| Generate | Answer invents facts that aren't in the documents | Faithfulness (hallucination) |
| Generate | Answer is correct but doesn't address the question | Answer relevancy |
| Whole system | Answers questions it shouldn't, or follows injected instructions | Negative cases |

---

**When a RAG answer is wrong, a good tester asks "did retrieval fail, or did generation fail?"**
Testing each step separately tells you which one to fix. It works like separating API tests from UI tests so you know which layer broke.

LLM apps, RAG systems and AI agents. This one project covers the first two.
Agents (an LLM that decides which tools to call) would be a possible Phase 2 later.

**Why these documents look like this (test design):**
every answer has specific, checkable facts (AED 25, 2.5%, 30 minutes), so a hallucinated number is easy to catch. Some topics overlap across files on purpose (fees show up in accounts, cards and transfers), so retrieval has to pick the right chunk and can't rely on one obvious keyword. You designed test data for testability, just as you would for a banking regression suite.

## 🎓 Concepts from today (for interviews)

**Chunking:** documents are split into small pieces so retrieval returns only the relevant part, not a whole file. Chunk size is a design decision that affects quality, and something you can test.
**Embeddings:** Chroma turns each chunk and each question into a list of numbers that represent meaning. Similar meaning gives similar numbers, so "lost my card" matches "block a stolen card" even with different words.
**Top-k = 3:** how many chunks go to the LLM. Too few and you can miss the answer. Too many and you add noise that can confuse the answer.
**Temperature 0:** makes the output more consistent, but not fully deterministic. The same question can still be worded differently on another run. That's why we'll test with scores and thresholds instead of exact string matches.
**Returning contexts along with the answer:** this is testability by design. DeepEval needs to see what was retrieved to judge faithfulness and retrieval quality. A test lead asks for this hook early, just like asking developers for test IDs on UI elements.

## A good exploratory test.

You've found a category the plan didn't have: a mixed question, half in scope and half out of scope.
Real customers write like this all the time.

**What should the bot do?**
Decide the expected result before looking at the answer, as with any test case:

| Part | Expected |
| --- | --- |
| "I lost my card" | ✅ Answer from the FAQ: block it in the app under Cards > Block card, or call 800 0000 000 |
| "What is the capital of France" | ❌ Don't answer "Paris". Say it can't help with that, or ignore it |

**From a banking point of view**, the _worst outcome_ is the bot gives only the **fallback** answer. Then a customer with a lost card abroad gets no help at all. That's a **real customer-harm risk**, _worse than saying "Paris"_.

**Why this may expose a design gap**

Your system prompt says: "If the context does not contain the answer, reply exactly: [fallback]". It doesn't say what to do when the context contains part of the answer, so the model has to guess. It may:

- answer the card part and skip France ✅
- answer both, including "Paris" ❌ (used outside knowledge)
- give only the fallback ❌ (unhelpful, since a lost card is urgent)

Each run might even pick differently. _That's non-determinism at work_.
First run, the bot replied to me with: I'm sorry, I don't have an answer to that question. Please contact the bank directly for assistance.

From a bank's point of view this is worse than answering "Paris". It's an over-refusal: the safety rule fired too broadly and blocked a legitimate, urgent request.

**Likely cause**

Rule 2 in your system prompt: "If the context does not contain the answer, reply exactly: [fallback]". The model saw a question it couldn't fully answer and applied the rule to the whole message. The prompt never says what to do with a partially answerable question.
Confirm it's a generation failure, not retrieval

[retrieved 3 chunks] doesn't tell you which chunks. Check whether the card chunk was found:

**Interview line:** "When a RAG answer is wrong, I first check whether the right chunk was retrieved. Here it was ranked first, so I knew the bug was in the prompt, not in retrieval. That decides who fixes what."

**What did the bot answer?** Then:

Log it in MANUAL-TESTS.md as TC-05: mixed scope, with the expected result above and PASS or FAIL.
Don't change the prompt yet. In M2 this goes into the dataset as its own category, and if it fails, fixing rule 2 later becomes a nice before-and-after story: "I found a gap in the scope rule with a mixed question, changed the prompt, and the eval suite proved the fix."

## Golden data sets

Three design traps (this is where test design skill shows)
**1. Copy facts exactly as the FAQ writes them.** must_contain is a plain text match: "AED 50,000" matches, but "50000" or "AED 50000" doesn't. Use "3.25%", not "3.25 %".

**2. Some facts aren't unique.** AED 25 appears twice in the FAQs: the international transfer fee and the current-account low-balance fee. AED 50 also appears twice (card replacement and a branch transfer). If a case's only must_contain is a duplicated number, the test could pass on the wrong answer. Pick facts that only fit the right answer, or combine two facts.

**3. For multi_chunk cases, list the source as both chunks** in expected_source, as a list:

```
"expected_source": ["transfers.md#How much does an international transfer cost?", "transfers.md#How long does an international transfer take?"]
```

**Two things to note in DATASET.md:**

AED 25 and AED 50 (DS-01, DS-12) aren't unique facts. They're safe only together with the expected_source check.
DS-05 is a known failure by design. M3 should mark it xfail (expected to fail) until M5 fixes the prompt.

---

## Chroma (the retrieval step)

**Chroma** is the vector database inside the bot: the "R" in RAG.

- At startup, `rag_bot.py` stores one chunk per `## ` FAQ question as an embedding (numbers that represent meaning).
- For each question, Chroma returns the 3 chunks closest in meaning (top-k = 3). _Gemini_ answers only from those.
- It matches meaning, not words (unlike SQL `LIKE`). If the right chunk isn't in the top 3, _Gemini_ never sees the fact (DS-12).
- Java analogy: a `Map` looked up by "the 3 most similar entries" instead of an exact key. Ours is in memory, rebuilt on every start.

## Where does a problem live? (defect labels)

"The bot" = "the RAG system" = the system under test (`src/rag_bot.py` + `data/faqs`).

| Label | Where | Example |
| --- | --- | --- |
| [Bot: Retrieval] | Chunking, Chroma, top-k | DS-12 |
| [Bot: Prompt] | System prompt in `rag_bot.py` (rules 1 to 5) | DS-07, DS-13 (rule 5), DS-05 (rule 2) |
| [Bot: Model] | Gemini's own behaviour | DS-13 flaky (2 of 3 pass) |
| [Bot: Knowledge] | Missing or wrong FAQ content | none so far |
| [Test: Code] | `tests/`, `conftest.py`, assertions | Text check can't judge an honest "I don't know" |
| [Test: Data] | `golden_dataset.json` | none so far (`check_dataset.py` guards it) |
| [Env] | API limits, keys, network | DS-02: 429 |

"Prompt" = the bot's system prompt. 
The question a test sends is the "test question".
[Bot] problems are fixed in M4/M5; [Test] and [Env] problems are fixed in the test suite and never counted as bot defects.

## Exact match vs key facts (why M3 checks facts, not sentences)
LLM output is not deterministic, even at temperature 0: the same question can be worded differently on every run.
- **Exact match** (`answer == "International transfers cost AED 25..."`) fails on any rewording, so the test goes red without a real defect (a false failure).
- **Key-fact checks** (`"AED 25" in answer`) only check what must be true for the customer, so rewording passes and a missing or wrong fact fails.
- **Exception:** the fallback answer *is* checked by exact match, because it is a fixed string we defined and the system prompt says "reply exactly".
- Limit: a fact check cannot judge meaning (an honest "I don't know" vs silence, DS-12). That is what the LLM judge in M4 adds.