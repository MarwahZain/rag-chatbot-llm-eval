"""Shared fixtures for the test suite."""
import pytest

from rag_bot import ask


@pytest.fixture(scope="session")
def bot_answer():
    """Return a function that gives the bot's result for a case.
    
    The bot is called only once per case per test run; every test reuses 
    the cached result. This saves API calls and makes al tests juidge the 
    same answer (LLM output can differ between calls).
    """
    cache = {}
    
    def get(case):
        if case["id"] not in cache:
            cache[case["id"]] = ask(case["question"])
        return cache[case["id"]]

    return get
    