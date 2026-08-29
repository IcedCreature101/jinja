import pytest
from jinja2 import Environment

def test_bool_test_only_matches_real_booleans():
    env = Environment()
    # Access the built‑in "bool" test directly
    bool_test = env.tests.get("bool")
    assert bool_test is not None, "The 'bool' test should be registered in the environment"

    # Non‑boolean truthy values should NOT be considered boolean
    assert not bool_test("non‑empty string")
    assert not bool_test(42)
    assert not bool_test([1, 2, 3])
    assert not bool_test({"key": "value"})

    # Actual booleans should be recognised
    assert bool_test(True)
    assert bool_test(False)

    # The same logic should apply when used in a template expression
    template = env.from_string("{% if value is bool %}checkbox{% else %}text{% endif %}")

    assert template.render(value="some text") == "text"
    assert template.render(value=123) == "text"
    assert template.render(value=[1, 2]) == "text"
    assert template.render(value=True) == "checkbox"
    assert template.render(value=False) == "checkbox"
