"""Recount a memory-filter comparison. Python 3.9+ with no other packages."""
from pathlib import Path
from collections import Counter
import csv

def change(r):
    a = r["word_match"] == r["keep"]
    b = r["jev"] == r["keep"]
    return {(True, True): "both_right", (False, True): "recovered",
            (True, False): "lost", (False, False): "both_wrong"}[a, b]

def count(rows):
    return tuple(sum(r[rule] == r["keep"] for r in rows)
                 for rule in ("word_match", "jev"))

def summary(rows):
    assert len(rows) == len({r["id"] for r in rows}) == 84
    assert all(r["change"] == change(r) for r in rows)
    assert all(r[k] in {"0", "1"} for r in rows for k in ["keep", "word_match", "jev"])
    assert sum(r["keep"] == "1" for r in rows) == 40
    assert len({r["topic"] for r in rows}) == 10
    print("All 84 decisions, word match and Jev", count(rows))
    cells = Counter(map(change, rows))
    print("Paired outcomes", dict(sorted(cells.items())))
    assert count(rows) == (60, 79)
    assert cells == dict(both_right=56, recovered=23, lost=4, both_wrong=1)
    for slice_name in sorted({r["slice"] for r in rows}):
        sub = [r for r in rows if r["slice"] == slice_name]
        print(f"{slice_name:<18} {len(sub):2} rows    {count(sub)}")
    neg = [r for r in rows if r["slice"] == "negation"]
    assert len(neg) == 10 and count(neg) == (8, 5)
    for r in rows:
        if r["keep"] != r["jev"]:
            print(r["id"], change(r))
    print("What could a second look catch if the reviewer was always right?")
    for label, select in [
        ("Any disagreement", lambda r: r["jev"] != r["word_match"]),
        ("Only old keep to new skip", lambda r: r["word_match"] == "1" and r["jev"] == "0"),
        ("All new skips", lambda r: r["jev"] == "0")]:
        batch = [r for r in rows if select(r)]
        caught = sum(r["keep"] != r["jev"] for r in batch)
        print(f"{label:<28} {len(batch):2} reviews, {caught} of 5 misses visible")

if __name__ == "__main__":
    with (Path(__file__).resolve().parent / "data" / "test.csv").open(encoding="utf-8", newline="") as f:
        summary(list(csv.DictReader(f)))
