import pytest
from jinja2 import Environment
from jinja2.filters import do_truncate


def test_truncate_default_does_not_exceed_requested_length():
    """
    The default (killwords=False) path must return a string whose total length,
    including the ellipsis suffix, does not exceed the ``length`` argument.
    """
    env = Environment()
    # A string without spaces forces the word‑boundary logic to keep the whole
    # slice, exposing the overflow bug.
    long_text = "abcdefghijklmnopqrstuvwxyz"  # 26 characters
    result = do_truncate(env, long_text, length=20, killwords=False, end="...")
    assert len(result) <= 20, (
        "Result exceeds the requested length; the suffix must be counted "
        "inside the limit."
    )
    # The filter should indicate truncation with the suffix.
    assert result.endswith("..."), "Truncated result must end with the ellipsis"


def test_truncate_killwords_respects_length():
    """
    When ``killwords=True`` the implementation already respects the limit;
    this test guards against accidental regression.
    """
    env = Environment()
    long_text = "abcdefghijklmnopqrstuvwxyz"
    result = do_truncate(env, long_text, length=20, killwords=True, end="...")
    assert len(result) <= 20, "Killwords mode should never exceed the length limit"
    assert result.endswith("..."), "Truncated result must end with the ellipsis"


def test_truncate_without_truncation_returns_original():
    """
    Strings shorter than ``length`` (plus leeway) must be returned unchanged and
    without an added suffix.
    """
    env = Environment()
    short_text = "short"
    result = do_truncate(env, short_text, length=10, killwords=False, end="...")
    assert result is short_text or result == short_text, "Unchanged short strings must be returned as‑is"
    assert not result.endswith("..."), "No suffix should be added when no truncation occurs"


def test_truncate_respects_leeway_policy():
    """
    When the string length is within the configurable leeway, it must not be
    truncated.  This confirms that the leeway handling path is exercised and
    does not interfere with the overflow bug.
    """
    env = Environment()
    # Use a custom leeway to make the test deterministic.
    env.policies["truncate.leeway"] = 2
    text = "abcdefghij"  # 10 characters
    # Length is 9, but with leeway=2 the effective limit is 11, so no truncation.
    result = do_truncate(env, text, length=9, killwords=False, end="...")
    assert result == text, "String within leeway should be returned unchanged"
    assert not result.endswith("..."), "No suffix should be added when within leeway"
