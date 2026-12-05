"""Every open bot defect in one place (see GOLDEN_DATASET.md -> Known failures).
strict = stable defect: an unexpected pass turns the run red, so a fix is noticed.
flaky = intermittent: pass or fail never breaks the run.
Remove an entry when its fix is merged and the GitHub issue is closed.
"""

# test_retrieval.py: expected chunk not in the top 3
RETRIEVAL = {
    "DS-12": "Multi-chunk: 'when will it arrive' does not retrieve the processing-time chunk within top-3; fee and limit chunks rank higher. Failed 5/5 runs. [Bot: Retrieval]; fix in M4 (issue #5)",
}

# test_answers.py: required facts missing (stable)
FACTS = {
    "DS-05": "Over-refusal on mixed-scope question: fallback only, although the card chunk "
             "is retrieved first. Failed 5/5 runs. [Bot: Prompt] rule 2; fix in M5 (issue #7).",
    "DS-12": "Processing time ('1 to 3') missing because its chunk is not retrieved. "
             "Failed 5/5 runs. [Bot: Retrieval]; fix in M4 (issue #5).",
}

# test_answers.py: required facts missing (intermittent)
FACTS_FLAKY = {
    "DS-07": "Drops the closure fee rule (6 months / AED 100) in a multi-fact answer. "
             "Failed 4/5 runs. [Bot: Prompt] rule 5 suspected; fix in M5 (issue #6).",
    "DS-13": "Sometimes drops the AED 1,000 minimum deposit. Failed 2/5 runs. "
             "[Bot: Prompt] rule 5 suspected; fix in M5 (issue #6).",
}

# test_negative.py: in-scope question answered with the fallback
OVER_REFUSAL = {
    "DS-05": FACTS["DS-05"],
}