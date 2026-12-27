# Which note did the better filter throw away?

One filter matched our labels on 60 of 84 decisions. A second matched 79. **Four useful notes the first filter kept went missing.** The question in this table is whether to include an individual note in the next task. That differs from asking whether its contents are true.

[Try a decision yourself](https://huggingface.co/spaces/Cryptojim/which-note) · [Download all 84 pairs](https://huggingface.co/datasets/Cryptojim/agent-memory-decisions/resolve/main/data/test.csv?download=true) · [Recount with Python](https://huggingface.co/datasets/Cryptojim/agent-memory-decisions/resolve/main/replay.py?download=true)

## A five-minute exercise

1. Open `t03-negation`. The agent needs to explain an HTTP 304. Would you keep the reminder about the missing response body?
2. Pick `t03-duplicate`. In this case the useful fact is already available. Would you keep a second copy?
3. Compare the same two filters on just the ten rows labeled `negation`. The word matcher gets eight right. Jev gets five. One exclusion both filters share is `t05-negation`. It would never reach a reviewer who only checks disagreements.

The baseline is the recorded lexical-overlap decision. The comparison is the recorded `typesafe-ai/jev` decision on the same note. Both methods used a four-note selection cap. The service returned a model alias. We do not know an immutable model version.

| Word match | Jev | Row count |
| --- | --- | ---: |
| Right | Right | 56 |
| Wrong | Right | 23 |
| Right | Wrong | 4 |
| Wrong | Wrong | 1 |

Here “right” means agreement with the original inclusion label. The benchmark authors assigned the labels in advance. The inputs include deliberately misleading notes and instructions embedded in test text. Read these as examples only. Some labels involve judgment. You can inspect the full prompt and prior facts instead of treating the label as an authoritative statement about the topic.

## What could a second look catch?

Of 84 decisions, Jev skipped 49 notes. Five skips were errors under these labels. Looking only at disagreements would put 27 decisions in front of someone. Looking only where word matching kept a note and Jev skipped it would put 20 in front of them. Both groups contain the same four errors. A perfect reviewer would still miss the fifth. This is a retrospective upper bound. We did not measure reviewers or their time.

## Recount

Place [replay.py](replay.py) next to a `data` folder containing [test.csv](data/test.csv) and run `python3 replay.py`. It needs no dependencies, model access or network connection. Compare with [the saved output](recount.txt).

| Field | How to read it |
| --- | --- |
| id, topic, slice | Original row ID, plain-language topic and original case family |
| question, known, note | The question, any facts already available, and the candidate text |
| keep | The label fixed before scoring. 1 means include the note, 0 means skip it. |
| word_match, jev | The corresponding recorded decisions, with the same encoding |
| change | Agreement with the label, scored separately for each filter. One of `both_right`, `recovered`, `lost` or `both_wrong`. |

## Origin and limits

Utlyze Labs ran the original test in September 2026. We derived these paired rows from its [published JSON](https://www.utlyze.com/notes/jev-memory-filter/heldout-results.json) and checked the decisions against the [separate score table](https://www.utlyze.com/notes/jev-memory-filter/heldout-scores.csv). The source JSON has SHA-256 digest `360b49ab01bed664a64c7c7cf37f1d3520ab062f10e1412ed426e2f991601c16`. The [original note](https://www.utlyze.com/notes/jev-memory-filter) covers setup, scoring and ambiguities. The [wider collection](https://www.utlyze.com/labs/measured#memory) compares the results with other operating tests.

December 2026 recount. We excluded two prompt-development topics, all repeats and all service metadata. The 84 examples are clustered within ten synthetic topics and include 40 useful notes. These are recorded decisions on one fixture, not a measurement of live traffic or downstream task success. The negation comparison and review choices were examined after scoring. Neither should become a routing rule without fresh test cases.

James Brady · Utlyze Labs
