"""
Checks d() against a numerical derivative.

Each derivative string is evaluated at a few points and compared with a
central difference of the original expression. Run: python test_derivatives.py
"""
import math
import re

from derivatives import DerivativeError, check_brackets, d

NAMES = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "sec": lambda v: 1 / math.cos(v), "cosec": lambda v: 1 / math.sin(v),
    "cot": lambda v: 1 / math.tan(v),
    "arcsin": math.asin, "arccos": math.acos, "arctan": math.atan,
    "ln": math.log, "exp": math.exp, "sqrt": math.sqrt,
    "e": math.e, "pi": math.pi,
}


def evaluate(expr, x):
    py = expr.replace("^", "**")
    # sec^2(u) / cosec^2(u) in derivative output mean (sec(u))**2
    py = re.sub(r"\b(sec|cosec)\*\*2\(", r"\1_sq(", py)
    env = dict(NAMES, x=x, sec_sq=lambda v: 1 / math.cos(v) ** 2,
               cosec_sq=lambda v: 1 / math.sin(v) ** 2)
    return eval(py, {"__builtins__": {}}, env)


def numeric_derivative(expr, x, h=1e-6):
    return (evaluate(expr, x + h) - evaluate(expr, x - h)) / (2 * h)


CASES = [
    "x - x + x", "x^(3)", "sin(x)^2", "(x+1)^2", "2^x", "x^-2", "e^x",
    "3*x^2 - 2*x + 1", "sin(x)*cos(x)", "x/(x+1)", "ln(x^2+1)", "tan(3*x)",
    "sec(x)", "cot(x)", "cosec(x)", "arctan(x^2)", "arcsin(x/2)",
    "exp(2*x)*x", "x^x", "1/x", "-x^2", "2*x - (x - 1)", "x/2", "x^(1/2)",
    "e^(sin(x))", "x*x*x", "10 - 3*x/4 - x", "arccos(x)", "pi*x", "7",
]
INVALID = ["3x", "(x", "x)", "foo(x)", "x +", "^2"]


def main():
    failures = 0
    for expr in CASES:
        result = d(expr)
        for x in (0.3, 0.7):
            expected = numeric_derivative(expr, x)
            got = evaluate(result, x)
            if abs(got - expected) > 1e-4 * max(1, abs(expected)):
                failures += 1
                print(f"FAIL {expr!r}: d = {result!r}, at x={x} got {got}, expected {expected}")
                break
    for expr in INVALID:
        try:
            check_brackets(expr)
            d(expr)
        except DerivativeError:
            continue
        failures += 1
        print(f"FAIL {expr!r}: expected an error")
    total = len(CASES) + len(INVALID)
    print(f"{total - failures}/{total} passed")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
