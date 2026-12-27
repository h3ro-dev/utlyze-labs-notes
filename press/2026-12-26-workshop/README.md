# How many trips did one visit take?

[Open the workshop](https://www.utlyze.com/labs/workshop) · [Download the print sheets](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.pdf) · [Take both exercises offline](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.zip)

James Brady · Utlyze Labs · December 2026

A first visit to our advisor used to call the database ten times. In a test of the same request, we cut that to two. Before you look at the answer, see which calls you’d keep on a second visit. Then try a harder question. If a filter gets 19 more decisions right overall, how many useful notes can it still throw away?

## First exercise · Recount the requests

Open `index.html` in a browser. Select a first visit or a repeat. Follow the recorded operations. Slide the delay down to zero to see what changes. The operation counts stay fixed.

| Request | Earlier | September change | December check |
| --- | ---: | ---: | ---: |
| First visit | 10 | 2 | 2 |
| Repeat in the same session | 8 | 4 | 4 |

These counts are database statements per response. Our first version read back rows after writing them. It looked up records even when the visitor was new. We folded the first count into the visitor creation and used values already in hand. On a repeat we still look up both records. If consent changes, removing stored information can take extra work. Both requests here used the same essential setting.

We replayed a fixed pair of requests against three versions of the same server, in all six orders, on one machine. Each run started with an empty test database. After the first answer, the test sent the same visitor cookie back. It checked for successful responses, matching saved records and the same visit on return. The test held background cleanup outside the measurement. These 36 responses are test fixtures. No customer data or production traffic was involved.

The database substitute added 60 ms per statement. Actual local elapsed times include software and scheduling overhead. The slider multiplies counts by a hypothetical delay. It does not predict page load time, hosting costs or customer behavior.

* `visits.csv` contains all 36 responses. Round identifies an ordering and position identifies a version’s place in that ordering. Times are milliseconds. Reads, inserts and updates sum to the statement count.
* `traces.csv` lists the ordered operations once per version and request. Each sequence repeated identically in all six orders. A visitor is the returning identity. A visit is the session.
* `python3 check_visits.py` recomputes the table, checks the order balance, and prints the medians and ranges. The source application is private. The check audits the saved observations and does not rerun the service.

## Second exercise · Which note would you keep?

Open `which-note.html` locally or [try the live version](https://huggingface.co/spaces/Cryptojim/which-note). Pick five notes before inspecting the [84 synthetic cases](https://huggingface.co/datasets/Cryptojim/agent-memory-decisions). Read `memory-study.md` for the original scoring method and limits. Run `python3 replay.py` to count the changes. The five examples illustrate different decisions. Their score cannot be generalized to other tasks.

## For a class or a meetup

Use the facilitator sheet and print forms A and B separately. Each contains 42 decisions from the same test. A uses even topic numbers, B uses odd ones. Alternate AB and BA across participants. Give the second slip after the lesson and before revealing the full results. The two sets have different difficulty. Cover both orders if you have enough people.

Take a local copy of `room.csv`. For each pair of slips issued, enter one row with a random positive ticket number without leading zeros, the order AB or BA, then each person’s answers as written. Each set has two whole numbers and Y or N. Leave missing answers empty and keep tickets that received no answers. No names or contact details are needed. Keep completed files private.

Run `python3 score_room.py my-room.csv`. The script checks for duplicate tickets, reports gaps, and counts how many matched respondents got all three questions right before and after. It also shows changes by item and order. The blank template contains no outcomes. Any future result describes the respondents in that room. Practice, which examples they saw, and incomplete slips can all affect the result.

The browser exercises run locally. The checks use Python 3.9 or newer with its standard library. External links need a connection.

[See the other Utlyze measurements](https://www.utlyze.com/labs/measured) · [James Brady’s work](https://www.jamesbrady.org/work#recent)
