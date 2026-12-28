# Stop Using Opus 5.6 Right Now! — Scrubbed Aggregate Data & Recount Script

Companion aggregate evidence bundle for [Stop Using Opus 5.6 Right Now!](https://www.utlyze.com/notes/stop-using-opus-5-6) (published December 25, 2026; mirror reconciled December 28, 2026).

Run the zero-dependency verifier from this directory:

```sh
python3 check.py
```

Or run the repository-wide verifier from the repository root:

```sh
python3 verify.py stop-using-opus-5-6
```

## Files

| File | Description |
|---|---|
| `fleet_census_3p7d.json` | Deduplicated 3.7-day Opus 5.6 census across 9 reachable Macs (Dec 21 12:59 MST to Dec 25 06:51 MST: 10,210 runs, 1,181,425 assistant turns, 172.10B total tokens). |
| `fleet_baseline_dec24.csv` | Single-day December 24 fleet baseline across all 13 observed model buckets (9,805 total runs; 5,996 primary Opus 5.6 runs + 2 mixed-model runs = 5,998; 2,413 Gemini 4 Neon; 134 Claude Sonnet 5.6; 41 GPT-6.3 Astra). |
| `behavior_dec24.json` | December 24 behavioral audit across 5,636 analyzed Opus 5.6 sessions (184,559 assistant turns, 7,766 overtest turns = 4.21%, 15,584 compactions, post- vs pre-compaction splits, and peer overtest rates for Gemini 4 Neon and Claude Sonnet 5.6). |
| `context_depth_buckets.csv` | All 6 active-context buckets (`0-50k`, `50k-100k`, `100k-150k`, `150k-200k`, `200k+`, `unknown`) across 26,807 logical turns (494 Opus 5.6 sessions) on the primary coordinator host. |
| `effort_levels.csv` | Per-turn reasoning effort distribution across the 26,807 logical turns on the primary coordinator host (`99.5%` high/xhigh/max; `0.45%` medium). |
| `compaction_24h.csv` | Strict 24-hour desktop runtime compaction outcomes (`68 / 497 = 13.7%` failed on Claude vs `0` on Gemini 4 Neon and `0` on GPT-6.3 Astra). |
| `delegated_coding_comparison.csv` | Three cleanly separated coding-performance pools: small Dec 24 first-pass slice (`12/16` vs `6/26`), 13x larger matched leaf coding pool (`n=556` Neon vs `n=404` Opus; `95.3%` vs `95.8%` acceptance; `p50 22.7m vs 35.5m = 1.56x`; `p90 59.7m vs 120.7m = 2.02x`), and strict-24h all-dispatcher queue (`p50 20.1m vs 38.1m = 1.90x`). |
| `board_before_after.json` | Locked Dec 25 10:05 MST internal task-board ledger comparing Dec 24 full 24h Opus 5.6 leadership against Dec 25 05:00–10:05 MST (`305 minutes` / `5.083 hours`) isolated Gemini 4 Neon execution, including intraday scorecards and attribution disclosures. |
| `external_benchmarks.csv` | Published third-party benchmark rows from Epoch AI Benchmark Hub (`https://epoch.ai/data/benchmark_data.zip`, December 2026) with exact CSV filenames, scores, standard errors, and Epoch run IDs. |
| `check.py` | Zero-dependency Python 3.9+ script that recomputes every percentage, ratio, and rate in the article and asserts exact match. |
| `SHA256SUMS` | SHA-256 checksums for every file in this bundle. |

## Scope, Privacy & Observational Limits

- **Aggregates only:** Raw session transcripts, SQLite rows, client names, internal host identifiers, personal email addresses, and account credentials are withheld to protect customer confidentiality and host security. `check.py` verifies all derived ratios, sums, and claim parity against the published aggregate tables; it cannot independently re-parse withheld raw transcripts.
- **Observational before/after comparison:** December 24 (24 hours under Opus 5.6 fleet leadership) vs December 25 05:00–10:05 MST (5 hours 5 minutes under isolated Gemini 4 Neon) reflects a live production cutover on an active backlog, not a randomized trial.
- **Confounders disclosed explicitly:**
  - Headline December 25 board XP (`2,733`) includes `975 XP` from `54` automated Grok evaluations (`66` asks, `54` tasks, `123` steps); all Neon figures isolate Gemini 4 Neon alone (`1,672 XP`, `100` verified tasks over `305 minutes` = `5.083 hours`, yielding `19.7 tasks/hr` = `8.3x` Opus's `2.38 tasks/hr` and `329 XP/hr` = `4.0x` Opus's `82.7 XP/hr`).
  - Multi-seat review failover deployed at `06:05 AM MST` cleared the single-seat queueing bottleneck that contributed to December 23–24 board lag.
  - On the small December 24 first-pass slice (`12/16` vs `6/26`), Opus drew heavier UI work and neither model passed clean on the first try; on the 13x larger matched leaf coding pool, final acceptance tied (`95.8%` vs `95.3%`).
  - Post-compaction automated flags (`77/78 = 98.7%`) comprise `76` heuristic unverified-completion-claim matches plus `1` verified fabricated policy; hand-audit of `14` direct test-exit-code contradiction candidates found `0` confirmed direct test-exit-code lies, and pre-compaction turns carried higher raw rates of drift (`0.67` vs `0.21/100`) and anal-retentive incidents (`0.53` vs `0.12/100`).
  - Context-depth bucket rates on the primary coordinator host (`26,807` turns) are reported for all six buckets (`0-50k`, `50k-100k`, `100k-150k`, `150k-200k`, `200k+`, `unknown`), including the `200k+` return to `0.13` drift / `0.17` bureaucracy per 100 turns.
- **External benchmarks:** SimpleQA Verified (`89.1%`), Furniture Assembly / 3D Spatial (`94.2%`, exact `94.17%`), and Mystery Puzzles / Mystery Logic (`98.0%`) are third-party measurements published by [Epoch AI Benchmark Hub](https://epoch.ai/benchmarks) (`https://epoch.ai/data/benchmark_data.zip`, December 2026) and are not Utlyze measurements.
