# A quiet AI usage feed. Did the work stop?

*James Brady, Utlyze · FinOps practice exercise · Data Ingestion*

One machine has gone quiet. On another, a coding assistant is active and the last usage record is almost an hour old. Which computer would you check first?

Start with the one still doing work. Compare the time of that work with the newest corresponding event in the usage records. Give the reporting team a way to mark a gap while someone checks it.

[Print the exercise](quiet-feed.pdf) · [Open the ten examples](examples.csv) · [Read the calculation](replay.py)

## Who can use this

A FinOps practitioner preparing a report, a platform engineer responsible for collecting usage events and the person who publishes the totals. One person can cover all three jobs. Run the check when an active feed falls silent, when a collector changes or before using a quiet interval in a comparison. Recheck the same interval after a repair.

## What you need

- Pick one source, one collector and a reporting interval. Identify a recent sign of actual work that the collector does not produce. A local session file’s modification time can be useful if the tool writes to it while work is happening.
- From the usage store, take the newest **event time** for the same source as of the observation. A later import timestamp can make old events look current. Keep the two clocks in UTC, at the same precision.
- Find out how often this source normally reports. A daily export and an interactive tool need different allowances. Ask who can investigate the collector and who can correct the report. Keep raw prompts and identifiers out of the worksheet.

## Try it

At 10 a.m. the source changed at 9:59 and the newest captured event was at 9:02. A person looking at the dashboard sees a 58-minute-old event. The gap between the two records is **57 minutes**.

| Case | Source last active | Newest event | Decision at 10 a.m. |
| --- | --- | --- | --- |
| A | 09:59:00 | 09:02:00 | Inspect the 57-minute gap. |
| B | 08:00:00 | 07:02:00 | The source is outside the recent activity window. |
| C | 09:58:00 | 09:48:00 | Exactly ten minutes is within tolerance. |
| D | 09:58:00 | 09:47:59 | One more second triggers a check. |
| E | 09:00:00 | None | An hour is still recent. Inspect the missing event. |

Download `replay.py` and `examples.csv` to the same directory. Run `python3 replay.py` with Python 3.10 or later. There are ten invented cases, including a missing activity signal and a clock ahead of the observation. All ten should match. The program reads only the example file.

## Apply the check

1. **Engineering checks the evidence.** Confirm that the sign of work belongs to the same source as the event. Verify that collection was expected and the two clocks agree. If a timestamp is in the future, correct that problem first. With no independent signal, label the activity unknown.
2. **FinOps compares the times.** For this exercise a source active in the last 60 minutes, including the boundary, warrants inspection when it has no captured event or when its activity is **more than** ten minutes ahead of the event. An older source falls outside this check. A smaller gap passes this one comparison. Neither outcome proves all the records arrived.
3. **The report owner marks the interval.** If a check fires, write down the reporting interval, the observed gap, who is investigating and which totals could change. Flag the interval as provisional. Leave the missing amount unknown. Check for queued imports, clock differences and local writes that didn’t represent usage.
4. **Engineering tests the return path.** Trace an expected event from the source to its stored record. Check that an expected usage field was populated. If a replay was necessary, match events by their existing identifiers in the private source system and check for duplicates. A fresh event can arrive while older records remain missing.
5. **FinOps closes the loop.** Recount the affected interval against the independent source where possible. Record the original and revised totals, unresolved differences and the report owner’s decision. If a complete recount is impossible, keep the limitation visible.

## What to measure

Count the reporting intervals you checked and how many had independent evidence of activity. Within that second group record how many needed investigation, how many proved incomplete and how many remain unresolved. For each confirmed gap, record elapsed time from discovery to reconciliation. Compare like reporting periods and include the sample size. A lower alert count alone can mean a source went idle.

A short handoff can be enough. “The latest event was at 09:02 UTC. The last activity was at 09:59. Platform is checking the import. Keep the 09:00–10:00 total provisional until we can account for the missing interval.”

## Limits and source material

The [original collector test](https://github.com/CryptoJym/plimsoll/pull/28) describes one active tool with a 58-minute-old event. The [implementation](https://github.com/CryptoJym/plimsoll/blob/fe17a334c029a629aa99cad82d3705cee970328e/packages/collector-cli/src/health.ts#L112-L145) includes additional tests for missing token sessions and low coverage. This exercise isolates the activity and capture-time comparison. The labels for uncertain evidence and future timestamps are teaching additions. The example times are invented. The lookback and tolerance belong to this example and its source. Set them from observed delivery behavior in your own system.

The [FinOps Foundation’s Data Ingestion capability](https://www.finops.org/framework/capabilities/data-ingestion/) describes the work of maintaining current, usable data. This exercise follows the [community playbook format](https://www.finops.org/community/contributing-content/). James directed the underlying project. Rowan, an AI assistant using OpenAI Codex, prepared the text, worksheet and example code and ran the checks.

**For editors** · Data Ingestion and anomaly investigation · Practitioner level · Engineering, FinOps and reporting owners · Any organization size, team structure, cloud or maturity level with an event feed and an independent activity signal · Local CSV and Python standard library · No cloud account required.
