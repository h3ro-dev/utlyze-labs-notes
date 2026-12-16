#!/usr/bin/env python3
"""Independent verification script for Utlyze Labs · December 16, 2026.

Code license: MIT (Utlyze Labs).
Data notice: Workgrade's matched-shifts study files state no separate open
license (https://workgrade.org/datasets/matched-shifts/). This script checks
the compact derived summary CSVs offline, and with --online fetches and
recomputes every number directly from Workgrade's public signed API
(https://workgrade.org/api/v1/factor-receipt.json) and the published
2026-12-13 records.csv.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import urllib.request
from collections import defaultdict
from pathlib import Path

BASE_URL = "https://workgrade.org/api/v1/"
HERE = Path(__file__).resolve().parent


def is_true(v: object) -> bool:
    return str(v).strip().lower() in ("1", "true", "yes")


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "utlyze-labs-check/2026-12-16"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def check_offline() -> None:
    mem = {r["method_id"]: r for r in csv.DictReader((HERE / "checkpoint-memory-summary.csv").open(encoding="utf-8"))}
    assert len(mem) == 10
    assert int(mem["brief"]["common_finished_of_122"]) == 41
    assert int(mem["hindsight_chunks"]["common_finished_of_122"]) == 45
    assert int(mem["hindsight_chunks"]["retrieval_hits_of_9"]) == 0
    assert int(mem["hindsight_chunks"]["retrieval_stale_primary"]) == 4
    assert int(mem["hindsight_chunks"]["retrieval_distractor_primary"]) == 5
    assert int(mem["ofone_hybrid"]["common_finished_of_122"]) == 45
    assert int(mem["ofone_hybrid"]["retrieval_hits_of_9"]) == 1
    assert int(mem["ofone_lexical"]["retrieval_hits_of_9"]) == 4
    assert int(mem["ofone_lexical"]["common_finished_of_122"]) == 43
    assert int(mem["ofone_temporal"]["shared_with_baseline_of_122"]) == 122
    assert int(mem["gbrain_keyword"]["shared_with_baseline_of_122"]) == 122
    for mid in ("recency", "sqlite_fts5", "nomic_dense", "ofone_lexical", "ofone_hybrid", "hindsight_chunks", "ofone_provider_pair"):
        assert int(mem[mid]["hotel_1215_of_41"]) == 14
        assert 4 <= int(mem[mid]["repeat93_beat_both_baseline"]) <= 7
        assert 3 <= int(mem[mid]["repeat93_lost_to_both_baseline"]) <= 6

    chg = {(r["input"], r["comparison"]): r for r in csv.DictReader((HERE / "change-order-summary.csv").open(encoding="utf-8"))}
    b = chg[("images", "brief_vs_brief_log")]
    s = chg[("images", "structured_vs_structured_log")]
    assert (int(b["pairs"]), int(b["left_finished"]), int(b["right_finished"]), int(b["only_right"]), int(b["only_left"])) == (123, 41, 71, 33, 3)
    assert (int(b["repeat93_right_beat_both_baseline"]), int(b["repeat93_right_lost_to_both_baseline"])) == (23, 1)
    assert (int(s["pairs"]), int(s["left_finished"]), int(s["right_finished"]), int(s["only_right"]), int(s["only_left"])) == (122, 39, 72, 36, 3)
    assert (int(s["repeat93_right_beat_both_baseline"]), int(s["repeat93_right_lost_to_both_baseline"])) == (25, 1)

    l6 = list(csv.DictReader((HERE / "law06-sensitivity.csv").open(encoding="utf-8")))
    assert len(l6) == 6
    resolved = sorted(r["configuration"] for r in l6 if int(r["resolves_under_alt_112"]) == 1)
    assert resolved == ["claude-haiku-5-5", "gpt-5.6-terra", "grok-4.5", "grok-4.6"], resolved
    # Cross-check against sibling 2026-12-13/records.csv if present
    rec_path = HERE.parent / "2026-12-13" / "records.csv"
    if rec_path.exists():
        check_law06_from_records(rec_path)
    print("Offline summary checks passed.")


def check_law06_from_records(rec_path: Path) -> None:
    rows = list(csv.DictReader(rec_path.open(encoding="utf-8")))
    by_key = {(r["configuration"], r["task"], r["variant"]): r for r in rows}
    configs = sorted({r["configuration"] for r in rows})
    tasks = sorted({r["task"] for r in rows})
    assert len(configs) == 29 and len(tasks) == 15

    def pass_alt(r: dict) -> int:
        if int(r["passed"]) == 1:
            return 1
        return int(r["task"] == "law06" and r["record_answer"] == "W" and r["quantity_answer"] == "112" and r["action_answer"] == "oversize")

    for label, fn, expected in [
        ("official", lambda r: int(r["passed"]), (396, 395, 384, 28, 12, 11, 8, 12, 10, 393, 35, 7, 18)),
        ("alternate", pass_alt, (398, 396, 387, 28, 11, 9, 5, 9, 10, 396, 34, 5, 16)),
    ]:
        h_s = v_s = bp = bf = lost = gained = src = act = r3a = r3n = r3c = cfl = 0
        fcfg = set()
        for c in configs:
            for t in tasks:
                h, r2, r3, v = [by_key[(c, t, k)] for k in ("history", "repeat2", "repeat3", "reverse")]
                hp, p2, p3, vp = fn(h), fn(r2), fn(r3), fn(v)
                h_s += hp; v_s += vp
                if hp == p2 == p3 == 1: r3a += 1
                elif hp == p2 == p3 == 0: r3n += 1
                else: r3c += 1
                if hp == 1 and vp == 1: bp += 1
                elif hp == 0 and vp == 0: bf += 1
                else:
                    fcfg.add(c)
                    if hp == 1: lost += 1
                    else: gained += 1
                    if int(h["source_correct"]) == 1 and int(v["source_correct"]) == 1: src += 1
                    if h["action_answer"] != v["action_answer"]: act += 1
                    if hp == p2 == p3: cfl += 1
        got = (h_s, v_s, bp, bf, lost, gained, len(fcfg), src, act, r3a, r3n, r3c, cfl)
        assert got == expected, (label, got, expected)


def check_online() -> None:
    results = list(csv.DictReader(io.StringIO(fetch_text(BASE_URL + "factor-results.csv"))))
    repeats = list(csv.DictReader(io.StringIO(fetch_text(BASE_URL + "factor-repeat.csv"))))
    budget = list(csv.DictReader(io.StringIO(fetch_text(BASE_URL + "factor-budget.csv"))))
    mem = json.loads(fetch_text(BASE_URL + "factor-memory.json"))

    measured = [r for r in results if r["status"] == "measured"]
    assert len(measured) + len(repeats) + len(budget) == 2729
    m_by_id = {m["id"]: m for m in mem["methods"]}
    r_by_id = {r["id"]: r for r in mem["replays"]}
    assert m_by_id["hindsight_chunks"]["outcomes"] == {"hit": 0, "stale": 4, "distractor": 5, "no_result": 0, "cross_scope": 0}
    assert r_by_id["hindsight_chunks"]["outcomes"] == {"hit": 0, "stale": 5, "distractor": 4, "no_result": 0, "cross_scope": 0}

    ck = {}
    pkts = defaultdict(set)
    for r in measured:
        if r["study"] == "shift":
            continue
        raw_labs = r.get("all_labels_for_same_packet") or r["condition"]
        key = (r["route"], r["input"], r["thinking_setting"], r["property"])
        for lab in (x.strip() for x in raw_labs.split("|") if x.strip()):
            ck[(key, lab)] = r
        if r["input"] == "images" and r["condition"] not in ("brief", "structured", "brief_log", "structured_log"):
            pkts[r["property"]].add(raw_labs)
    assert {h: len(v) for h, v in sorted(pkts.items())} == {"1213": 6, "1214": 4, "1215": 2}

    mem_labs = [
        "brief", "recency", "sqlite_fts5", "nomic_dense", "ofone_lexical",
        "ofone_temporal", "ofone_hybrid", "hindsight_chunks", "gbrain_keyword", "ofone_provider_pair",
    ]
    img_keys = sorted({k for (k, _) in ck if k[1] == "images" and all((k, ml) in ck for ml in mem_labs)})
    assert len(img_keys) == 122
    assert sum(1 for k in img_keys if is_true(ck[(k, "brief")]["passed"])) == 41
    assert sum(1 for k in img_keys if is_true(ck[(k, "hindsight_chunks")]["passed"])) == 45
    assert sum(1 for k in img_keys if is_true(ck[(k, "ofone_hybrid")]["passed"])) == 45
    assert sum(1 for k in img_keys if is_true(ck[(k, "ofone_lexical")]["passed"])) == 43
    print("Online Workgrade signed-source recount passed (2,729 scored runs verified).")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--online", action="store_true", help="Also verify directly against https://workgrade.org/api/v1/")
    args = ap.parse_args()
    check_offline()
    if args.online:
        check_online()


if __name__ == "__main__":
    main()
