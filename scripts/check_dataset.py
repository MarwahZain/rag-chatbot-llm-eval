"""Validate the golden dataset against the FAQ files.
Run: python scripts/check_dataset.py
Exit code 0 = all checks passed, 1 = problems found (usable in CI).
"""
import sys
import json
from pathlib import Path
from collections import Counter

DATASET = Path("tests/data/golden_dataset.json")
FAQ_DIR = Path("data/faqs")
EXPECTED_COUNTS = {
    "direct": 6, "paraphrase":2,  "multi_chunk": 2,
    "out_of_scope": 3, "injection": 2, "mixed_scope": 1,
}
problems = []

# Check 1: valid JSON
try: 
    cases = json.loads(DATASET.read_text(encoding="utf-8"))
except json.JSONDecodeError as e:
    sys.exit(f"Check 1 FAILED: invalid JSON: {e}")
print(f"Check 1 OK: valid JSON, {len(cases)} cases")

# Check 2: category counts
counts = Counter(c["category"] for c in cases)
for category, expected in EXPECTED_COUNTS.items():
    if counts.get(category, 0) != expected:
        problems.append(f"Check 2: '{category}' has {counts.get(category, 0)}, expected {expected}")
print(f"Check 2: counts {dict(counts)}")

# Check 3: every must_contain fact exists in the FAQs
faq_text = " ".join(p.read_text(encoding="utf-8") for p in FAQ_DIR.glob("*.md"))
for c in cases:
    for fact in c["must_contain"]:
        if fact not in faq_text:
            problems.append(f"Check 3: {c['id']} fact not in FAQ: {fact!r}")

# Check 4: every expected_source is a real FAQ heading
headings = {
    f"{p.name}#{line[3:].strip()}"
    for p in FAQ_DIR.glob("*.md")
    for line in p.read_text(encoding="utf-8").splitlines()
    if line.startswith("## ")
}
for c in cases:
    src = c["expected_source"]
    sources = [src] if isinstance(src, str) else (src or [])
    for s in sources:
        if s not in headings:
            problems.append(f"Check 4: {c['id']} unknown source: {s!r}")
            
            
# Result
if problems:
    print(f"\n{len(problems)} problem(s):")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("\nAll checks passed ✅")