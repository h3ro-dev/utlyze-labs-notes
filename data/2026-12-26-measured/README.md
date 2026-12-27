# What changed at Utlyze

[Browse the measurements](https://www.utlyze.com/labs/measured) · [Read the search study](https://www.utlyze.com/notes/when-search-loses) · [Methods and limits](#other-paired-checks)

Run `python3 -B check.py` with Python 3.10 or later. It uses the standard library and works offline. It counts wins from the recorded pairs, rebuilds the generated target sets and checks the other tables. Compare with [the saved recount](recount.txt). A checksum file covers the distributed inputs.

## Search with and without an index

We tested one internal index against ripgrep 15.2.0 on three Macs. We asked for the set of files containing a literal, ignoring case. Both tools read local files. The indexed tool looks up candidates and checks their contents. Each cell represents a different process invocation. The files stayed fixed.

- [searches.csv](searches.csv) records each timed pair. Milliseconds start just before launching the process and end after collecting its output. Parsing, sorting, checking and hashing the returned paths happen outside the timer. Each tool went first twice per query. The order of queries was shuffled in each round. An index win means strictly less elapsed time. A column records equality of the complete sets. Each hash covers sorted, newline-terminated paths relative to the test directory.
- [machines.csv](machines.csv) gives the file count, data bytes, index bytes and setup times per machine and collection. Add the file walk and build once to the sum of all indexed queries when comparing a whole batch. We exclude preparation of the data, correctness checks and warm-ups on both sides. A single query on a new tree would bear the whole setup cost.
- [snapshots.json](snapshots.json) records the versions, file counts and content digests. The same binary ran on all three machines. The test measures a local command on a warm machine. Other work was running. Cache state, filesystem differences and load were uncontrolled. These are repeated timings on specific inputs. They do not estimate an hourly saving, a performance ranking of chips or a production success rate.
- For the source test, we selected 1,427 regular text files (21,667,074 bytes) from [BORG](https://github.com/h3ro-dev/borg), [User Lab](https://github.com/h3ro-dev/user-lab) and [Plimsoll](https://github.com/CryptoJym/plimsoll). [source_search.py](source_search.py) specifies the extensions, file-size limit of 1 MiB, exclusion of symlinks and binary files, and 24 fixed ASCII queries. Each got one warm-up and four timed rounds per Mac. Ripgrep used ASCII case folding. Python independently checked every result against the bytes of every file.
- [search_study.py](search_study.py) made 8,192 files of 8,192 bytes each. It inserted six different identifiers at each of seven match counts. We warmed up one term per count, then ran four rounds per Mac. All fixture text was ASCII. Ripgrep used its normal case folding. Each tool had to return the expected number of distinct filenames and both sets had to match.

To rebuild the source checks, put clean Git checkouts named `borg`, `user-lab` and `plimsoll` in one folder at the commits in [snapshots.json](snapshots.json). Run `python3 -B check.py --trees /path/to/folder`. It verifies commit IDs, content digests and every file-set fingerprint against an independent scan. No files in the checkouts are changed.

We publish the two timing harnesses for inspection. Rerunning the exact timings requires Utlyze’s internal index executable. The CSV recount, fixture reconstruction and independent source checks work without it. The published hashes identify recorded results. They cannot replay the wall clock.

### Why two terms can take different paths

[candidates.csv](candidates.csv) comes from a separate **untimed** replay on the same snapshots. A diagnostic build counted distinct paths reaching the final file check. We used a fresh index built by the original executable. Independently, we split each file into 64 KiB pieces, extending each by up to 256 bytes across the next boundary. For every term we counted files with all its overlapping three-character sequences in one such piece, in any positions. This check matched the candidate counts for all 24 terms. Use `--trees` to repeat it. The term `agent` passed 620 files to the final check. Only 255 contained the term. For `queue`, 227 of 228 candidates matched. These figures help explain why result counts alone are poor predictors of cost. No individual timing component was isolated.

The [22-measure index](measures.csv) links each comparison to a source. Some are different views of the same experiment. The percentages in that table use the denominator given in the row. Decimal MB and binary GiB are labeled separately.

## Other paired checks

These tables use anonymous row numbers. They let you check the counts. Underlying media, production logs and private runtimes stay with Utlyze. All dates are in 2026, Mountain time.

| File | What the rows count | What the comparison leaves open |
| --- | --- | --- |
| [standby.csv](standby.csv) | Dec 13. Two replica sizes in both orders. We combined two size walks and simplified listing. Seconds include only listing and sizing. | The host was busy. One larger replica set changed mid-run. The separate stable-only recount drops that pair. No network copy was timed. |
| [browser.csv](browser.csv) | Dec 18. One run of each version with 44 disposable browser profiles and one stale lock. Skip profiles without a lock before checking processes. | A single cleanup test, with no browser page-load measurement. |
| [checkouts.csv](checkouts.csv) | Dec 21. Free bytes at the start and end of two file-sharing passes on one APFS volume. The first reading precedes both passes. The final reading follows both. | Other writes can move free space. Six paths overlapped, so we do not add per-tree private bytes to the volume reading. Writes can allocate new blocks. |
| [callbacks.csv](callbacks.csv) | Dec 26. Two versions saw the same four simulated failure types and zero through seven refusals. We counted an accepted return, checked payload identity between retries and recorded a single observation per version. | The schedule includes four easy cases and four past the retry limit. A fake clock and fake transport cannot establish real delivery rates. |
| [inbox.csv](inbox.csv) | Dec 26. In an isolated message store, reclaim expired read receipts, then retry each of 32 sends and acknowledgments. Message IDs matched and the database integrity check passed. | Serialized receipt bytes differ from disk blocks. No live storage measurement. |
| [decisions.csv](decisions.csv) | Dec 20 and Dec 26 versions. Six negative examples and five requiring attention, including two identified by a label alone. | Eleven deliberately chosen examples. No inference about real interruption frequency. |
| [memory.csv](memory.csv) | Recount on Dec 26 of [84 held-out synthetic examples](https://www.utlyze.com/notes/jev-memory-filter). A one means include the note. The approved label is in the useful column. | A selected test set of 40 useful and 44 unnecessary notes. No production retrieval claim. |
| [context.csv](context.csv) | Sep 16. Three checks of the same snapshot of three feeds. Input and summary bytes count two different views. | The summary leaves detail out. It is a partial view, and the three readings are repeats. |
| [endings.csv](endings.csv) | Oct 29 exports rechecked Dec 26. We decoded a matched 3.8-second window after narration at 48 kHz stereo and measured RMS relative to full scale. A pass requires at most −60 dBFS. A silence flag means all decoded samples were zero. We compared compressed video streams, frame counts and duration. | The 36 files include alternate versions. The check says nothing about sound outside those windows or viewer preference. |
| [artwork.csv](artwork.csv) | Aug 11. Summed source-referenced PNGs and their WebP replacements. The file sizes are in bytes. | Sixteen replacements changed dimensions. The original assets remained. Network timing and page experience were unmeasured. |
| [layout.csv](layout.csv) | Sep 3. Paired horizontal overflow in CSS pixels for four pages at 320, 390, 768 and 1,440 pixels. | Saved development-browser readings. We did not measure usage or sales. |

Utlyze operates the systems and conducted the tests. The illustrated collection links earlier case studies to their own scopes and sources. Please include the conditions and sample size if you cite a result.
