import pytest
from jinja2 import Environment
from jinja2.filters import do_truncate


def _make_env():
    env = Environment()
    # Use a deterministic leeway to avoid the early‑return shortcut.
    env.policies["truncate.leeway"] = 0
    return env


def test_truncate_without_killwords_respects_limit():
    """
    The default (killwords=False) path must never produce a string longer than
    the requested length, including the suffix.  A long word that does not
    contain a space within the limit is the minimal case that currently
    exceeds the limit.
    """
    env = _make_env()
    src = "abcdefghij klmno"
    # length 10, suffix "…" (3 characters) → max 7 characters of the original.
    out = do_truncate(env, src, length=10, killwords=False, end="...", leeway=0)

    # The bug returns "abcdefghij..." (13 chars).  We assert the correct bound.
    assert len(out) <= 10, "output exceeds the requested length"
    assert out == "abcdefg...", "output should be truncated to length‑len(end) chars plus suffix"


def test_truncate_with_killwords_respects_limit():
    """
    When killwords=True the filter should cut exactly at the length limit,
    counting the suffix inside that limit.  The same long‑word input is used.
    """
    env = _make_env()
    src = "abcdefghij klmno"
    out = do_truncate(env, src, length=10, killwords=True, end="...", leeway=0)

    assert len(out) <= 10, "output exceeds the requested length"
    assert out == "abcdefg...", "killwords=True should truncate to length‑len(end) chars plus suffix"


def test_truncate_short_string_is_unchanged():
    """
    Strings whose length is already within the limit (including leeway) must be
    returned unchanged, without any suffix added.
    """
    env = _make_env()
    src = "short"
    out = do_truncate(env, src, length=10, killwords=False, end="...", leeway=0)

    assert out == src, "short strings should not be altered"
    assert len(out) == len(src), "short strings should retain original length"
