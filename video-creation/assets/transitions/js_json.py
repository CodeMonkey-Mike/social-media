"""js_json.py: JSON as JavaScript's JSON.stringify(d, null, 2) writes it, byte for byte: library.json was written that way
by the _build-*.js scripts, and Python's own dump would rewrite 0.00002 as 2e-05 all over it. Cut from
_build-bearmarkets-rows.py (order D3-2); _build-scary-rows.py has the same serializer."""
import json
from decimal import Decimal


def significant_digits(x: float) -> tuple[str, int]:
    """(digits, n) of a positive number: its digits with no zeros at the end, and where the point goes, after the n-th
    digit. 12.5 is ("125", 2); at n = 0 or less, -n zeros stand between the point and the first digit."""
    t = Decimal(repr(x)).as_tuple()
    digits, exp = list(t.digits), int(t.exponent)  # a finite number's exponent: js_number keeps NaN and inf back
    while len(digits) > 1 and digits[-1] == 0:
        digits.pop()
        exp += 1
    s = "".join(map(str, digits))
    return s, exp + len(s)


def placed_digits(s: str, n: int) -> str:
    """The digits with their point, zeros or exponent, by JavaScript's rule for a number (ECMAScript Number::toString)."""
    k = len(s)
    if k <= n <= 21:
        out = s + "0" * (n - k)
    elif 0 < n <= 21:
        out = s[:n] + "." + s[n:]
    elif -6 < n <= 0:
        out = "0." + "0" * (-n) + s
    else:
        e = n - 1
        out = (s if k == 1 else s[0] + "." + s[1:]) + "e" + ("+" if e >= 0 else "-") + str(abs(e))
    return out


def js_number(x: float) -> str:
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        return "null"
    if x == 0.0:
        return "0"
    sign = "-" if x < 0 else ""
    return sign + placed_digits(*significant_digits(abs(x)))


def js_dump(o: object, ind: int = 0) -> str:
    sp = "  "
    if o is None:
        return "null"
    if o is True:
        return "true"
    if o is False:
        return "false"
    if isinstance(o, (int, float)):
        return js_number(o)
    if isinstance(o, str):
        return json.dumps(o, ensure_ascii=False)
    if isinstance(o, list):
        if not o:
            return "[]"
        pad = sp * (ind + 1)
        return "[\n" + ",\n".join(pad + js_dump(v, ind + 1) for v in o) + "\n" + sp * ind + "]"
    if isinstance(o, dict):
        if not o:
            return "{}"
        pad = sp * (ind + 1)
        return ("{\n" + ",\n".join(pad + json.dumps(k, ensure_ascii=False) + ": " + js_dump(v, ind + 1)
                                   for k, v in o.items()) + "\n" + sp * ind + "}")
    raise TypeError(f"not JSON-serializable: {type(o)}")
