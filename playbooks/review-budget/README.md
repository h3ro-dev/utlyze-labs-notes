# You can review 20 decisions. Which mistake will you never see?

James Brady · Utlyze Labs

We gave two memory filters 84 decisions about whether to keep a note. The word matcher got 60 right. Jev got 79 right. Every time Jev was wrong, it threw away a useful note.

Before you see the labels, divide your time between two piles.

| Pile | What you know before review | Notes |
| --- | --- | ---: |
| A | The word matcher kept it and Jev dropped it | 20 |
| B | Both filters dropped it | 29 |

**You can read 20 notes. How many do you take from each pile?** Write down what you’re trying to learn. You can try this in pairs. One person wants to recover the largest number of useful notes. The other wants to find out where both filters make the same mistake.

## Run it

Download [budget.py](budget.py) and [test.csv](test.csv) into one folder. Use Python 3.9 or newer. The script works offline.

```sh
python3 budget.py
python3 budget.py --budget 12
```

## Open the labels

| From A | From B | Useful notes seen on average | Chance of seeing the shared miss | Chance of seeing all five |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 0 | 4.000 | 0% | 0% |
| 17 | 3 | 3.503 | 10.34% | 5.08% |
| 16 | 4 | 3.338 | 13.79% | 5.18% |
| 10 | 10 | 2.345 | 34.48% | 1.49% |
| 0 | 20 | 0.690 | 68.97% | 0% |

Four useful notes are in A. The fifth is in B. Look at row `t05-negation`. It says a UTF-8 document can omit a byte order mark and gives the three bytes in question, **EF BB BF**. Both filters dropped it. Reviewing every disagreement in either direction would still leave that answer out.

Sampling 16 from A and four from B maximizes the chance of seeing all five on these labels. Even then, you’d only see the full set about once in 19 such draws.

### Check the calculation

The script forms both piles before looking at the labels. It assumes a uniform sample without replacement inside each pile, chosen independently. With `x` reviews from A and `y` reviews from B, each of the four useful notes in A has chance `x/20` of being seen. The one in B has chance `y/29`. Add those five chances to get the mean.

For all five to appear, all four A notes must be among the `x` draws and the B note must be among the `y` draws. In Python that’s `comb(x, 4) / comb(20, 4) * y / 29`. The script independently counts possible subsets with each number of useful notes. Try `--budget 49` to check the far end.

The labels come from one fixed, constructed [evaluation set](https://huggingface.co/datasets/Cryptojim/agent-memory-decisions). Utlyze built the exercise and published the decisions. The result describes how often a row would land in front of you. Your judgment, time per decision and performance on fresh work are separate questions.

[Choose which disagreements to review](https://www.utlyze.com/labs/field/the-review-pile?utm_source=github&utm_campaign=fieldwork&utm_content=review) · [Use this in a class](https://www.jamesbrady.org/fieldwork?utm_source=github&utm_campaign=fieldwork&utm_content=guest)
