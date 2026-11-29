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