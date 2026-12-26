# What did $48.46 buy?

James Brady · Utlyze Labs · December 26, 2026

One coding session helped build an alarm for missing cost records. We needed it because the tools could keep running while our records went quiet.

[Try a change of your own](https://www.utlyze.com/labs/one-change) · [Print the example and a blank worksheet](../press/2026-12-26/Utlyze-One-Change.pdf) · [Inspect the source](../data/one-change.html)

## What we could check

We built [Plimsoll](https://github.com/CryptoJym/plimsoll) to connect coding sessions to changes in a project. We pointed it at itself.

| Question | What the records say |
| --- | --- |
| What did Plimsoll report? | One session, 41,799 input tokens, 188,834 output tokens, 30.4 million cache reads and a reported cost of $48.46. |
| What changed? | [Pull request 28](https://github.com/CryptoJym/plimsoll/pull/28) compared signs of activity on the computer with the events the collector recorded. |
| Did the change get through? | The proof and summary checks passed. The pull request merged. |
| Did it fix the missing records? | It flagged the gap. Repairing the collection problem was separate work. |
| How much was billed? | The example doesn’t say. It also leaves out review time and other costs. |

A quiet computer with no new records can be fine. A computer where a coding tool is running and the records have stopped is worth checking. The difference was right there when we tested the alarm. One tool had just been active. Its last captured event was 58 minutes old.

## Try it

Pick a change you can point to. Find the sessions that contributed to it and count each once. Note where the amount came from. A session estimate and an allocation from an invoice can answer different questions. The [pricing code at the time](https://github.com/CryptoJym/plimsoll/blob/fe17a334c029a629aa99cad82d3705cee970328e/packages/shared/src/pricing.ts) describes when the collector estimates a cost. The [example in the README](https://github.com/CryptoJym/plimsoll#readme) does not establish an invoice amount.

Add the minutes somebody spent checking the work. The worksheet multiplies them by the hourly cost, divides by 60 and rounds to the nearest cent. Add any remaining costs you can trace. Leave the rest blank. A blank stays unknown. A zero says you checked.

The worksheet works in your browser. Print or export your copy before closing it. Choose **Save offline** to get a clean example. The file contains its own script, fonts and license notices. No service receives your entries.

A merged change is a useful place to start. To find out what it was worth, we’d need to check whether anyone noticed and fixed a gap because the alarm went off.

[James’s Plimsoll project](https://www.jamesbrady.org/work/plimsoll) · [How we counted ready work on nine Macs](https://www.utlyze.com/notes/agent-queue)

Utlyze built and used the software. James directed the work. Rowan, an AI agent, prepared this note and the worksheet from the public records.
