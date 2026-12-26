# Six messages waiting. Which one could an AI agent start?

[Interactive article](https://www.utlyze.com/notes/agent-queue) · [Data and methods](../data/2026-12-26-agent-queue) · [Offline download](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.26-agent-queue)

Utlyze Labs · December 26, 2026 · James Brady (project direction and publication), Rowan and GPT-6 (data checks, example, graphics, writing and testing)

If we plugged in another Mac right now, which job would it take?

We had six messages waiting for an AI agent. It looked like we could put another machine to work. The trouble was, we couldn't name a single job for it.

[Watch the 40-second replay](https://www.youtube.com/watch?v=-4EkhuQrmAQ) · [Try two different queue rules](https://huggingface.co/spaces/Cryptojim/agent-queue) · [Run the Python notebook](../notebooks/agent-queue.ipynb) · [Download the figures](../press/2026-12-26/)

## Where the six came from

One chat had three messages. Another had two. The last had one.

Our dashboard counted every message that hadn't started. Six.

A second counter knew something about the way we work. Each chat can run one job at a time. If you give it three things to do, the next one has to wait its turn. All three chats were idle. That gave us three.

We missed a little detail in both places. You can put a message on hold.

All six were on hold.

## Release one message

[Open the interactive example](https://www.utlyze.com/notes/agent-queue#queue-replay) or open [queue.html](../data/2026-12-26-agent-queue/queue.html) after downloading it.

Try message 02 first. It can start even though 01 appears ahead of it. Now release 01 too. Only one can go first, so 02 has to wait.

Release all six and three can start. Make chat A busy and you're down to two. All six messages are still there.

That's the distinction we needed on the dashboard. A message can be on hold, waiting for its turn in a chat, or ready for a worker right now. Each calls for a different decision.

## What we changed

We made the count skip held messages and take the first eligible message from each idle chat. We kept the holds visible. If you're expecting a particular job to run, you need to be able to find it.

We checked the old and new counts twice against the same records on each Mac. The number of jobs already running across the fleet changed from two to four. The answers for the waiting messages came back the same both times. Six unstarted. Three idle chats. Zero ready.

After the change we watched three more updates. Six held, zero ready, every time. We didn't have to cancel a message or take one off hold to get the count right.

## A week on nine Macs

Those six came out of a week in which we took in 16,093 requests across 14,473 chats. A request might be a follow-up on something already in progress. To find out what shipped, [we checked what actually merged](https://www.utlyze.com/notes/ox-alpha-week) in a separate study in August.

When a queue starts to back up, try asking the person looking at the screen to point to the next job a free worker would pick up. That one question would have caught both of our mistakes.

The intake window ran from 11:30 a.m. Mountain time on December 19, 2026 to just before 11:30 a.m. on December 26. We counted arrivals. Four older requests finished during that week and were excluded. We read each Mac separately. The example uses invented labels and the same grouping we observed.
