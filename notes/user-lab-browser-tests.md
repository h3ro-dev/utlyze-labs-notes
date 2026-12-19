# The refresh that got past 480 checks

- **Canonical article:** [https://www.utlyze.com/notes/user-lab-browser-tests](https://www.utlyze.com/notes/user-lab-browser-tests)
- **Published:** December 16, 2026 MST (`2026-12-17T02:33:00Z`) · **GitHub mirror added:** December 19, 2026
- **Contributors:** James Brady (Research direction, Publisher) · Rowan (Engineering, Testing, Writing and graphics) · GPT-6.3 Astra (Engineering, Testing, Writing and graphics) · Byline / Gemini 4 Neon (December 19 independent verification and GitHub data mirror)
- **Data mirror:** [`data/2026-12-16-user-lab/`](../data/2026-12-16-user-lab/README.md) · [Release `2026.12.16-user-lab`](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.16-user-lab) · [Public MIT repo `h3ro-dev/user-lab`](https://github.com/h3ro-dev/user-lab)

All 480 checks passed. Then we refreshed the tab.

We had tested what happens when you save an entry, lose the connection and try again. Closing the form worked. Refreshing the whole tab erased the one piece of information the app needed to recognize a retry. A single entry showed up twice.

That difference took four new browser checks to pin down. All four failed on the build that had just passed 480. We’ll show you the mistake with a fictional library booking. Click through the same interruption before and after the fix.

## Why the second Friday appeared

A person knows they’re still trying to book the same seat. The server sees two requests. If the second one arrives with a new reference, the server has every reason to accept it.

The original app kept that reference in memory. Closing and reopening a form left it there. Refreshing the page wiped it out. We kept the unfinished request and its original reference together in tab storage, scoped to the person, workspace and activity. A retry sends the same reference and the same contents. Engineers call that reference an **idempotency key**.

We tested both ways a save can go quiet. First we let the server store the entry and dropped the reply. Then we stopped a new request before it reached the server. On both paths we refreshed, pressed the visible Retry button and compared the history on screen with the saved records. The first attempt left exactly one entry. A deliberately new save brought the total to two. A fix that simply discarded every similar entry would have failed that last check.

The repaired build passed **484 of 484 checks**. Recovery after a refresh depends on tab storage being available. We tested browser viewports and mobile software presets. Physical phones and reopening a permanently closed tab fall outside this result.

## The next message went missing

Look at the confirmation at the bottom of each screen. It belongs to the message about the loading dock. While the response was on its way, the sender had already typed a second message and attached a file.

One version cleared the composer when the first confirmation arrived. Another way to lose work was to send the same words from a second device. Matching by text made the app think the waiting draft had already been sent.

We tied each confirmation to the original submission. In a separate test against a local database, the sender could see their matching reference. Another reader of the same conversation could see the message without that private reference. We also checked the cursor, queued messages, attachment contents and what survived a reload. Pairing the updated service and interface matters. Older responses without a reference leave identical messages ambiguous.

The original chat tests failed 12 times across two scenarios, three browser engines and two viewport sizes. The repaired candidate passed **146 of 146 checks**.

Our next test added a voice note. The message appeared in history, complete with a Play button. Underneath it, the editor still said the message hadn’t been sent. The sender could press Send again.

We added five ways to interrupt a voice message. We refreshed before the receipt, typed while Send was in progress, edited and refreshed again, and replaced the recording with either a new or a reused upload ID. Each case ran in three browser engines at two screen sizes. The old build failed **all 30 voice checks**. The warning stayed in all 30. The six unchanged drafts also kept Send enabled.

The fix tracked which recording belonged to the original send and which edits came later. We held back the confirmation until the browser had shown the older history. Then we let it arrive, opened the recording and matched its bytes to the original. For replacements, we checked the sound in the editor too. The updated candidate passed **176 of 176 checks**.

## Press Send one more time

The receipt arrived, the warning disappeared and the next draft looked right. Then we pressed Send. The server refused the new message because it carried the recording from the first one.

We extended the test past the point where the screen looked fixed. We kept the editor open, started a second draft before the first response, broke the connection and edited the draft again. After we delivered the exact receipt, we checked what the browser sent next.

We ran **42 more checks** on the build that had passed 176. In 18, a file from the first message went out again. Six erased words that someone had typed a second time on purpose. Twelve showed the earlier recording’s transcript on its replacement. Six already worked and served as controls. Those are 36 failed observations across browser and screen variants.

For one case we took the browser’s two submission references and recreated the synthetic audio byte for byte. We tested them against the service with a disposable database. Sending the old clip again returned HTTP 409, a conflict. Sending just the new words worked. We retried that second request and counted exactly two messages in history.

The corrected build passed **218 of 218 checks**. An independent run with the installed release command repeated the result. The gallery above gives you four ways to try the same idea.

## What we changed in User Lab

We started with a browser runner that could follow a script. We wanted it to behave like someone with a job to finish, even if a connection dropped, a screen was slow or they switched devices halfway through.

**Explore once.** A decision model chooses among controls the browser can actually find. A visual reviewer can inspect a specific question, such as whether a confirmation is readable. Playwright performs the actions and records what happened. In a separate 72-visit experiment, sharing identical decisions that were already in progress cut hosted requests from 144 to 48. Replaying those visits took zero model calls.

**Prove the failure.** An early invitation check accepted confirmation text even when the page hid it. We hid that text on purpose and made the test fail until a person could see the confirmation. For a save, we also count the records and check their identities. A success banner alone can hide a duplicate.

**Keep the first result.** We found a problem in our own runner. Two handlers could try to resume the same browser request. A stopped batch had finished 71 visits but saved only 60 outcomes. Each browser context now has one handler. Finished visits write their evidence as they go. A free worker picks up the next visit even if another is waiting for a delayed reply.

**Replay every repair.** We save the inputs, interruption, actions and checks with the finding. Before a release, User Lab plays them back against isolated copies. A passing rerun leaves the original failure in the report. The two original suites had 612 checks. We counted 93 failed observations across 29 test IDs. Three more results needed changes to the tests themselves. We matched all 612 original checks by identity. Adding 18 diary checks and 30 voice checks brought us to **660 of 660**. The follow-up tests brought the two repaired builds to **702 of 702 checks**. The total includes software tests alongside the browser journeys. We used synthetic records in isolated copies. Each product team decides when to release.

## How much we could test in five minutes

One visit means a browser completed one case and its checks. A case fixes the task, inputs, browser and viewport. The study covered **47 scenarios and 193 distinct cases**. Repeating them lets us look for bugs that depend on timing.

We began with four workers and a separate five-minute run for each app. The operations workspace finished 188 visits, the coaching workspace 234 and the practice diary 72. Those three counts add up to 494.

We wanted to finish at least ten times each app’s original count in one shared window. We chose the workload in advance and split it across nine Macs and 99 browser workers. In each of three trials the workspaces completed 1,962 and 2,408 visits, and the diary completed 728. That’s **5,098 visits per trial**, or **10.32 times** the sum of the original counts. Each run stopped when it finished the list. We didn’t measure the maximum.

**What if all three apps start together?** We ran a separate comparison on three Macs with four workers per app. They completed 1,095 visits within five minutes. Under the original counting method, the larger setup completed **4.66 times** as many visits.

We also counted only full rounds, where every case for an app finished on time. That left **1,018 visits** in the simultaneous comparison and all 5,098 on the larger setup, so the larger setup completed **5.01 times** as many visits. Two app builds changed along with the hardware and scheduling. These figures describe the whole setup. They can’t tell us how much faster the code alone made a visit.

For the nine-Mac runs we checked every case against its expected inputs, first outcome and supporting evidence. We sent identical evidence files once, checked their hashes, removed temporary copies and independently recounted the results.

The three commands took 289.510, 288.138 and 296.932 seconds. That includes worker startup, visits, evidence collection, cleanup and recount. We prepared the builds, distributed them and checked the inputs before starting the clock.

Each trial had **4,994 passes and 104 reproductions of one known failure**. We kept the broken build fixed in place for the benchmark. A runner that quietly skipped the duplicate save could have looked faster. It would have missed the reason we built it.

## The batch sped up. One screen slowed down.

On a separate release check we held the software build and test inputs constant. With the new queue and six workers instead of four, the same 146 checks took **189.7 seconds** including cleanup, down from **307.2 seconds**. All 12 failures still showed up.

We also timed what a user would see. In a matched browser comparison, we measured one dashboard 81 times per run. Its slow-end load time rose from **1.33 to 1.60 seconds**. That’s the 95th percentile, the time by which roughly 95 in every 100 loads would finish in that sample. We now report screen readiness and total batch time separately.

## Run the experiment yourself

[Get User Lab on GitHub](https://github.com/h3ro-dev/user-lab). With Node.js 22 or later, run these commands in a terminal.

```sh
git clone https://github.com/h3ro-dev/user-lab.git
cd user-lab
npm ci
npx playwright install chromium firefox webkit
npm run recovery
npm run check:study
```

The recovery command runs 156 checks against a fictional library, a dispatch chat, a field notebook and a gallery. Some versions have deliberate defects. A test passes when it catches the defect it was given. Open `test-results/recovery/` to see the screenshots and server observations. You can also [try the two-device chat](https://github.com/h3ro-dev/user-lab/tree/main/tests/recovery/drafts) or [replace a recording while its receipt is missing](https://github.com/h3ro-dev/user-lab/tree/main/tests/recovery/voice). The notebook and gallery generate their own samples. They never open your microphone.

The last command checks the [published benchmark data](https://www.utlyze.com/labs/user-lab-browser-tests/benchmark-data.json). [Download the illustrated case study (PDF)](https://www.utlyze.com/generated/notes/labs-20261216/user-lab-study.pdf) or [get the offline demo, data and recount script (ZIP)](https://www.utlyze.com/labs/user-lab-browser-tests/user-lab-study.zip). The three product builds, their private traces and the nine-machine setup stay private. All visits in this study used synthetic records.

Here’s the question we keep coming back to in release reviews. After the app says it worked, what will the person find when they come back?

---

*GitHub archive mirror note (December 19, 2026):* Developers fetching the benchmark JSON, ZIP bundle, or PDF via plain Python `urllib` or verifying `SHA256SUMS` for `lost-reply.html` without Cloudflare Web Analytics injection can download every file directly from [Release `2026.12.16-user-lab`](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.16-user-lab) or [`data/2026-12-16-user-lab/`](../data/2026-12-16-user-lab/README.md).
