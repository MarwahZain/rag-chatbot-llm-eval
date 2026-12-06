# Python Notes

My Python questions while building this project, with answers and Java comparisons. Add a new section whenever something is unclear.

## Running Python: which terminal?

| Prompt shows | It is | Use it for |
| --- | --- | --- |
| `(.venv) marwah...%` | zsh, the shell | `python ...`, `git ...`, `pip ...` |
| `>>>` | Python REPL | Trying Python lines one by one; `exit()` to leave |
| `You:` | The chatbot | Questions for the bot; `exit` to leave |

- `python -c "..."` is a shell command: run it in zsh, not in the REPL.
- `zsh: command not found: python` means the venv is not active: `source .venv/bin/activate`.
- Try things in the REPL: type `python`, then one line at a time.

## Dictionaries (Java `Map`)

```python
EXPECTED_COUNTS = {"direct": 6, "paraphrase": 2}
EXPECTED_COUNTS["direct"]          # 6
EXPECTED_COUNTS.get("other", 0)    # 0 if the key is missing
```

Java: `Map<String, Integer> m = Map.of("direct", 6, "paraphrase", 2);`

## Small syntax with Java equivalents

| Python | Meaning | Java |
| --- | --- | --- |
| `f"{p.name}#{heading}"` | f-string formatting | `p.getName() + "#" + heading` |
| `line[3:]` | slice from index 3 to the end | `line.substring(3)` |
| `line.strip()` | remove spaces at both ends | `line.trim()` |
| `isinstance(src, str)` | type check | `src instanceof String` |
| `None` | no value | `null` |
| `a if cond else b` | conditional expression | `cond ? a : b` |
| `Counter(items)` | count occurrences | loop with `map.merge(k, 1, Integer::sum)` |

## Indentation: when it matters

- Indentation defines blocks only for statements ending with a colon: `for`, `if`, `def`, `while`, `try`.
- Inside brackets `{ }`, `[ ]`, `( )` Python ignores line breaks and indentation. Lines are split only for readability.
- Code after `return` inside a function never runs (my M1 `NameError` bug).

## Comprehensions

A comprehension builds a list `[ ]`, set `{ }` or dict `{k: v}` in one expression. No colons, so no indentation rules.

**Read it in this order:** what to collect → loops in order → filter.

```python
headings = {
    f"{p.name}#{line[3:].strip()}"                          # 1. WHAT to collect
    for p in FAQ_DIR.glob("*.md")                           # 2. outer loop: each file
    for line in p.read_text(encoding="utf-8").splitlines()  # 3. inner loop: each line
    if line.startswith("## ")                               # 4. filter: headings only
}
```

Same thing as plain loops:

```python
headings = set()
for p in FAQ_DIR.glob("*.md"):
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            headings.add(f"{p.name}#{line[3:].strip()}")
```

### Several conditions

Each extra `if` line means AND:

```python
    if line.startswith("## ")
    if "fee" in line.lower()
```

### Long conditions

Wrap in parentheses and break at `and` / `or`; always use parentheses when mixing them:

```python
    if (
        line.startswith("## ")
        and ("fee" in line.lower() or "cost" in line.lower())
    )
```

### Filter vs choosing a value

| Goal | Where the `if` goes | Example |
| --- | --- | --- |
| Keep or drop items | At the end, no `else` | `[c for c in cases if c["category"] == "direct"]` |
| Choose a value for every item | At the start, with `else` | `["IN" if c["expected_source"] else "OUT" for c in cases]` |

### When not to use one

More than two `for`s or `if`s, or I have to read it twice: use a normal loop.

## Breaking long lines anywhere

Wrap the expression in parentheses, then break freely:

```python
total_fee = (
    transfer_fee
    + replacement_fee
)
```

Avoid the backslash `\` at the end of a line: it breaks easily.

## Reading errors

- Read a traceback from the bottom up: the last line is the real error.
- Restart the program after saving, or traceback line numbers will not match the code.


---
``pythonpath = src tests`` lets tests write ``from rag_bot import retrieve`` without the ``sys.path`` trick we used in the terminal.

``markers`` registers the tags, so you can run groups: ``pytest -m retrieval``. They work like Playwright's ``@smoke``/ ``@regression`` tags.

```
python -c "
import os, time
from dotenv import load_dotenv
load_dotenv()
from google import genai
from google.genai import types

client = genai.Client(http_options=types.HttpOptions(
    timeout=30000,                                       # give up after 30 seconds
    retry_options=types.HttpRetryOptions(attempts=1),    # no hidden retries
))
start = time.time()
try:
    r = client.models.generate_content(model=os.environ['GEMINI_MODEL'], contents='Say OK')
    print('OK:', r.text, '|', round(time.time() - start, 1), 's')
except Exception as e:
    print('ERROR after', round(time.time() - start, 1), 's:', e)
"
```

**What it does:** it makes one tiny call ("Say OK") with a timeout and without the library's automatic retries, so nothing is hidden. It doesn't touch your bot or your tests.

---
```
python -c "
from dotenv import load_dotenv; load_dotenv()
from google import genai
client = genai.Client()          # keep a reference: an unnamed client gets closed mid-loop
for m in client.models.list():
    if 'flash' in m.name: print(m.name)
"
```

## pytest essentials

| Command / concept | Meaning |
| --- | --- |
| `pytest -m retrieval` | Run only tests with that marker (like Playwright tags) |
| `pytest -k DS-01` | Run only tests whose name contains `DS-01` |
| `pytest -v` | Verbose: one line per test |
| `pytest -s` | Show `print()` output (pytest hides it by default) |
| `pytest -x` | Stop at the first failure and show its details |
| `[ 2%]` | Progress: share of selected tests finished (1 of 34 ≈ 2%) |
| `F` / `E` | F = assertion failed (quality); E = exception, for example the API was down (infrastructure) |
| `x` / `XFAIL` | Known failure, expected and reported, does not break the run |
| `XPASS(strict)` | A known failure started passing: remove it from the known-failures list |

- **Parametrize** creates one test per data item, like a TestNG `@DataProvider`. Give each item an ID with `pytest.param(case, id=case["id"])`.
- If test names show `case0`, `case1` instead of IDs, the `pytest.param(..., id=...)` wrapper is not being applied: check where the list is built.
- **Fixtures** in `tests/conftest.py` are available to every test without importing; list the fixture name as a test argument and pytest injects it.
- `scope="session"`: the fixture is created once per run (like `@BeforeSuite`). Used to cache one bot answer per case.
- `pytest.ini` keys must be spelled exactly (`testpaths`, not `testpath`); an unknown key is ignored with only a warning.

## Debugging lessons

- **Every item fails the same way → the bug is in shared setup**, not in the items. 18 identical "fact not in FAQ" failures came from one `glob(".md")` that matched no files (needs `"*.md"`).
- **Keep objects you need alive in a variable.** `genai.Client().models.list()` failed with "client has been closed": the unnamed client was cleaned up while the lazy list was still loading pages.
- **A test that hangs is often an API call without a timeout.** The SDK's hidden retries made one call take 7 minutes; a diagnostic with `timeout` and `attempts=1` showed the real error (504) in 30 seconds.
- **Override an environment variable for one command:** `GEMINI_MODEL=other-model python ...`. `load_dotenv()` does not overwrite variables that already exist, so `.env` stays unchanged.
- **`clear` and `source` on one line become `clearsource`:** run commands on separate lines. No `(.venv)` in the prompt means activate first.


**Smoke test** (1 judge call, before writing real tests)
```
python -c "
import sys; sys.path.insert(0, 'tests')
from judge import JUDGE
from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
m = AnswerRelevancyMetric(model=JUDGE)
m.measure(LLMTestCase(input='What is the fee for an international transfer?',
                      actual_output='International transfers cost AED 25 per transaction.'))
print(m.score, '|', m.reason)
"
```
Response:
```
1.0 | The score is 1.00 because the response directly addresses the question about international transfer fees without including any irrelevant information. Great job!
```


```
python -c "
import sys; sys.path.insert(0, 'tests')
from judge import JUDGE
from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
m = AnswerRelevancyMetric(model=JUDGE)
m.measure(LLMTestCase(input='What is the fee for an international transfer?',
                      actual_output='Our branches open at 9 am on weekdays.'))
print(m.score, '|', m.reason)
"
```
Response: 
```
0.0 | The score is 0.00 because the response is completely irrelevant, discussing branch opening hours instead of addressing the fee for an international transfer.
```