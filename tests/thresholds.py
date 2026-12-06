"""Pass marks for the DeepEval metrics (0 to 1). One place, each with its reason.
Starting values: calibrated once after the first full run (see TEST-RUNS.md).
Never lower a threshold just to make a failing case pass: mark it as a known failure instead.
"""

# Generation: is every claim in the answer supported by the retrieved context?
# Highest bar: an invented fee, rate or phone number is the most harmful defect for a bank.
FAITHFULNESS = 0.9

# Generation: does the answer address the question that was asked?
# Lower bar: short answers that add one extra helpful sentence should still pass.
ANSWER_RELEVANCY = 0.7

# Retrieval: did the retrieved chunks contain everything the expected answer needs?
# High bar: a missing chunk means a missing fact (DS-12), and generation cannot fix that.
CONTEXTUAL_RECALL = 0.8

# Retrieval: are the relevant chunks ranked above the irrelevant ones?
# Lower bar: with top-k = 3, one irrelevant chunk ranked first is noise, not a wrong answer.
CONTEXTUAL_PRECISION = 0.7