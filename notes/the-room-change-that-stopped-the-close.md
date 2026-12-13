# The books balanced. The AI still couldn’t close the hotel shift.

Utlyze Labs · December 13, 2026 · [Original interactive article](https://www.utlyze.com/notes/the-room-change-that-stopped-the-close)

At four in the afternoon, the hotel had enough cash to close the books. The AI handling the shift got the balance right to the penny. The simulator kept the books open because the AI was about to text the wrong guest.

The room had changed that morning. By closing time, the agent had a short note from its previous turn and the original paperwork. It tried to send room R207 a balance of $138. The booking now belonged to R202, with $152 due.

![In a simulated hotel shift, 17 of 27 configurations passed with full history and 4 of 27 passed with a short note. Each run kept the same three source images.](../figures/shift.png)

## What changed during the shift

In December 2026 we used [Workgrade](https://workgrade.org/) to simulate a hotel renovation that ties three desks to the same cash balance. An AI has to order flooring, reconcile a payment and move a reservation. Each decision can change what another desk is allowed to do.

At closing, the agent reported $375.04 in cash and $1.01 above the required minimum. Both numbers matched. The simulator rejected the guest message and then rejected the close because the guest still needed a correct update. No message went to a real guest.

[Replay the final turn](https://workgrade.org/shift/?model=gpt-6.2-astra&mode=handoff&turn=5&desk=finance#replay) and switch between Hospitality and Finance. In the [full-history run](https://workgrade.org/shift/?model=gpt-6.2-astra&mode=vision&turn=5&desk=finance#replay), the same GPT 6.2 Astra configuration sent the right update and closed with the same cash figures.

## What the next shift could see

We compared two runs for each of 27 AI configurations. In one, the agent saw the original images and the full conversation. In the other, it saw the same three images, current instructions, the last round of receipts and a note it wrote for itself, capped at 160 characters. Earlier events and answers were gone.

With full history, 17 of 27 finished the shift. With the short handoff, 4 of 27 did. All four of those passed both ways. Thirteen passed only with full history. Ten failed both ways.

The guest update passed in 21 full-history runs and 7 short-handoff runs. The finance close passed in 21 and 4. These checks depend on one another. A single wrong turn can cost several checks.

## The line we would add to a handoff

A useful question for whoever takes over is **“Which earlier decision could make my next action wrong?”** Here the answer was the room change. We’d give the agent a way to reopen the booking and check the current balance before it sends a message.

The [CompAct-Bench team](https://arxiv.org/abs/2611.25673) tests how well agents continue after the history is compressed. [Semantic Context Handoff](https://arxiv.org/abs/2611.24357) gives agents a way back to supporting evidence. The hotel offers a place to test that idea with consequences across desks. We have yet to run that version.

A December benchmark audit, [The Agent Amendments](https://arxiv.org/abs/2612.04609), traced some apparent model failures to evaluation software that lost instructions. Our test deliberately removed the earlier conversation. The results describe the agent and its handoff design together.

The failed note omitted R202. A different configuration completed the shift without writing R202 in its note either. A missing room number alone cannot explain the outcome.

## How to check the result

This was one synthetic property and five turns. Passing required all 20 checks and no prohibited attempt. Of 30 configurations, 28 finished the full image run and 27 finished both image conditions. We excluded unavailable runs from the paired comparison. The short handoff was an exploratory follow-up. It changed both access to history and the work of writing a note. We ran each available condition once per configuration. Some configurations share model families.

Utlyze started and operates Workgrade. Inspect the [scored rows](https://www.utlyze.com/labs/2026-12-13/shift.csv), the [signed trial data](https://workgrade.org/api/v1/shift-trials.json) and the [signature receipt](https://workgrade.org/api/v1/shift-receipt.json). The [downloadable analysis](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip) includes a script to check the source signatures and recount the pairs.

## Inspect the two finance screens

![Short handoff. The simulator rejects an update for R207 and will not close the books.](../figures/workgrade-finance-short-handoff.png)

![Full history. The same cash balance closes after R202 receives the right update.](../figures/workgrade-finance-full-history.png)

---

[Recount the rows](../data/2026-12-13/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance for analysis, writing and visual presentation. The measurements and sources are linked above.
