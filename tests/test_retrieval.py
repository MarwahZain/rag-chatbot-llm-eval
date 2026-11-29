"""Retrieval tests: is the expected FAQ chunk among the top-k results? Deterministic and free: no LLM calls. """
import pytest 

from dataset import expected_headings, load_cases
from rag_bot import retrieve

# Known retrieval defects: the test still runs, a failure is expected.
# strict=True: if one starts passing after a fix, the test fails, as a reminder to move it here.
KNOWN_RETRIEVAL_FAILURES = {
    "DS-12": "Multi-chunk: 'when will it arrive' does not retrieve the processing-time "
             "chunk within top-3; fee and limit chunks rank higher. Fix and measure in M4.",
}


def as_param(case):
    """Wrap a case for parameterize, marking known failures as xfail."""
    reason = KNOWN_RETRIEVAL_FAILURES.get(case["id"])
    marks = [pytest.mark.xfail(reason=reason, strict=True)] if reason else []
    return pytest.param(case, id=case["id"], marks=marks)


IN_SCOPE = [as_param(c) for c in load_cases() if c["expected_source"]]


def retrieved_headings(question):
    """headings of the chunks returned by the retriever (1st line of each chunk)."""
    return [chunk.splitlines()[0].strip() for chunk in retrieve(question)]


@pytest.mark.retrieval
@pytest.mark.parametrize("case", IN_SCOPE)
def test_expected_chunk_is_retrieved(case):
    found = retrieved_headings(case["question"])
    for heading in expected_headings(case):
        assert heading in found, (
            f"{case['id']}: expected chunk '{heading}' not in top-k {found}"
        )