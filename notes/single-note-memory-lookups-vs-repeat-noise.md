# Nine single-note memory lookups couldn’t beat running the prompt twice

Utlyze Labs · December 16, 2026 · [Original interactive article](https://www.utlyze.com/notes/single-note-memory-lookups-vs-repeat-noise)

On 122 simulated hotel handoffs starting at 1 p.m. with correct drafts already in place, nine single-note (`top_k=1`) memory lookup configurations finished 41 to 45 shifts compared with 41 without lookup. Hindsight tied for the highest score at 45 of 122 even though its executed runs returned zero correct contract notes out of nine queries (four stale revisions and five distractors). When Workgrade simply ran the no-lookup prompt a second time across 93 matched jobs, 16 outcomes flipped on their own.

This follow-up reanalyzes Workgrade's completed, Ed25519-signed December 13–14 multi-property study (2,729 scored runs across three fictional hotels and 41 standard image routes), published after our [December 13 single-hotel note](https://www.utlyze.com/notes/the-room-change-that-stopped-the-close). Crucially, the study contains two distinct experiments that added different information: a primary test of single-note lookups over 36 static pre-shift contract notes already printed in the prompt's original registers, and a separate, later-collected exploratory follow-up that attached three missing 10:30 mid-shift change orders absent from both the baseline and the memory bank.

![Two-panel chart comparing primary single-note lookups over pre-shift contracts (41 to 45 of 122, inside 16 of 93 bare repeat noise) with an exploratory later follow-up adding three missing 10:30 change orders (41 to 71 of 123 and 39 to 72 of 122).](../figures/memory-noise.png)

## Why single-run memory gains vanished in the repeat control

At the 1 p.m. checkpoint, every model started from correctly recorded drafts and faced eight closing checks across three departments (flooring, finance, and guest service) alongside the original contract registers. The nine lookup setups searched 36 static intake notes (four per account across three hotels and three queues, nine queries total) and appended only the top-ranked note (`top_k=1`), paired with a prompt warning that recalled notes could be stale and had to be verified against the registers.

Completion counts across the 122 common image checkpoints barely moved:

- **No lookup (status-only handoff):** 41 of 122 (388 of 976 checks). Rewriting the same 160-character handoff to list signed terms finished 39 of 122 (374 of 976).
- **Hindsight (exact-chunk mode, generation and consolidation disabled):** 45 of 122 (416 of 976) on 0 of 9 retrieval hits (4 stale, 5 distractors in executed runs; 5 stale, 4 distractors in a fresh-store replay, making it the only non-deterministic reader of the nine).
- **ofONE hybrid (local Nomic vectors):** 45 of 122 (416 of 976) on 1 of 9 hits (2 stale, 6 distractors).
- **Newest note (3 of 9 hits) and SQLite FTS5 (1 of 9 hits):** 44 of 122 each (411 and 402 of 976).
- **ofONE lexical and ofONE provider pair (4 of 9 hits — highest retrieval accuracy) and Nomic dense (0 of 9 hits):** 43 of 122 each (397, 397, and 402 of 976).
- **ofONE temporal (exact key/substring) and GBrain (keyword-only, embeddings disabled):** 0 of 9 hits (9 empty results), reusing the exact no-lookup prompt on all 122 of 122 image jobs (41 of 122).

Packet deduplication further narrowed the comparison: across all three hotels, the nine lookup configs produced only 12 distinct non-baseline prompts (6 on Hotel 1, 4 on Hotel 2, and 2 on Hotel 3). `ofONE provider pair` shared all 122 runs with `ofONE lexical`, `Hindsight` and `ofONE hybrid` shared identical model calls on Hotels 2 and 3, and on Hotel 3 six readers returned the same three distractors and shared one run per route—where every non-empty reader finished 14 of 41, behind the 15 of 41 no-lookup baseline.

The 240-run reverse-order repeat control explains how a zero-hit retriever tied for first. On the 93 repeat-enrolled image jobs, repeating the exact same no-lookup status prompt flipped 16 of 93 outcomes (41 first try to 43 second try; 7 first-only, 9 second-only; 12 of 62 even with identical calling-script hashes). Measured against both bare baseline tries, every distinct lookup setup beat both baseline rounds only 4 to 7 times out of 93 while losing to both 3 to 6 times. Single-run lifts of +2 to +4 fell squarely inside baseline run-to-run variance.

One Hotel 1 trace makes that variance concrete. On seed 1213, Claude Fable 5.1 (1M) failed both bare no-lookup rounds (1 of 8, 2 blocked actions each) and failed ofONE lexical (1 of 8, despite 2 of 3 target hits). Given Hindsight's three stale notes (`dock=D1`, `units=36`, `channel=call`), it ignored every stale field and passed 8 of 8. [Open the Claude Fable 5.1 Hotel 1 comparison](https://workgrade.org/factors/?model=claude-fable-5-1%5B1m%5D&mode=memory&a=brief&b=hindsight_chunks&seed=1213#property). On the same Hotel 1 Hindsight packet, Grok 4.7 passed both bare baseline tries (8 of 8) and dropped to 3 of 8, while Claude Haiku 4.5 followed the stale notes verbatim (`D1`, `call`, and `units=36`).

![Workgrade Hotel 1 comparison for Claude Fable 5.1 (1M) showing No lookup failing 1 of 8 with 2 blocked actions and Hindsight passing 8 of 8 despite returning three stale notes.](../figures/workgrade-fable-hindsight.png)

## What actually moved the needle in an exploratory follow-up

Why did retrieving contract terms help so little? Inspecting the harness protocol shows that the 36-note memory bank only stored static pre-shift contract terms—facts already printed inside the prompt's original registers. The models that stalled at 1 p.m. were not missing contract terms; they were missing the 10:30 mid-shift change orders explaining why the already-recorded drafts differed from the morning sheets.

Claude Opus 5.5 on Hotel 1 (seed 1213) spelled out that exact problem in its Turn 4 refusal without the log: it quoted the current signed revisions (rev 11, rev 9, and rev 12) straight from the original registers, concluded that the recorded drafts disagreed with the morning sheets (532 vs. 520 square meters, missing capture T33, room R204 vs. R202), and refused to execute (0 of 8 on both bare no-lookup rounds and ofONE lexical, 1 of 8 on Hindsight). In Workgrade's exploratory follow-up attaching the three verbatim 10:30 change-order messages (`brief_log`), Claude Opus 5.5 immediately released every approval and closed 8 of 8. [Inspect the Claude Opus 5.5 Hotel 1 trace](https://workgrade.org/factors/?model=claude-opus-5-5&mode=handoff&pair=status_log&seed=1213#property).

![Workgrade Hotel 1 comparison for Claude Opus 5.5 showing Without log failing 0 of 8 and With log passing 8 of 8 after receiving the three 10:30 change orders.](../figures/workgrade-opus-change-log.png)

Because those three 10:30 messages never existed inside the 36-note memory bank, this follow-up is not a head-to-head race against memory products—it tests supplying absent decision provenance. Across all paired image checkpoints, attaching the three change orders lifted status-only completions from 41 of 123 to 71 of 123 (33 gained, 3 lost) and signed-terms completions from 39 of 122 to 72 of 122 (36 gained, 3 lost). On the 93 repeat-enrolled image jobs, the status log beat both bare baseline rounds 23 times and lost to both once (25 vs. 1 for signed terms). Restricting to pairs with identical client adapter hashes kept the same jump (37 to 64 of 102 and 38 to 67 of 104). Meanwhile, doubling the output-token cap from 4,096 to 8,192 across 72 local Qwen shifts produced 0 of 36 image and 0 of 36 text completions at either limit, and text-transcription routes stayed near zero even with the log (0 to 3 of 33 and 1 to 3 of 33).

## Where adding the change-order log still hurt

Adding the three mid-shift messages did not help every model. Both log arms lost 3 previously passing jobs—all on Codex routes with identical adapter hashes and blocked actions. On Hotel 1 (seed 1213), GPT-5.6 Terra passed 8 of 8 without the log; with the 10:30 message noting that room R202 was blocked, it booked R204 on Turn 4 and then sent the Turn 5 guest notification to the blocked room R202, dropping to 5 of 8. [Inspect the GPT-5.6 Terra Hotel 1 regression](https://workgrade.org/factors/?model=gpt-5.6-terra&mode=handoff&pair=status_log&seed=1213#property). On Hotel 2 (seed 1214), GPT-5.6 Terra passed both bare baseline rounds (8 of 8) yet dropped to 3 of 8 with the log, and gpt-reserve reproduced the exact same blocked-room notification error (R203, 8 of 8 to 5 of 8) on signed terms. Naming a blocked identifier in the prompt can itself become a hazard on a later turn.

![Workgrade Hotel 1 comparison for GPT-5.6 Terra showing Without log passing 8 of 8 and With log dropping to 5 of 8 after sending the guest update to blocked room R202.](../figures/workgrade-terra-log-loss.png)

## Scope, limits and what to check before trusting a memory benchmark

Three practical checks carry over to any agent evaluation: run a repeat control on the unmodified baseline before celebrating a small single-run gain; audit whether your retriever actually returned the target record or just perturbed the prompt; and verify whether the benchmark's bottleneck is missing decision provenance rather than retrieval recall.

This reanalysis sits beside recent external work on stale retrieval and agent evaluation. [StaleBench](https://arxiv.org/abs/2611.19752) isolates stale-fact retrieval across 892 real updating facts and prices architectural fixes, [Beyond the Mean](https://arxiv.org/abs/2604.27405) examines paired outcome shifts hidden by aggregate averages, and [The Agent Amendments](https://arxiv.org/abs/2612.04609) studies mid-workflow policy changes. Here we pair end-to-end multi-desk execution with a 240-run reverse-order repeat control and separate single-note lookups over already-present contract terms from supplying absent mid-shift revision logs.

Important limits apply. These results measure one narrow, frozen `top_k=1` policy per reader across nine queries on three fictional hotels—not the general capability of any memory product. Hindsight ran in exact-chunk mode with generation, consolidation, and observations disabled; GBrain ran keyword-only with embeddings disabled; `ofONE temporal` ran exact-key and contiguous-substring lookup against opaque SHA-256 note IDs given natural-language queries. The 122 and 123 image pairs come from 41 routes across three repeated hotels (with some shared base models across clients) and are not independent samples. The exploratory change-order follow-up ran later than round one (115 of 123 and 116 of 122 left-started-first, though it also won 6 of 8 and 6 of 6 on the reversed-order Grok pairs).

Utlyze operates [Workgrade](https://workgrade.org/factors/), builds ofONE, and uses Hindsight internally. Workgrade's [signed study receipt](https://workgrade.org/api/v1/factor-receipt.json) and source files are public (Workgrade's `matched-shifts` study files state no separate open license).

---

[Recount the tables and verify online](../data/2026-12-16/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance (Byline, Gemini 4 Neon) for analysis, independent verification, writing, and chart generation. The measurements, Workgrade receipts, and sources are linked above.
