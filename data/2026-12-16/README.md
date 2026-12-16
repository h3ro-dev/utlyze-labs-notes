# Utlyze Labs | December 16, 2026

This directory holds our verification script (`check.py`, MIT license) and compact derived summary tables for two December 16, 2026 publications:

1. **[Nine single-note memory lookups couldn’t beat running the prompt twice](../../notes/single-note-memory-lookups-vs-repeat-noise.md)** — reanalysis of Workgrade's completed, Ed25519-signed three-hotel matched-shifts study (`2,729` scored runs).
2. **[December 16, 2026 disclosure addendum on `one-less-correct-answer-23-changes`](../../notes/one-less-correct-answer-23-changes.md)** — alternate-reading sensitivity check on order `law06` (`102` vs. `112` pages) over the unchanged December 13 `records.csv`.

## License & primary source notice

- **Scripts and derived summary tables in this directory:** MIT License (Utlyze Labs).
- **Underlying Workgrade `matched-shifts` study files:** Published by Workgrade at [workgrade.org/factors/](https://workgrade.org/factors/) with a signed receipt at [factor-receipt.json](https://workgrade.org/api/v1/factor-receipt.json). Note that [workgrade.org/datasets/matched-shifts/](https://workgrade.org/datasets/matched-shifts/) states no separate open license for the raw study files; accordingly, this directory does not redistribute raw `matched-shifts` files under an open-data license and instead verifies against Workgrade's live public API when run with `--online`.
- Utlyze operates Workgrade, builds ofONE, and uses Hindsight internally.

## Recount the results

Using Python 3.9 or later (standard library only):

```sh
cd data/2026-12-16
shasum -a 256 -c SHA256SUMS
python3 check.py
python3 check.py --online
```

`python3 check.py` verifies the derived summary tables and recounts `law06` offline against `../2026-12-13/records.csv`. Adding `--online` fetches Workgrade's live `factor-results.csv`, `factor-repeat.csv`, `factor-budget.csv`, and `factor-memory.json` and independently reproduces every headline count.

## Files

- **`checkpoint-memory-summary.csv`** — The 10 primary 1 p.m. checkpoint methods (`No lookup` plus 9 single-note `top_k=1` lookup policies) on the `122` common image jobs (`40` on Hotel 1 `1213`, `41` on Hotel 2 `1214`, `41` on Hotel 3 `1215`), with primary retrieval hit/stale/distractor/no-result counts out of 9 queries, baseline packet-sharing counts, and repeat-calibrated counts on the `93` repeat-enrolled image jobs.
- **`change-order-summary.csv`** — Exploratory follow-up comparisons attaching the three missing 10:30 change orders (`brief` vs. `brief_log` on `123` image pairs; `structured` vs. `structured_log` on `122` image pairs; `brief_log` vs. `structured_log`; plus text-transcription rows and `93`-job repeat calibration).
- **`law06-sensitivity.csv`** — All six `law06` rows in `records.csv` that flipped on reversal or varied across original-order repeats: three alternate-reading flips (`claude-haiku-5-5`, `grok-4.5`, `grok-4.6`), one alternate-reading repeat inconsistency (`gpt-5.6-terra`), and two genuine misses under both readings (`deepseek-v4.1-flash-1017-iq2-xxs` returning `117`, and `qwen4-35b-a3b-obliterated` returning record `none`, empty quantity, and action `ask`).
