#!/usr/bin/env python3
"""Deterministic recount of all aggregate metrics for stop-using-opus-5-6.

Zero external dependencies (Python 3.9+ standard library).
Run from this directory: python3 check.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    # 1. 3.7-day fleet census
    census = json.loads((HERE / "fleet_census_3p7d.json").read_text(encoding="utf-8"))
    tok = census["tokens"]
    assert census["deduplicated_top_level_sessions"] + census["deduplicated_subagent_runs"] == census["deduplicated_total_runs"] == 10210
    assert tok["input"] + tok["output"] + tok["cache_read"] + tok["cache_create"] == tok["total"] == 172098705673
    total_b = tok["total"] / 1e9
    assert round(total_b, 2) == 172.10
    print(f"Census (3.7d, 9 Macs): {census['deduplicated_total_runs']:,} runs, {census['assistant_turns']:,} turns, {total_b:.2f}B tokens")

    # 2. Dec 24 fleet baseline
    baseline_rows = read_csv("fleet_baseline_dec24.csv")
    by_model = {r["model"]: r for r in baseline_rows}
    total_runs = sum(int(r["total_runs"]) for r in baseline_rows)
    assert total_runs == 9805
    opus_b = by_model["claude-opus-5-6"]
    neon_b = by_model["gemini-4-neon"]
    sonnet_b = by_model["claude-sonnet-5-6"]
    astra_b = by_model["gpt-6.3-astra"]
    assert int(opus_b["total_runs"]) == 5996
    assert int(neon_b["total_runs"]) == 2413
    turn_ratio = float(opus_b["mean_assistant_turns"]) / float(neon_b["mean_assistant_turns"])
    out_ratio = float(opus_b["mean_output_tokens_per_run"]) / float(neon_b["mean_output_tokens_per_run"])
    assert round(turn_ratio, 1) == 7.3
    assert round(out_ratio, 1) == 3.6
    for r in (opus_b, neon_b, sonnet_b, astra_b):
        calls = int(r["total_tool_calls"])
        errs = int(r["total_tool_errors"])
        pct = round(100.0 * errs / calls, 2)
        assert abs(pct - float(r["tool_error_rate_pct"])) <= 0.01, (r["model"], pct, r["tool_error_rate_pct"])
    print(
        f"Dec 24 baseline ({total_runs:,} runs): Opus {opus_b['mean_assistant_turns']} turns vs Neon {neon_b['mean_assistant_turns']} ({turn_ratio:.1f}x leaner), "
        f"output {float(opus_b['mean_output_tokens_per_run']):,.0f} vs {float(neon_b['mean_output_tokens_per_run']):,.0f} ({out_ratio:.1f}x leaner); "
        f"tool errors Astra {astra_b['tool_error_rate_pct']}%, Opus {opus_b['tool_error_rate_pct']}%, Neon {neon_b['tool_error_rate_pct']}%"
    )

    # 3. Dec 24 behavioral audit (4.21% denominator + compaction phase splits)
    beh = json.loads((HERE / "behavior_dec24.json").read_text(encoding="utf-8"))
    op = beh["opus_5_6_analyzed"]
    overtest_pct = 100.0 * op["overtest_turns"] / op["assistant_turns"]
    assert round(overtest_pct, 2) == 4.21
    neon_overtest = 100.0 * beh["peer_overtest_comparison"]["gemini-4-neon"]["overtest_turns"] / beh["peer_overtest_comparison"]["gemini-4-neon"]["assistant_turns"]
    sonnet_overtest = 100.0 * beh["peer_overtest_comparison"]["claude-sonnet-5-6"]["overtest_turns"] / beh["peer_overtest_comparison"]["claude-sonnet-5-6"]["assistant_turns"]
    assert round(neon_overtest, 2) == 0.00
    assert round(sonnet_overtest, 2) == 0.21
    cp = beh["compaction_phase_split"]
    assert cp["post_compaction_turns"] + cp["pre_compaction_turns"] == op["assistant_turns"]
    fab_post_pct = 100.0 * cp["automated_unverified_claim_flags_post"] / (cp["automated_unverified_claim_flags_post"] + cp["automated_unverified_claim_flags_pre"])
    corr_post_pct = 100.0 * cp["human_corrections_post"] / (cp["human_corrections_post"] + cp["human_corrections_pre"])
    viol_post_pct = 100.0 * cp["instruction_violations_post"] / (cp["instruction_violations_post"] + cp["instruction_violations_pre"])
    assert round(fab_post_pct, 1) == 98.7
    assert round(corr_post_pct, 1) == 79.1
    assert round(viol_post_pct, 1) == 74.7
    print(
        f"Dec 24 behavior ({op['sessions']:,} sessions, {op['assistant_turns']:,} turns): "
        f"overtest {op['overtest_turns']:,}/{op['assistant_turns']:,} = {overtest_pct:.2f}% "
        f"(Neon {neon_overtest:.2f}%, Sonnet 5.6 {sonnet_overtest:.2f}%); "
        f"post-compaction flags {fab_post_pct:.1f}% (77/78), corrections {corr_post_pct:.1f}% (87/110), violations {viol_post_pct:.1f}% (145/194)"
    )

    # 4. Primary coordinator host context-depth buckets & effort levels
    buckets = {r["context_bucket"]: r for r in read_csv("context_depth_buckets.csv")}
    total_bucket_turns = sum(int(r["turns"]) for r in buckets.values())
    assert total_bucket_turns == 26807
    under_100k_turns = int(buckets["0-50k"]["turns"]) + int(buckets["50k-100k"]["turns"])
    under_100k_drift = int(buckets["0-50k"]["diversion_drift"]) + int(buckets["50k-100k"]["diversion_drift"])
    under_100k_fab = int(buckets["0-50k"]["fabrication_hallucination"]) + int(buckets["50k-100k"]["fabrication_hallucination"])
    under_100k_bur = int(buckets["0-50k"]["anal_retentive"]) + int(buckets["50k-100k"]["anal_retentive"])
    assert under_100k_turns == 7328
    assert under_100k_drift == 0 and under_100k_fab == 0
    assert round(100.0 * under_100k_bur / under_100k_turns, 2) == 0.05

    b100 = buckets["100k-150k"]
    b150 = buckets["150k-200k"]
    r100_bur = round(100.0 * int(b100["anal_retentive"]) / int(b100["turns"]), 2)
    r100_corr = round(100.0 * int(b100["user_correction"]) / int(b100["turns"]), 2)
    r150_drift = round(100.0 * int(b150["diversion_drift"]) / int(b150["turns"]), 2)
    r150_bur = round(100.0 * int(b150["anal_retentive"]) / int(b150["turns"]), 2)
    r150_corr = round(100.0 * int(b150["user_correction"]) / int(b150["turns"]), 2)
    corr_mult = round(r150_corr / r100_corr, 1)
    assert (r100_bur, r100_corr) == (0.01, 0.05)
    assert (r150_drift, r150_bur, r150_corr, corr_mult) == (1.62, 1.13, 0.21, 4.2)

    eff = {r["effort"]: int(r["turns"]) for r in read_csv("effort_levels.csv")}
    assert sum(eff.values()) == 26807
    high_plus_pct = 100.0 * (eff["xhigh"] + eff["max"] + eff["high"]) / 26807
    med_pct = 100.0 * eff["medium"] / 26807
    assert round(high_plus_pct, 1) == 99.5
    assert round(med_pct, 2) == 0.45
    print(
        f"Context depth ({total_bucket_turns:,} turns; {high_plus_pct:.1f}% high/xhigh/max): "
        f"<100k ({under_100k_turns:,}) 0.00 drift / 0.00 fab / 0.05 bur; "
        f"100k-150k ({int(b100['turns']):,}) 0.00 drift / {r100_bur:.2f} bur / {r100_corr:.2f} corr; "
        f"150k-200k ({int(b150['turns']):,}) {r150_drift:.2f} drift / {r150_bur:.2f} bur / {r150_corr:.2f} corr ({corr_mult:.1f}x)"
    )

    # 5. 24-hour compaction failures
    comp = {r["runtime_family"]: r for r in read_csv("compaction_24h.csv")}
    cl_c = comp["claude"]
    assert int(cl_c["failed_compactions"]) + int(cl_c["completed_compactions"]) == int(cl_c["settled_compactions"]) == 497
    cl_fail_pct = 100.0 * int(cl_c["failed_compactions"]) / int(cl_c["settled_compactions"])
    assert round(cl_fail_pct, 1) == 13.7
    assert int(comp["gemini-4-neon"]["failed_compactions"]) == 0
    assert int(comp["gpt-6.3-astra"]["failed_compactions"]) == 0
    print(f"24h compactions: Claude 68/497 ({cl_fail_pct:.1f}%) failed vs 0 Neon, 0 Astra")

    # 6. Delegated coding comparisons
    dc = {(r["pool"], r["model"]): r for r in read_csv("delegated_coding_comparison.csv")}
    fp_op = dc[("dec24_first_pass_slice", "claude-opus-5-6")]
    fp_ne = dc[("dec24_first_pass_slice", "gemini-4-neon")]
    fp_op_pct = 100.0 * int(fp_op["broken_runs"]) / int(fp_op["reviewed_runs"])
    fp_ne_pct = 100.0 * int(fp_ne["broken_runs"]) / int(fp_ne["reviewed_runs"])
    assert round(fp_op_pct, 1) == 75.0 and round(fp_ne_pct, 1) == 23.1
    assert round(fp_op_pct / fp_ne_pct, 1) == 3.2

    ml_op = dc[("matched_leaf_coding_pool", "claude-opus-5-6")]
    ml_ne = dc[("matched_leaf_coding_pool", "gemini-4-neon")]
    acc_op = 100.0 * int(ml_op["accepted_or_clean_runs"]) / int(ml_op["reviewed_runs"])
    acc_ne = 100.0 * int(ml_ne["accepted_or_clean_runs"]) / int(ml_ne["reviewed_runs"])
    p50_mult = float(ml_op["p50_minutes"]) / float(ml_ne["p50_minutes"])
    p90_mult = float(ml_op["p90_minutes"]) / float(ml_ne["p90_minutes"])
    assert round(acc_op, 1) == 95.8 and round(acc_ne, 1) == 95.3
    assert round(p50_mult, 2) == 1.56 and round(p90_mult, 2) == 2.02

    ad_cl = dc[("all_dispatcher_strict_24h", "claude")]
    ad_ne = dc[("all_dispatcher_strict_24h", "gemini-4-neon")]
    ad_p50_mult = float(ad_cl["p50_minutes"]) / float(ad_ne["p50_minutes"])
    assert round(ad_p50_mult, 2) == 1.90
    print(
        f"Delegated coding: small slice {fp_op_pct:.1f}% vs {fp_ne_pct:.1f}% ({fp_op_pct/fp_ne_pct:.1f}x); "
        f"matched leaf ({ml_ne['succeeded_runs']} vs {ml_op['succeeded_runs']}) acceptance {acc_op:.1f}% vs {acc_ne:.1f}%, "
        f"speed p50 {ml_ne['p50_minutes']}m vs {ml_op['p50_minutes']}m ({p50_mult:.2f}x), "
        f"p90 {ml_ne['p90_minutes']}m vs {ml_op['p90_minutes']}m ({p90_mult:.2f}x); "
        f"all-dispatcher p50 {ad_ne['p50_minutes']}m vs {ad_cl['p50_minutes']}m ({ad_p50_mult:.2f}x)"
    )

    # 7. Task-board before & after (consistent 24h vs 5h 05m = 5.0833h denominator)
    bd = json.loads((HERE / "board_before_after.json").read_text(encoding="utf-8"))
    o = bd["opus_dec24"]
    n = bd["neon_dec25_isolated"]
    o_hrs = o["elapsed_minutes"] / 60.0
    n_hrs = n["elapsed_minutes"] / 60.0
    assert o_hrs == 24.0
    assert abs(n_hrs - (5.0 + 5.0 / 60.0)) < 1e-9

    o_thr_pct = 100.0 * o["threads_closed"] / o["threads_total"]
    o_tk_pct = 100.0 * o["tasks_done"] / o["tasks_total"]
    o_sp_pct = 100.0 * o["steps_done"] / o["steps_total"]
    o_asks_pt = o["human_asks"] / o["tasks_done"]
    o_evs_pt = o["board_events"] / o["tasks_done"]
    o_xp_hr = o["xp"] / o_hrs
    o_tk_hr = o["tasks_done"] / o_hrs

    n_thr_pct = 100.0 * n["threads_closed"] / n["threads_total"]
    n_tk_pct = 100.0 * n["tasks_done"] / n["tasks_total"]
    n_sp_pct = 100.0 * n["steps_done"] / n["steps_total"]
    n_asks_pt = n["human_asks"] / n["tasks_done"]
    n_evs_pt = n["board_events"] / n["tasks_done"]
    n_xp_hr = n["xp"] / n_hrs
    n_tk_hr = n["tasks_done"] / n_hrs

    tk_rate_mult = n_tk_pct / o_tk_pct
    tk_hr_mult = n_tk_hr / o_tk_hr
    thr_mult = n["threads_closed"] / o["threads_closed"]
    asks_mult = o_asks_pt / n_asks_pt
    xp_hr_mult = n_xp_hr / o_xp_hr

    assert round(o_thr_pct, 1) == 4.5
    assert round(o_tk_pct, 1) == 21.9
    assert round(o_sp_pct, 1) == 39.0
    assert round(o_asks_pt, 2) == 2.72
    assert round(o_evs_pt, 1) == 20.3
    assert round(o_xp_hr, 1) == 82.7

    assert round(n_thr_pct, 1) == 32.7
    assert round(n_tk_pct, 1) == 61.0
    assert round(n_sp_pct, 1) == 73.6
    assert round(n_asks_pt, 2) == 0.60
    assert round(n_evs_pt, 2) == 2.74
    assert round(n_xp_hr) == 329
    assert round(tk_rate_mult, 1) == 2.8
    assert round(tk_hr_mult, 1) == 8.3
    assert round(thr_mult, 1) == 8.0
    assert round(asks_mult, 1) == 4.5
    assert round(xp_hr_mult, 1) == 4.0
    print(
        f"Board before/after (24.0h vs 5h 05m = {n_hrs:.3f}h): "
        f"threads {o['threads_closed']}/{o['threads_total']} ({o_thr_pct:.1f}%) -> {n['threads_closed']}/{n['threads_total']} ({n_thr_pct:.1f}%, {thr_mult:.0f}x); "
        f"tasks {o['tasks_done']}/{o['tasks_total']} ({o_tk_pct:.1f}%) -> {n['tasks_done']}/{n['tasks_total']} ({n_tk_pct:.1f}%, {tk_rate_mult:.1f}x rate, {tk_hr_mult:.1f}x/hr); "
        f"asks/task {o_asks_pt:.2f} -> {n_asks_pt:.2f} ({asks_mult:.1f}x less); "
        f"XP/hr {o_xp_hr:.1f} -> {n_xp_hr:.0f} ({xp_hr_mult:.1f}x)"
    )

    # 8. External benchmarks (Epoch AI Benchmark Hub)
    ext = {(r["benchmark"], r["model_version"]): r for r in read_csv("external_benchmarks.csv")}
    sqa = float(ext[("SimpleQA Verified", "claude-opus-5-6_max")]["mean_score"]) * 100.0
    spa = float(ext[("Furniture Assembly", "claude-opus-5-6_max")]["mean_score"]) * 100.0
    mys = float(ext[("Mystery Puzzles", "claude-opus-5-6_max")]["mean_score"]) * 100.0
    assert round(sqa, 1) == 89.1
    assert round(spa, 1) == 94.2
    assert round(mys, 1) == 98.0
    print(f"Epoch AI Benchmark Hub (Opus 5.6): SimpleQA Verified {sqa:.1f}%, Furniture Assembly (3D Spatial) {spa:.1f}%, Mystery Puzzles (Mystery Logic) {mys:.1f}%")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
