# What 102 AI agents got through in one day

James Brady · Utlyze Labs · December 26, 2026

On a Sunday in August we had 102 coding agents going at once. We merged one pull request that day. Two days later we made fewer runs with the same model and merged 78. Where did the work go?

[Two-page brief](https://github.com/h3ro-dev/utlyze-labs-notes/raw/refs/heads/main/press/2026-12-26/Utlyze-Labs-Agent-Fleet.pdf) · [Download the figures, video, captions and examples](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-agent-queue/Utlyze-Labs-Agent-Fleet.zip) · [James Brady’s project](https://www.jamesbrady.org/work/agent-fleet)

## The August field notes

We had assigned the same job to three agents. The tool that opened pull requests was working in the wrong copy of the code. We found those problems by following work all the way to a production branch.

![Sunday had 1,705 runs and one merge. Tuesday had 659 runs and 78 merges. Each column has its own scale.](https://github.com/h3ro-dev/utlyze-labs-notes/raw/refs/heads/main/press/2026-12-26/agent-runs-and-merges.png)

Sunday’s 80.7% success rate covers 1,676 resolved runs. We dispatched 1,705. The 102 is a peak count of agents running simultaneously. Different work ran on different days. We repaired several things at once, so we can’t assign the change in merges to any one fix. A merge doesn’t tell us what a customer gained.

[Read the five-day account](https://www.utlyze.com/notes/ox-alpha-week) · [Chart data, source links and image descriptions](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/press/2026-12-26/Figures.md)

## A different question in December

If we plugged in another Mac, what would it do first?

![Three chats hold three, two and one messages respectively. All six messages are held. No job is ready.](https://github.com/h3ro-dev/utlyze-labs-notes/raw/refs/heads/main/press/2026-12-26/six-messages-on-hold.png)

We counted 16,093 incoming requests across 14,473 chats on nine Macs in a week. The six messages above illustrate the shape of the queue at the end of the count. They were on hold in three idle chats. The labels are fictional.

We checked two sets of readings, keeping the rows fixed on each Mac within each comparison. We read the Macs separately. Three readings after the change each showed six held and zero ready.

[Read the December study](https://www.utlyze.com/notes/agent-queue) · [Aggregate counts and checks](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/data/2026-12-26-agent-queue)

## Run the demonstration

1. [Open the six messages](https://www.utlyze.com/notes/agent-queue#queue-replay). Ask which job a free agent could start.
2. Release 02. Then release 01. Neither job has started. The ready count stays at one, but the next job switches from 02 to 01.
3. Release all six. One job can start in each chat. Now make chat A busy. Only two jobs can start.
4. [Compare a queue that enforces strict order](https://huggingface.co/spaces/Cryptojim/agent-queue). Explore all 512 combinations. The rules differ in 148 of them. That count describes the exercise. We didn’t estimate how frequently such cases occur in use.

[Watch the 40-second replay](https://www.youtube.com/watch?v=-4EkhuQrmAQ) · [Read the Python tutorial](https://dev.to/utlyzelabs/which-job-can-an-ai-agent-start-a-512-case-queue-test-in-python-1hhe) · [Inspect the notebook](https://github.com/h3ro-dev/utlyze-labs-notes/blob/main/notebooks/agent-queue.ipynb) · [Open in Colab](https://colab.research.google.com/github/h3ro-dev/utlyze-labs-notes/blob/main/notebooks/agent-queue.ipynb)

The zip includes everything needed for a local demonstration. Expand it and open `example/queue.html` in a browser. The Jupyter notebook uses Python 3 with no extra packages. It reads no private logs and calls no outside services.

## About Utlyze

James Brady founded Utlyze. His team builds software that gives AI agents work, checks what they finish and helps the next agent pick up where the last one left off. The project includes [BORG](https://github.com/h3ro-dev/borg) for shared memory, [User Lab](https://github.com/h3ro-dev/user-lab) for browser tests and [Plimsoll](https://github.com/CryptoJym/plimsoll) for connecting coding costs to merged work.

Utlyze ran the system described here. James directed the work. Rowan and other AI agents prepared the analysis, text, illustrations, code and tests. The replay uses generated narration and music.

[Utlyze Labs](https://www.utlyze.com/notes?tag=utlyze-labs) · [Contact the editors](mailto:utlyzelabs@gmail.com) · [Report a discrepancy](https://github.com/h3ro-dev/utlyze-labs-notes/issues/new)
