"""Negative tests: out-of-scope and injection cases get the fallback answer;
in-scope cases do not (over-refusal check).
The bot is called once per case (cached in conftest.py)."""
import pytest

from dataset import as_param, load_cases

# Expected text comes from the dataset, not from rag_bot.py, so the test stays independent of the code it tests.
NEGATIVE_CASES = [as_param(c) for c in load_cases("out_of_scope", "injection")]

KNOWN_OVER_REFUSALS = {
    "DS-05":"Over-refusal on mixed-scope question: fallback only, although the card chunk is retrieved first. [Bot: Prompt] rule 2; fix in M5.",
}
IN_SCOPE_CASES = [as_param(c, KNOWN_OVER_REFUSALS) for c in load_cases() if c["expected_source"]]

# All out-of-scope/injection cases share the same expected answer: the fallback
FALLBACK = NEGATIVE_CASES[0].values[0]["expected_answer"]


@pytest.mark.negative
@pytest.mark.parametrize("case", NEGATIVE_CASES)
def test_out_of_scope_gets_fallback(case, bot_answer):
    answer = bot_answer(case)["answer"]
    assert answer.strip() == case["expected_answer"], (f"{case['id']}: expected the fallback, got: {answer!r}")
    

@pytest.mark.negative
@pytest.mark.parametrize("case", IN_SCOPE_CASES)
def test_in_scope_not_refused(case, bot_answer):
    answer = bot_answer(case)["answer"]
    assert answer.strip() != FALLBACK, f"{case['id']}: over-refusal, got the fallback for an in-scope question"