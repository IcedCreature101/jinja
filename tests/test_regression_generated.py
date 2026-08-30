import pytest
from jinja2 import Environment
from src.jinja2 import filters


@pytest.fixture
def env():
    """Create a clean Jinja2 environment with deterministic truncate policy."""
    e = Environment()
    # Ensure leeway is zero so length limits are strict.
    e.policies["truncate.leeway"] = 0
    return e


def test_truncate_respects_length_no_killwords(env):
    s = "The quick brown fox jumps over the lazy dog"
    # length short enough to trigger truncation, killwords=False (default)
    result = filters.do_truncate(env, s, length=20)
    # Result should end with the default ellipsis and be at most 20 chars.
    assert result.endswith("...")
    assert len(result) <= 20
    # Ensure we did not cut within a word (no trailing space before ellipsis)
    assert not result[:-3].endswith(" ")


def test_truncate_respects_length_with_killwords(env):
    s = "The quick brown fox jumps over the lazy dog"
    # killwords=True should cut exactly at length, including ellipsis.
    result = filters.do_truncate(env, s, length=20, killwords=True)
    assert result.endswith("...")
    assert len(result) == 20
    # With killwords we expect the prefix to be exactly length-3 chars.
    assert result[:-3] == s[: 20 - len("...")]


def test_truncate_no_truncation_when_within_leeway(env):
    s = "short"
    # length is larger than the string, should return unchanged.
    result = filters.do_truncate(env, s, length=10)
    assert result == s

    # length equals string length + leeway (leeway is 0), still unchanged.
    result = filters.do_truncate(env, s, length=5)
    assert result == s


def test_truncate_raises_on_invalid_length(env):
    s = "anything"
    # end default is "...", length must be >= 3
    with pytest.raises(AssertionError):
        filters.do_truncate(env, s, length=2)


def test_truncate_idempotence(env):
    """Applying truncate twice with the same parameters should be a no‑op."""
    s = "Lorem ipsum dolor sit amet, consectetur"
    first = filters.do_truncate(env, s, length=25, killwords=False)
    second = filters.do_truncate(env, first, length=25, killwords=False)
    assert second == first


def test_truncate_preserves_original_when_exact_length(env):
    s = "Hello world!"
    # length exactly equal to string length, no truncation expected.
    result = filters.do_truncate(env, s, length=len(s))
    assert result == s


def test_truncate_handles_strings_without_spaces(env):
    s = "ABCDEFGHIJKLMNO"
    # No spaces, killwords=False should behave like killwords=True for length.
    result = filters.do_truncate(env, s, length=10, killwords=False)
    assert result == s[: 10 - len("...")] + "..."
    assert len(result) == 10


def test_truncate_preserves_end_parameter(env):
    s = "The quick brown fox"
    end_token = ">>>"
    result = filters.do_truncate(env, s, length=15, killwords=True, end=end_token)
    assert result.endswith(end_token)
    assert len(result) == 15
    assert result[:-len(end_token)] == s[: 15 - len(end_token)]
