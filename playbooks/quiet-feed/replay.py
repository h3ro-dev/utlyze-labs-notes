"""Reproduce the ten teaching examples. Python 3.10+, standard library only.
No network access or live records. See README.md for scope and source.
"""
import csv
from datetime import datetime, timedelta
from pathlib import Path

LOOKBACK = timedelta(minutes=60)
TOLERANCE = timedelta(minutes=10)


def utc(value):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def triage(as_of, source, event):
    if as_of is None:
        raise ValueError("An observation time is required")
    if any(t is not None and t > as_of for t in [source, event]):
        return "check_clock"
    if source is None:
        return "unknown"
    if as_of - source > LOOKBACK:
        return "outside_window"
    if event is None or source - event > TOLERANCE:
        return "inspect"
    return "within_tolerance"


def run():
    path = Path(__file__).with_name("examples.csv")
    with path.open(encoding="utf-8", newline="") as data:
        cases = list(csv.DictReader(data))
    if [row["example"] for row in cases] != list("ABCDEFGHIJ"):
        raise ValueError("Expected ten examples, A through J")
    checked = 0
    print("Row   Source age    Gap (seconds)   Result")
    for row in cases:
        now, source, event = (utc(row[k]) for k in
                              ("as_of_utc", "source_time_utc", "latest_event_utc"))
        result = triage(now, source, event)
        age = str(int((now - source).total_seconds())) if source else "?"
        lag = str(int((source - event).total_seconds())) if source and event else "?"
        print(f"{row['example']}     {age:>5}s        {lag:>5}        {result}")
        if result != row["expected"]:
            raise ValueError(f"Unexpected result in row {row['example']}")
        checked += 1
    print(f"{checked} of {len(cases)} synthetic checks matched.")


if __name__ == "__main__":
    run()
