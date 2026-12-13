"""Compare two pinned Git trees using a fresh Python process per tree.
Run with python3 -I reproduction/verify.py from the evidence checkout.
"""

import subprocess
import sys
import types
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
BASE = "8c185b7039c5841e08025261035fe88f2d907dc7"
FIX = "bd3fc25bb9de1f403757d9376f851f5b4f5c35e5"
BEFORE = "--before" in sys.argv
NAME = "scipy"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def setup(name):
    assert name == NAME
    rev = BASE if BEFORE else FIX
    print("base" if BEFORE else "patch", rev, flush=True)
    import scipy.stats

    print("binary dependencies", name, scipy.__version__)
    raw = git("show", rev + ":scipy/stats/_page_trend_test.py")
    mod = types.ModuleType("scipy.stats._page_trend_test")
    mod.__file__ = "scipy/stats/_page_trend_test.py"
    mod.__package__ = mod.__name__.rsplit(".", 1)[0]
    sys.modules[mod.__name__] = mod
    exec(compile(raw, mod.__file__, "exec"), mod.__dict__)
    return mod


def report(label, outcomes):
    outcomes = list(outcomes)
    misses = sum(not ok for ok in outcomes)
    print(f"{label}: {misses} discrepancies / {len(outcomes)}")
    assert outcomes and (misses > 0 if BEFORE else misses == 0)


def page():
    f = setup("scipy").page_trend_test
    ranks = list(permutations((1, 2, 3)))

    def score(row):
        return sum(i * v for i, v in enumerate(row, 1))

    def rank(row):
        return tuple(
            Fraction(1 + sum(y < x for y in row) + sum(y <= x for y in row), 2)
            for x in row
        )

    def tail(dist, threshold):
        return Fraction(
            sum(v for k, v in dist.items() if k >= threshold), sum(dist.values())
        )

    ref = Counter(score(a) + score(b) for a, b in product(ranks, repeat=2))
    example = [[1, 1, 2], [1, 2, 3]]
    observed = sum(score(rank(x)) for x in example)
    conditioned = Counter(
        score(rank(a)) + score(b) for a, b in product(permutations(example[0]), ranks)
    )
    print(
        "Page L",
        observed,
        "integer reference",
        tail(ref, observed),
        "tie-preserving",
        tail(conditioned, observed),
        "computed",
        f(example, method="exact").pvalue,
    )
    assert (observed, tail(ref, observed), tail(conditioned, observed)) == (
        Fraction(55, 2),
        Fraction(1, 36),
        Fraction(1, 18),
    )

    assert isclose(
        f(example, method="exact").pvalue, (5 if BEFORE else 1) / 36, rel_tol=1e-14
    )

    def cases():
        rows = set(map(rank, product((1, 2, 3), repeat=3)))
        for a, b in product(sorted(rows), repeat=2):
            l = score(a) + score(b)
            result = f(
                [list(map(float, a)), list(map(float, b))], method="exact", ranked=True
            )
            yield result.statistic == l and isclose(
                result.pvalue, float(tail(ref, l)), abs_tol=1e-14, rel_tol=0
            )

    report("SciPy Page integer-reference tails", cases())
    # Exact convolution with integer multiplicities for the docstring example.
    table = [
        [3, 4, 3],
        [2, 2, 4],
        [3, 3, 5],
        [1, 3, 2],
        [2, 4, 2],
        [2, 4, 5],
        [1, 2, 4],
        [3, 4, 4],
        [2, 4, 5],
        [1, 3, 4],
    ]
    ref = Counter({0: 1})
    for _ in table:
        dist = Counter()
        for k, v in ref.items():
            for row in ranks:
                dist[k + score(row)] += v
        ref = dist
    expected = tail(ref, sum(score(rank(row)) for row in table))
    assert expected == Fraction(14845, 20155392)
    print("Page docs, reference", expected, "computed", f(table).pvalue)
    assert isclose(f(table).pvalue, float(expected)) != BEFORE


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    if len(sys.argv) == 1:
        if git("rev-parse", FIX + "^").decode().strip() != BASE:
            raise RuntimeError("The patch has a different base")
        for flag in ("--before", "--after"):
            with TemporaryDirectory() as work:
                subprocess.run([sys.executable, "-I", __file__, flag, work], check=True)
    elif len(sys.argv) == 3 and sys.argv[1] in ("--before", "--after"):
        page()
    else:
        raise SystemExit("Run without arguments")
