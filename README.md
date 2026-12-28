# Utlyze Labs

How do you know an AI is ready to hand its work to someone else? Start with a hotel clerk who got the cash balance exactly right, then tried to text the wrong guest.

[Read the interactive notes](https://www.utlyze.com/notes?tag=utlyze-labs) · [Subscribe via RSS](https://www.utlyze.com/labs/feed.xml) · [Get the data](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip)

## You can check 20 of the 49 notes an AI threw away

[Which mistake could you miss?](playbooks/review-budget/) Make your pick, then use Python to count every possible split between the two piles.

Try another question from [James Brady’s 48 project and operations exercises](press/2026-12-27-fieldwork/). Both print editions include the sources and a link back to each exercise.

**For FinOps teams** · [Was the tool quiet, or did we stop receiving usage records?](playbooks/quiet-feed/) Work through five cases on paper or run all ten in Python.

[![In one simulated hotel shift, 17 of 27 passed with the full history and 4 of 27 with a short note.](figures/shift.png)](notes/the-room-change-that-stopped-the-close.md)

[Read the two-page research brief](press/2026-12-13/Utlyze-Labs-brief.pdf) · [Get the press kit, image captions and alt text](press/2026-12-13/)

## It stopped. Did it stay quiet?

[Hear what happens when we interrupt a voice reply](https://www.utlyze.com/labs/interrupt) or [ask the room to vote first](https://www.utlyze.com/labs/interrupt#quiz). The earlier player let the old audio back in every time we sent it during the pause. The revision stayed quiet. Move the same two sounds into the next answer and one still slips through. Synthetic tones on a simulated line.

[The story](notes/after-the-interruption.md) · [Recount all 72 recordings](data/2026-12-26-voice/) · [Offline listening test](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Voice.zip)

## The third site waited 69 minutes

[Compare 94 days of publishing](https://www.utlyze.com/labs/publishing). Let the independent sites start together, then check how many posts went through. In a separate study, [play the 17 uploads](https://www.utlyze.com/labs/publishing#videos) from one Lab Notes episode and see where the views went.

[Read the field note](notes/publishing-in-parallel.md) · [Recount both studies](data/2026-12-26-publishing/) · [Print the two pages](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Publishing.pdf) · [Offline study](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Publishing.zip)

## Run two exercises with your group

[Which calls would you keep?](https://www.utlyze.com/labs/workshop) We found ten database statements behind one visit. See which two survived, try a second visit, then look for a mistake two memory filters made together.

[Pick a talk for your group](https://www.jamesbrady.org/work#talks) · [Read the one-page guide](https://www.jamesbrady.org/James-Brady-Talks.pdf)

[Print the four sheets](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.pdf) · [Get the offline workshop](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.zip) · [Check the recorded rows and methods](press/2026-12-26-workshop/)

## What changed at Utlyze? · December 26, 2026

We replayed 30 alarms, put three missing changes back into a hotel handoff and checked whether an audio edit changed any pictures. [Explore 22 measurements](https://www.utlyze.com/labs/measured) with the limits of each comparison.

### [Our file index won 265 searches. Where did it lose?](notes/when-search-loses.md)

Both tools found the right files. On one Mac, the index won every search for “queue” and lost every search for “agent.” Compare all 24 terms on three Macs or try data where one identifier occurs in every file.

[See the recorded runs](https://www.utlyze.com/labs/measured#search) · [Recount all 792 pairs](data/2026-12-26-measured/) · [Four printable handouts](press/2026-12-26-measured/) · [Download the offline kit](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.26-measured)

## Agent queue · December 26, 2026

### [Six messages waiting. Which one could an AI agent start?](notes/agent-queue.md)

Two counters on our nine Macs said six and three. A free worker could take zero. Try releasing one message at a time, then make a chat busy. The browser example works offline. The Python version checks all 512 combinations.

[Try the controls](https://www.utlyze.com/notes/agent-queue#queue-replay) · [Inspect the counts and methods](data/2026-12-26-agent-queue/) · [Download the example](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.26-agent-queue)

[Watch the 40-second replay](https://www.youtube.com/watch?v=-4EkhuQrmAQ) · [Compare two queue rules](https://huggingface.co/spaces/Cryptojim/agent-queue) · [Check the math in a notebook](notebooks/agent-queue.ipynb) · [Get the charts and two-page brief](press/2026-12-26/)

**What if every count passes?** We deliberately picked the newest available job when we needed the oldest. All 512 counts matched. The selected IDs were wrong in 176 cases. [Try the synthetic test on your scheduler](https://huggingface.co/datasets/Cryptojim/agent-queue-transitions) with an offline Python checker and all 4,608 ways to change one switch.

### [The dashboard said 50. Then it said 50 again.](notes/dashboard-updates.md)

Nine updates failed while activity changed. The next confirmation came 79 seconds after the first error. The thread count never moved. [Check the 12 attempts](data/dashboard-updates.csv) · [See the timeline](figures/dashboard-updates.png)

### [What did $48.46 buy?](notes/one-change.md)

One coding session helped build an alarm that tells us when the cost records stop coming in. We know the change merged. The report gives us the session cost. The bill and the review time are still unknown. [Trace a change of your own](https://www.utlyze.com/labs/one-change) · [Print the worksheet](press/2026-12-26/Utlyze-One-Change.pdf)

## Opus 5.6 field warning · December 25, 2026 (evidence mirror reconciled December 28, 2026)

### [Stop Using Opus 5.6 Right Now!](notes/stop-using-opus-5-6.md)

Across 9 Macs, 10,210 deduplicated Opus 5.6 runs, and 1,181,425 assistant turns (Dec 21–25, 2026), Opus 5.6 closed 2 of 44 threads in 24 hours on December 24 (4.5%, 57 of 260 tasks, 4.21% over-testing bureaucracy across 184,559 analyzed Dec 24 turns, 13.7% compaction failures across 497 settled compactions). Over the 5 hours 5 minutes (5.08 hours) after switching leadership to Gemini 4 Neon on December 25, isolated Neon completed 100 of 164 tasks (61.0%, 8.3x tasks/hr, 329 XP/hr) and closed 16 threads, while bounded Opus 5.6 under 100k tokens stayed at 0.00 drift. [Read the interactive field warning](https://www.utlyze.com/notes/stop-using-opus-5-6) · [Inspect the aggregate tables and recount script](data/2026-12-25-stop-using-opus-5-6/) · [Release `2026.12.25-stop-using-opus-5-6`](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.25-stop-using-opus-5-6).

## User Lab browser study · December 16, 2026 (mirrored December 19, 2026)

### [The refresh that got past 480 checks](notes/user-lab-browser-tests.md)

After 480 browser checks passed, refreshing a tab mid-save dropped an in-memory request key and turned one booking into two. Across three synthetic apps, User Lab ran 5,098 full-round browser visits in five minutes on 9 Macs (99 workers: 4,994 passes and 104 known reproductions across three trials taking 289.510, 288.138, and 296.932 seconds)—`10.32×` the 494 visits in separate four-worker controls (web chart) and `5.01×` the 1,018 full-round visits (`4.66×` the 1,095 on-time visits) in a simultaneous 12-worker, three-Mac control (PDF Page 4)—and ships 156 MIT-licensed offline Playwright recovery checks across Chromium, Firefox, and WebKit. [Read the field note](https://www.utlyze.com/notes/user-lab-browser-tests) · [Verify the bundle and checksums](data/2026-12-16-user-lab/README.md) · [Release `2026.12.16-user-lab`](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.16-user-lab) · [Public repo `h3ro-dev/user-lab`](https://github.com/h3ro-dev/user-lab).

## December 16, 2026 edition

### [Nine single-note memory lookups couldn’t beat running the prompt twice](notes/single-note-memory-lookups-vs-repeat-noise.md)

On 122 simulated hotel handoffs at a 1 p.m. checkpoint, nine `top_k=1` lookup setups over pre-shift contracts finished 41 to 45 shifts compared with 41 without lookup—and Hindsight tied for highest at 45 of 122 with 0 of 9 retrieval hits (4 stale, 5 distractors in executed runs). Repeating the bare baseline flipped 16 of 93 jobs (41 to 43), while a separate exploratory follow-up adding three missing 10:30 change orders rose from 41 to 71 of 123 (33 gained, 3 lost) and 39 to 72 of 122 (36 gained, 3 lost). [Read the field note](https://www.utlyze.com/notes/single-note-memory-lookups-vs-repeat-noise) · [Verify the tables and online Workgrade receipt](data/2026-12-16/README.md) · [Release 2026.12.16](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.16).

### Disclosure addendum · `one-less-correct-answer-23-changes`

Added a dated December 16, 2026 alternate-reading sensitivity note for Workgrade's December 15 `law06` (*Separate restricted pages*) retrospective: official scores stay `396` to `395` of `435` (`23` flips, `records.csv` unchanged), while accepting both `102` and `112` pages moves changes to `20` (`11` losses, `9` gains, net `-2`), configs flipping to `5 of 29`, source-correct flips to `9 of 20`, and original-order repeats to `396 / 34 / 5` (`16 of 20` consistent). See [notes/one-less-correct-answer-23-changes.md](notes/one-less-correct-answer-23-changes.md) and [data/2026-12-16/law06-sensitivity.csv](data/2026-12-16/law06-sensitivity.csv).

## Directory test supplement · December 13, 2026

**[Edition 2 of the replay](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.13-directory-v2)** corrects the second search in the duplicate example. The name alone found LX-202. Adding the city and state returned no match. Searching the name alone again found LX-202. All 66 score rows and the screenshot are unchanged.

### [The upgrade the AI said it skipped](notes/the-upgrade-the-agent-said-it-skipped.md)

We applied three grading rules to the same actions. One setup passed 14 of 14 on the status code, 13 when the checks included the page and accepted labels on IDs, and 10 when the ID had to stand alone. The other passed 13 under every rule. [Read the field note](https://www.utlyze.com/notes/the-upgrade-the-agent-said-it-skipped) · [Download the offline replay](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.13-directory-v2/listing-replay.zip) · [Recalculate the scores](data/2026-12-13-directory/README.md).

## Six investigations from December 13, 2026

### [The books balanced. The AI still couldn’t close the hotel shift.](notes/the-room-change-that-stopped-the-close.md)

In a simulated hotel, 17 of 27 AI configurations passed with the full conversation. Four passed with the same images and a short handoff. The cash balance alone did not expose the wrong guest. [Explore the result](https://www.utlyze.com/notes/the-room-change-that-stopped-the-close)

### [Every cell was right. The instructions were wrong.](notes/perfect-tables-wrong-instructions.md)

Across five internal studies, 217 submissions had every table cell right. Of those, 81 still failed the complete review. Eleven carried a material error. [Explore the result](https://www.utlyze.com/notes/perfect-tables-wrong-instructions)

### [The score fell by one. Which 23 answers changed?](notes/one-less-correct-answer-23-changes.md)

Reversing records cost one net pass across 435 decisions. Twelve successes disappeared and eleven new ones appeared. We also checked two repeats of the original order. [Explore the result](https://www.utlyze.com/notes/one-less-correct-answer-23-changes)

### [What should you keep when you switch AI models?](notes/what-to-keep-when-switching-ai-models.md)

Carrying the edit history into a short optimization run took 46.5% more input tokens. It rescued no failed cases across 30 held-out work orders evaluated on two models. [Explore the result](https://www.utlyze.com/notes/what-to-keep-when-switching-ai-models)

### [A pair of gloves buzzed before the AI finished its answer](notes/a-pulse-before-the-answer-ended.md)

Three consecutive probability readings triggered a command to two haptic gloves. The laptop sent it about half a second before the final model record. One session, one wearer. [Explore the result](https://www.utlyze.com/notes/a-pulse-before-the-answer-ended)

### [One Mac, two clocks and a speed estimate we had to correct](notes/one-mac-two-clocks.md)

On one M3 Ultra workload, we replaced a rough estimate of 184 tokens per second with the measured 122.65. The 31 request timings show why the shortcut failed. [Explore the result](https://www.utlyze.com/notes/one-mac-two-clocks)

## Check the measurements

Download this repository and run one command from its top-level directory (Python 3.9+ standard library; Node 22+ adds the two `.mjs` checks):

```sh
python3 verify.py                  # all 17 notes, 2 playbooks, 5 press kits, 201 hashed files, 16 scripts, and headline claims
python3 verify.py agent-queue      # check one article in under 0.2 seconds (see --list for all slugs)
python3 verify.py --online         # also check live utlyze.com pages, RSS feed, GitHub Releases, and Workgrade APIs
python3 verify.py --json           # emit a machine-readable verification receipt (utlyze-labs-verify/1)
```

Every article, checksum manifest, verification script, headline claim-to-prose assertion, and scope boundary is declared in [`evidence.json`](evidence.json) with unit and tamper-detection tests in [`tests/test_verify.py`](tests/test_verify.py) (plus a manual [`workflow_dispatch` workflow](.github/workflows/verify-evidence.yml) for forks or explicit CI runners). To scaffold the evidence packet for a new Labs article, run `python3 verify.py --scaffold <slug> --date YYYY-MM-DD --title "..." --write`.

All default checks work offline without external packages. The scripts recount saved observations and confirm that headline numbers in `notes/*.md` still match the underlying data and checker output; they cannot rerun the original models, reproduce a wearer’s sensation, or independently validate the judgments. See each dataset’s `README.md` (starting with [December 13](data/2026-12-13/README.md)) for field definitions and sampling limits.

## Who is behind the work?

Utlyze started and operates [Workgrade](https://workgrade.org/) and developed the tools evaluated in the five handoff studies. Utlyze Labs used AI assistance for analysis, writing and visual presentation. Each article links the evidence, relevant earlier work and the limits of the comparison.

If you find a discrepancy, [open an issue](https://github.com/h3ro-dev/utlyze-labs-notes/issues/new) with the file, the row and the calculation you expected. Please keep private records out of public reports.
