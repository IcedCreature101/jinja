import pytest
from jinja2 import Environment


def render_is_boolean(value):
    env = Environment()
    tmpl = env.from_string(
        "{% if value is boolean %}checkbox{% else %}textbox{% endif %}"
    )
    return tmpl.render(value=value)


def test_string_is_not_boolean():
    output = render_is_boolean("Alice")
    assert output == "textbox"


def test_number_is_not_boolean():
    output = render_is_boolean(123)
    assert output == "textbox"


def test_empty_string_is_not_boolean():
    output = render_is_boolean("")
    assert output == "textbox"
