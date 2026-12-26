# Which message could a free Mac start?

[Open the live controls](https://www.utlyze.com/notes/agent-queue#queue-replay) · [Download the offline example](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-agent-queue/agent-queue.zip) · [Read the study](../../notes/agent-queue.md)

In our queue, three conversations could each run one message at a time. One had three messages, one had two and one had one. Every message was on hold. A free worker could start none of them.

## Try it

Download and expand the zip, then open [queue.html](queue.html) in a browser. It runs locally with no dependencies, service or account. To run a text version, use `python3 replay.py` from this folder. You can verify the files with `shasum -a 256 -c SHA256SUMS`.

Start with a prediction. What happens if you release the second message in chat A, then the first? This example uses the original message order, skips holds and leaves released messages in place so you can change your mind. It never starts a real job.

| Change | Ready | Queued | Held |
|---|---:|---:|---:|
| Initial state | 0 | 0 | 6 |
| Release 02 | 1 | 0 | 5 |
| Release 01 as well | 1 | 1 | 4 |
| Release all | 3 | 3 | 0 |
| Make chat A busy | 2 | 4 | 0 |

[replay.py](replay.py) checks all 512 possible combinations of six hold switches and three busy switches against a second calculation. The fictional labels and controls are a small example of one scheduling rule. The example assumes a free worker, with no other limits on its availability.

## What we measured

[observations.json](observations.json) contains aggregates from a seven-day intake window on nine Macs. The window began at 11:30 a.m. Mountain time on December 19, 2026 and ended just before 11:30 a.m. on December 26. We counted requests by arrival. Four older requests finished inside the window and are excluded. The requests span 14,473 chats. Several requests can belong to one chat, and a request can involve multiple steps. These numbers cannot tell you how many agents ran at once or what shipped.

We counted each request's state at recheck. The model-turn field counts requests with at least one recorded turn. It does not count the total turns. The status of a request can change after observation.

For each of two comparisons we held the rows fixed on each Mac while applying different counting rules. The Macs were read separately. Running work elsewhere on the fleet changed between comparisons. The six unstarted messages occupied three idle chats. The old display counted every unstarted message. A second count allowed one per idle chat. Both included held messages. Once we respected holds, the number eligible to start was zero. Three readings after the change reported six held and zero ready.

The script checks arithmetic and agreement between the example and the published counts. Independent collection of the original measurements would require private operational records. No customer data, chat text, machine identifiers or production scheduler code is included.

Utlyze Labs · December 26, 2026
