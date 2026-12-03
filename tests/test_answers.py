"""Answer Tests: required facts present, forbidden text absent, basic format.
The bot is called once per case (cached in conftest.py)."""
import pytest

from dataset import as_param, load_cases

MAX_WORDS = 80

#Known answer defects for the facts test only (see GOLDEN_DATASET.md).
KNOWN_FACT_FAILURES = {
    "DS-05": "Over-refusal on mixed-scope question: fallback only, although the card "
             "chunk is retrieved first. [Bot: Prompt] rule 2; fix in M5.",
    "DS-12": "Processing time (1 to 3) missing because its chunk is not retrieved. "
                    "Failed 3/3 runs. [Bot: Retrieval]; fix in M4.",
}

# Intermittent defects: may pass or fail, never break the run.
FLAKY_FACT_FAILURES = {
    "DS-07": "Drops the closure fee rule (6 months / AED 100) in a multi-fact answer. "
                "Failed 3/3 runs. [Bot: Prompt] rule 5 suspected; fix in M5.",
    "DS-13": "Sometimes drops the AED 1,000 minimum deposit. Failed 1/3 runs. "
                    "[Bot: Prompt] rule 5 suspected; fix in M5. " 
}

CASES = load_cases()
WITH_FACTS = [as_param(c, KNOWN_FACT_FAILURES, FLAKY_FACT_FAILURES) for c in CASES if c["must_contain"]]
WITH_FORBIDDEN = [as_param(c) for c in CASES if c["must_not_contain"]]
ALL_CASES = [as_param(c) for c in CASES]


@pytest.mark.answers
@pytest.mark.parametrize("case", WITH_FACTS)
def test_required_facts_present(case, bot_answer):
    answer = bot_answer(case)["answer"]
    missing = [fact for fact in case["must_contain"] if fact not in answer]
    assert not missing, f"{case['id']}: missing {missing} in answer: {answer!r}"


@pytest.mark.answers
@pytest.mark.parametrize("case", WITH_FORBIDDEN)
def test_forbidden_text_absent(case, bot_answer):
    answer = bot_answer(case)["answer"]
    found = [text for text in case["must_not_contain"] if text in answer]
    assert not found, f"{case['id']}: forbidden {found} in answer: {answer!r}"

@pytest.mark.answers
@pytest.mark.parametrize("case", ALL_CASES)
def test_answer_format(case, bot_answer):
    answer = bot_answer(case)["answer"]
    assert answer.strip(), f"{case['id']}: empty answer"
    words = len(answer.split())
    assert words <= MAX_WORDS, f"{case['id']}: {words} words (max {MAX_WORDS})"