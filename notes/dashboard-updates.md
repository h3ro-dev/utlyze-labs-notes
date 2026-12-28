# The dashboard said 50. Then it said 50 again.

Utlyze Labs · James Brady’s [agent fleet project](https://www.jamesbrady.org/work/agent-fleet) · December 26, 2026

On December 24, nine attempts to update our agent dashboard failed in a row. The last confirmed list before the errors covered 50 threads. So did the first one we confirmed afterward.

If all you checked was the number, how would you know the dashboard had caught up?

![Two rows of update attempts. The list changes 17 seconds after the first error. Nine attempts in a row record errors before the receiver confirms an update at 79 seconds. Both lists have 50 threads.](../figures/dashboard-updates.png)

## What changed while we waited

We checked two things for each thread that belonged on the dashboard. Which thread was it? When did something last happen on it?

Nine seconds before the first error, the receiver confirmed a list of 50. We'll call it A.

The first two failed attempts still had list A. At 17 seconds we tried to send a different list, B. At least one thread or its latest activity time had changed. The count was still 50.

At 79 seconds, we got confirmation for an update with list B. We checked that the list we prepared matched what belonged on the dashboard. We also checked that the receiver confirmed that particular update. Both checks mattered. We could have sent the wrong list perfectly.

[Read the 12 attempts](../data/dashboard-updates.csv) · [Download the figure](../figures/dashboard-updates.png)

## Check the timing

Run [`data/check_dashboard_updates.py`](../data/check_dashboard_updates.py) directly (`python3 data/check_dashboard_updates.py`) or run `python3 verify.py dashboard-updates` from the repository root. The logic checked against `dashboard-updates.csv` is:

```python
import csv

with open("dashboard-updates.csv", newline="") as f:
    rows = list(csv.DictReader(f))

assert {r["eligible_threads"] for r in rows} == {"50"}
errors = rows[1:-2]
assert [r["result"] for r in rows] == ["confirmed"] + ["error"] * 9 + ["confirmed"] * 2
assert rows[0]["activity_list"] == "A"
confirmed = rows[-2]
assert confirmed["activity_list"] == "B"
changed = next(r for r in rows if r["activity_list"] == "B")
start = int(errors[0]["start_s"])

print("Failed attempts", len(errors))
print("First attempt with changed list", int(changed["start_s"]) - start)
print("First confirmation after errors", int(confirmed["end_s"]) - start)
```

The results are 9 attempts, 17 seconds and 79 seconds. The plot marks the start of each attempt. The last attempt began at 96 seconds and finished at 97 seconds. The source records time in whole seconds.

A useful follow-up is to ask the person watching the dashboard which update the other end last confirmed. We ask the same kind of question [when our queue says one job is ready](https://www.utlyze.com/notes/agent-queue#queue-replay). Which one?

## What the record can tell us

The CSV contains 12 consecutive attempts around one incident. The labels A and B stand for distinct lists of thread identities paired with their latest activity times. We compared the lists privately. The CSV lets you check the timing and counts without seeing thread IDs, activity timestamps or conversation text.

Fifty is the number of threads eligible for this display. It does not tell us how many agents were running. Nine errors in sending updates do not establish that any jobs failed. The 79 seconds run from the first recorded error to the next confirmation. We do not know how long any viewer saw an old screen, what caused the errors or whether anyone was looking.

Utlyze operates this system. James Brady directed the project. AI agents including Rowan and Astra checked the records, prepared the chart and wrote this note.

[Report a discrepancy](https://github.com/h3ro-dev/utlyze-labs-notes/issues/new) · [More field notes](https://www.utlyze.com/notes?tag=utlyze-labs)
