import pytest
from jinja2 import Environment
from jinja2.filters import do_truncate, do_wordcount


def test_truncate_respects_length_and_ellipsis():
    env = Environment()
    # a string longer than the requested length
    s = "abcdefghijklmnopqrstuvwxyz"
    result = do_truncate(env, s, length=20)
    # The result must end with the default ellipsis
    assert result.endswith("...")
    # The total length (including ellipsis) must not exceed the requested length
    assert len(result) <= 20


def test_truncate_returns_original_when_within_leeway():
    env = Environment()
    # Shorter than length + default leeway (default leeway is 5)
    s = "short text"
    result = do_truncate(env, s, length=20)
    assert result == s


def test_wordcount_invariant():
    # The word count can never exceed the number of characters in the string
    for s in (
        "",
        "a",
        "hello world",
        "multiple   spaces",
        "123 456 789",
        "word1,word2;word3",
    ):
        assert do_wordcount(s) <= len(s)
