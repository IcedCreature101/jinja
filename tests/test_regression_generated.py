import pytest
from jinja2 import Environment
from src.jinja2.filters import do_truncate, do_reverse


def _make_env(leeway: int = 0) -> Environment:
    """Create an Environment with a configurable truncate leeway."""
    env = Environment()
    # Ensure the leeway policy exists; override it for the test.
    env.policies["truncate.leeway"] = leeway
    return env


def test_truncate_respects_length_and_ellipsis():
    """Regression test for the bug where ``truncate`` could return a string
    longer than the requested length.

    The function should never return more than ``length`` characters when
    ``leeway`` is zero, and it must append the default ellipsis when truncation
    occurs.
    """
    env = _make_env(leeway=0)

    # A string longer than the limit; it should be cut and end with "...".
    long_text = "abcdefghijklmnopqrstuvwxyz"
    result = do_truncate(env, long_text, length=20)

    # The result must be at most 20 characters long.
    assert len(result) <= 20
    # When truncation happens the result should end with the default suffix.
    assert result.endswith("...")
    # The part before the ellipsis must be a prefix of the original text.
    assert long_text.startswith(result[:-3])


def test_truncate_without_truncation_returns_original():
    """When the input length is within the limit (including leeway), the
    original string is returned unchanged."""
    env = _make_env(leeway=0)

    text = "exactly twenty chars"
    # The string length is exactly 20 characters.
    assert len(text) == 20
    result = do_truncate(env, text, length=20)

    # No ellipsis should be added and the string should be unchanged.
    assert result == text
    assert not result.endswith("...")


def test_reverse_idempotence():
    """Pure function ``do_reverse`` should be idempotent when applied twice."""
    strings_and_iterables = [
        "abc",
        "",
        "a",
        [1, 2, 3, 4],
        [],
        (5, 6, 7),
        range(5),
    ]

    for value in strings_and_iterables:
        # Reverse twice should give the original value (or an equivalent list)
        first = do_reverse(value)
        second = do_reverse(first)

        # For sequences that return a list (like reversed on a list), compare as list
        if isinstance(value, (list, tuple, range)):
            assert list(second) == list(value)
        else:
            # For strings, direct equality works
            assert second == value
