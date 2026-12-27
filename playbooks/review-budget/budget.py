"""Count what a review rule can show. Python 3.9+, offline, standard library."""
import argparse
import csv
import hashlib
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "test.csv"
DIGEST = "4f032f64c370da5cdd7d9937edf4f5f83edc20193437ea11c0847f2a555aff86"


def decisions():
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("test.csv differs from the published 84 decisions")
    with DATA.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["id"] for r in rows}) == 84
    # Select each review pile using only the filters' responses.
    a = [r for r in rows if r["jev"] == "0" and r["word_match"] == "1"]
    b = [r for r in rows if r["jev"] == r["word_match"] == "0"]
    return rows, a, b


def pmf(pile, n):
    """Draw n uniformly without replacement. Count every possible subset."""
    total = len(pile)
    errors = sum(r["keep"] == "1" for r in pile)
    if not 0 <= n <= total:
        raise ValueError("Draw must fit this pile")
    return {k: Fraction(comb(errors, k) * comb(total - errors, n - k), comb(total, n))
            for k in range(max(0, n + errors - total), min(n, errors) + 1)}


def options(budget=20):
    rows, a, b = decisions()
    if not 0 <= budget <= len(a) + len(b):
        raise ValueError("Choose a review budget from 0 to 49")
    for y in range(max(budget - len(a), 0), min(budget, len(b)) + 1):
        x = budget - y
        left, right = pmf(a, x), pmf(b, y)
        distribution = {(i, j): p * q for i, p in left.items() for j, q in right.items()}
        assert sum(distribution.values()) == 1
        yield dict(split=(x, y),
                   seen=sum((i + j) * p for (i, j), p in distribution.items()),
                   shared=1 - right.get(0, 0),
                   all_four=left.get(4, 0), all_five=distribution.get((4, 1), 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=20, help="Number of rejections to review")
    args = parser.parse_args()
    rows, a, b = decisions()
    print("84 decisions. Correct by filter")
    for rule in ["word_match", "jev"]:
        print(rule, sum(r[rule] == r["keep"] for r in rows))
    print("A = only Jev rejected. B = both rejected.")
    for name, pile in zip("AB", [a, b]):
        print(name, len(pile), "rows. Useful notes", *(r["id"] for r in pile if r["keep"] == "1"))
    print(" A   B   mean seen    shared   all four   all five")
    try:
        for o in options(args.budget):
            x, y = o["split"]
            print(f'{x:2}  {y:2}   {float(o["seen"]):9.3f}  {float(o["shared"]):8.2%}'
                  f'  {float(o["all_four"]):9.2%}  {float(o["all_five"]):9.2%}')
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
