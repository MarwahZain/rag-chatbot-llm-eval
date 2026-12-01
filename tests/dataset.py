"""load the golden dataset for tests."""
import json
from pathlib import Path

DATASET_PATH = Path(__file__).parent / "data" / "golden_dataset.json"

def load_cases(*categories):
    """Return all cases, or only those in the given categories."""
    cases = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    if categories:
        cases = [c for c in cases if c["category"] in categories]
    return cases


def expected_headings(case):
    """Expected source(s) as FAQ headings, without the file name."""
    src = case["expected_source"]
    sources = [src] if isinstance(src, str) else (src or [])
    return [s.split("#", 1)[1] for s in sources]


def as_param(case, known_failures=None):
    """Wrap a case for parameterize, marking known failures as xfail."""
    import pytest
    
    reason = (known_failures or {}).get(case["id"])
    marks = [pytest.mark.xfail(reason=reason, strict=True)] if reason else []
    return pytest.param(case, id=case["id"], marks=marks)