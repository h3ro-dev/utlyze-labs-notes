#!/usr/bin/env python3
"""Recount the 12 dashboard update attempts from December 24, 2026. Python 3.9+, offline."""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    if not __debug__:
        raise SystemExit("Run without -O so Python evaluates the assertions.")

    with (HERE / "dashboard-updates.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 12, f"expected 12 rows, got {len(rows)}"
    assert {r["eligible_threads"] for r in rows} == {"50"}
    assert [r["result"] for r in rows] == ["confirmed"] + ["error"] * 9 + ["confirmed"] * 2
    assert rows[0]["activity_list"] == "A"

    errors = rows[1:-2]
    confirmed = rows[-2]
    assert confirmed["activity_list"] == "B"
    changed = next(r for r in rows if r["activity_list"] == "B")
    start = int(errors[0]["start_s"])

    failed_attempts = len(errors)
    changed_after_s = int(changed["start_s"]) - start
    confirmed_after_s = int(confirmed["end_s"]) - start
    last_start_s = int(rows[-1]["start_s"])
    last_end_s = int(rows[-1]["end_s"])

    assert (failed_attempts, changed_after_s, confirmed_after_s) == (9, 17, 79)
    assert (last_start_s, last_end_s) == (96, 97)

    print("Rows checked: 12 | Eligible threads: 50")
    print(f"Failed attempts: {failed_attempts}")
    print(f"First attempt with changed list: {changed_after_s} seconds")
    print(f"First confirmation after errors: {confirmed_after_s} seconds")
    print(f"Last attempt: {last_start_s} to {last_end_s} seconds")


if __name__ == "__main__":
    main()
