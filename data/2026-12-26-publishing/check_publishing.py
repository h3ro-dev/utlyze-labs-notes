"""Recount the published daily aggregates and YouTube snapshot. Python 3.9+, offline."""
from pathlib import Path
from datetime import date, timedelta
from statistics import median
import csv
ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def measure(pairs):
    a, b = zip(*pairs)
    faster = sum(x["elapsed_s"] > y["elapsed_s"] for x, y in pairs)
    assert all(x["jobs"] == y["jobs"] and x["secondary_jobs"] == y["secondary_jobs"] for x, y in pairs)
    return dict(n=len(pairs), faster=faster,
                total=sum(x["jobs"] for x in a),
                published=[sum(x["first"] for x in g) for g in (a, b)],
                minutes=[round(median(x["elapsed_s"] for x in g) / 60, 3) for g in (a, b)],
                gap=[round(median(x["start_gap_s"] for x in g), 3) for g in (a, b)])


def report():
    batches = read("batches.csv")
    for i, r in enumerate(batches):
        assert date.fromisoformat(r["day"]) == date(2026, 9, 24) + timedelta(days=i)
        assert r["period"] == ("before" if r["day"] <= "2026-11-19" else "after")
        for key in ("elapsed_s", "start_gap_s"):
            r[key] = float(r[key]) if r[key] else None
        for key in r:
            if key not in ("day", "period", "batch", "timing", "elapsed_s", "start_gap_s"):
                r[key] = int(r[key]) if r[key] else None
        assert 0 <= r["first"] <= r["final"] <= r["jobs"] <= r["versions"]
        assert r["final"] - r["first"] == r["recovered"]
        assert r["primary_passed"] <= r["primary_builds"] <= r["jobs"] - r["secondary_jobs"]
        assert r["rejected"] <= r["checked"] <= r["jobs"]
        assert (r["timing"] == "timed") == (r["elapsed_s"] is not None)
        if r["timing"] == "timed":
            assert 0 <= r["start_gap_s"] <= r["elapsed_s"]
    days = {d["day"]: d for d in batches}
    assert len(days) == len(batches) == 94
    excluded = {d["day"]: d["timing"] for d in batches if d["timing"] != "timed"}
    assert excluded == {"2026-09-24": "missing_start", "2026-11-07": "split"}

    def block(start, stop, *cols):
        return tuple(sum(d[c] for d in batches if start <= d["day"][5:] <= stop) for c in cols)

    totals = block("09-24", "12-26", "versions", "jobs", "first", "final", "recovered")
    assert totals == (326, 290, 243, 259, 16)
    print("94 dates  |  %d versions  |  %d jobs  |  %d first  |  %d final  |  %d recovered" % totals)
    print("Unresolved at last save", totals[1] - totals[3])
    weekdays = [(x, days[str(date.fromisoformat(day) + timedelta(days=14))])
                for day, x in days.items() if "2026-11-06" <= day <= "2026-11-19"]
    assert len(weekdays) == 14
    assert all(x["shared_with_day_14"] < x["jobs"] for x, _ in weekdays)
    weekdays = [(x, y) for x, y in weekdays if x["elapsed_s"] and y["elapsed_s"]]
    # Include every identifiable repeated set of at least two sites across the change.
    sets = [(x, y) for x in batches for y in batches
            if x["period"] == "before" and y["period"] == "after" and x["batch"] == y["batch"]
            and x["jobs"] >= 2 and x["elapsed_s"] and y["elapsed_s"]]
    assert len(sets) == len({x["batch"] for x, y in sets})

    def complete(pairs):
        return [(x, y) for x, y in pairs if x["first"] == x["jobs"] and y["first"] == y["jobs"]]

    for label, pairs, target in [
        ("Same weekday", weekdays, (13, 11, 42, [31, 36], [95.277, 27.601])),
        ("Same weekday, complete", complete(weekdays), (6, 6, 20, [20, 20], [120.466, 28.175])),
        ("Same sites", sets, (9, 9, 21, [20, 21], [63.766, 26.041])),
        ("Same sites, complete", complete(sets), (8, 8, 18, [18, 18], [58.482, 26.841])),
    ]:
        v = measure(pairs)
        assert tuple(v[k] for k in ["n", "faster", "total", "published", "minutes"]) == target, v
        print(label, "| faster %d/%d | jobs each %d" % (v["faster"], v["n"], v["total"]),
              "| first", v["published"], "| median minutes", v["minutes"], "| median start gap (s)", v["gap"])
    follow = [d for d in batches if d["day"] >= "2026-12-04"]
    clean = [d for d in follow if d["jobs"] == d["first"]]
    minutes = round(median(d["elapsed_s"] for d in clean) / 60, 3)
    assert (len(follow), len(clean), minutes) == (23, 18, 25.405)
    assert block("12-04", "12-26", "first", "final", "jobs") == (62, 64, 71)
    print("Dec 4-26 |", len(clean), "of", len(follow), "days complete at first save | median minutes for those days", minutes)
    checks = [block(a, b, "rejected", "checked") for a, b in [("10-16", "11-14"), ("11-16", "12-15"), ("12-16", "12-26")]]
    assert checks == [(7, 93), (0, 91), (0, 35)]
    print("Drafts rejected / checked at final save", checks)
    fixes = block("11-15", "12-26", "problems", "corrected", "corrected_and_recovered")
    assert fixes == (11, 9, 1)
    print("%d problems across %d corrected drafts | %d also recovered" % fixes)
    builds = [block(a, b, "primary_passed", "primary_builds") for a, b in [("12-05", "12-14"), ("12-15", "12-16"), ("12-17", "12-26")]]
    assert builds == [(24, 24), (0, 6), (27, 27)]
    print("Primary builds passed / recorded", builds)

    uploads = read("uploads.csv")
    assert len(uploads) == len({u["url"] for u in uploads}) == 17
    assert all(u["url"].startswith("https://www.youtube.com/watch?v=") for u in uploads)
    for label, target in [("episode", (1, 24, 24)), ("clip", (10, 5159, 426.5)),
                          ("chapter", (6, 659, 46)), ("all edits", (16, 5818, 181))]:
        views = [int(u["views"]) for u in uploads
                 if u["format"] == label or (label == "all edits" and u["format"] != "episode")]
        assert (len(views), sum(views), median(views)) == target
        print(label, "| uploads %d | views %d | median %g" % target)
    assert sum(v > 24 for v in views) == 15 and (min(views), max(views)) == (13, 1283)
    assert sum(int(u["views"]) for u in uploads) == 5842
    print("15 of 16 shorter edits exceed the episode | 5,842 total YouTube views on 17 uploads")


if __name__ == "__main__":
    report()
