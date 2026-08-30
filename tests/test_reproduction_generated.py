import pytest
from jinja2 import Environment
from jinja2.filters import do_truncate


def test_truncate_default_does_not_exceed_limit():
    """
    The default (killwords=False) truncate must never return a string
    longer than the requested ``length`` when the suffix is counted.
    """
    env = Environment()
    # 26 characters, longer than the limit + default leeway (5)
    original = "abcdefghijklmnopqrstuvwxyz"
    length = 20

    truncated = do_truncate(env, original, length)

    # The bug adds the suffix *after* the length, producing a string longer than ``length``.
    assert len(truncated) <= length, (
        f"Truncated result ({truncated!r}) exceeds the requested length {length}"
    )
    assert truncated.endswith("..."), "Truncated result should end with the default suffix"


def test_truncate_killwords_respects_limit():
    """
    When ``killwords=True`` the implementation already respects the limit.
    This test ensures the correct behaviour and guards against accidental regression.
    """
    env = Environment()
    original = "abcdefghijklmnopqrstuvwxyz"
    length = 20

    truncated = do_truncate(env, original, length, killwords=True)

    assert len(truncated) <= length, (
        f"Killwords truncation produced a string longer than {length}: {truncated!r}"
    )
    assert truncated.endswith("..."), "Killwords result should end with the default suffix"


def test_truncate_short_string_is_unchanged():
    """
    Strings that are within ``length + leeway`` must be returned unchanged.
    This verifies the early‑return path works correctly.
    """
    env = Environment()
    original = "short"
    length = 20

    result = do_truncate(env, original, length)

    assert result == original, "Short strings should not be altered by truncate"
