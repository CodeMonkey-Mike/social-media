"""Pins of how _build-bearmarkets-rows.py writes JSON: the way JavaScript's JSON.stringify(d, null, 2) wrote
library.json, so a merge never reformats another row (order D3-2).

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_js_json.py
"""
import json
import math

import pytest

from fake_bearmarkets import B, beside

js_number = beside(B.js_dump, "js_number")

NUMBERS = [
    (True, "true"), (False, "false"),
    (0, "0"), (7, "7"), (-12, "-12"), (10**25, "10000000000000000000000000"),
    (math.nan, "null"), (math.inf, "null"), (-math.inf, "null"),
    (0.0, "0"), (-0.0, "0"),
    # no digits after the point, up to 21 in front of it
    (1.0, "1"), (-1.0, "-1"), (1500.0, "1500"), (120000000000000000000.0, "120000000000000000000"),
    (1e20, "100000000000000000000"), (-3e20, "-300000000000000000000"),
    # digits on both sides
    (1.5, "1.5"), (-59.96, "-59.96"), (123456.789, "123456.789"), (12.0625, "12.0625"),
    # nothing but zeros in front, up to five of them after the point
    (0.5, "0.5"), (-0.04, "-0.04"), (0.00002, "0.00002"), (0.000001234, "0.000001234"), (-0.000001, "-0.000001"),
    # an exponent: one digit, or several
    (1e21, "1e+21"), (1.5e21, "1.5e+21"), (-2.25e300, "-2.25e+300"),
    (1e-7, "1e-7"), (1.234e-7, "1.234e-7"), (-5e-324, "-5e-324"),
]


@pytest.mark.parametrize(("number", "written"), NUMBERS)
def test_a_number_is_written_as_javascript_writes_it(number: float, written: str) -> None:
    assert js_number(number) == written


def test_the_scalars_of_a_document() -> None:
    values = [None, True, False, 3, 0.00002, "Light · 1", 'a "quoted" \\ line\nbreak', "🎃"]
    assert [B.js_dump(v) for v in values] == [
        "null", "true", "false", "3", "0.00002", '"Light · 1"', '"a \\"quoted\\" \\\\ line\\nbreak"', '"🎃"']


def test_nested_lists_and_dicts_are_indented_two_spaces_a_level() -> None:
    document = {"rows": [{"id": "a", "keys": [[0.0, 1.5], []], "params": {}}, None], "größe": {"x": -0.0}, "none": []}
    assert B.js_dump(document) == """\
{
  "rows": [
    {
      "id": "a",
      "keys": [
        [
          0,
          1.5
        ],
        []
      ],
      "params": {}
    },
    null
  ],
  "größe": {
    "x": 0
  },
  "none": []
}"""


def test_an_indent_to_start_from_is_kept_through_the_closing_bracket() -> None:
    assert B.js_dump([1], 2) == "[\n      1\n    ]"
    assert B.js_dump({"a": 1}, 2) == '{\n      "a": 1\n    }'


def test_what_json_has_no_word_for_is_refused() -> None:
    with pytest.raises(TypeError) as refused:
        B.js_dump({"a": [(1, 2)]})
    assert str(refused.value) == "not JSON-serializable: <class 'tuple'>"


def test_the_same_document_comes_back() -> None:
    document = {"a": [0.1, 2, True, None], "b": {"c": "é"}}
    assert json.loads(B.js_dump(document)) == document
