# What should you keep when you switch AI models?

Utlyze Labs · December 13, 2026 · [Original interactive article](https://www.utlyze.com/notes/what-to-keep-when-switching-ai-models)

When you switch AI models halfway through a job, what should you bring along? We tested two options. Keep the working method, or keep the method and a detailed history of the edits that led to it.

The extra history added 43,291 input tokens to the optimization step. Across 60 evaluations, it turned no failures into passes. One pass became a failure.

![On 30 work orders tried in both transfer directions, the retained method passed 14 of 60 and full edit history passed 13 of 60. History used 136,303 optimizer input tokens against 93,012, up 46.5%.](../figures/sim.png)

## Why we tried carrying the history

In [Self-Improvement Memory](https://lucasxinyu.github.io/sim/), Xin Yu and colleagues ask whether an agent that improves its own working method can benefit from a record of past revisions. On coding tasks, they found a mean advantage of 2.36 score points for the history condition. It finished higher in nine of ten paired continuations.

We wanted to know what would happen on shorter work orders after a change of model. An example of a method in our test is to reconcile amounts, units and rounding against the current terms before answering. A revision record adds what changed, why the optimizer tried it, what it predicted and how the edit scored.

## What we held constant

In December 2026 we used 94 fictional work orders across 15 industries from [Workgrade](https://workgrade.org/), which Utlyze operates. We used 64 for development and set aside 30 for the final test. The models were Qwen 3.8 27B and Llama 3.1 8B, both running locally. We tested the switch in both directions.

The optimizer could choose among seven ways to present the task. For each of five groups in each direction, we gave both continuation strategies the same starting method and two more rounds to improve it. We froze their choices before scoring the held-out cases. Each of the 30 orders was evaluated on both target models.

## One different outcome

The method alone produced 14 complete passes. The method plus history produced 13. The other 59 outcomes tied, including 46 failures both ways. Both strategies got 112 of 240 individual fields right.

The one lost pass was a real-estate work order on Qwen. The method that emphasized arithmetic got all four fields. The method selected with history emphasized response requirements and got three. You can find that pair as order-27 in the score file.

A fixed method chosen on each target model's development cases passed 15 of 60. Against that comparison, the history strategy gained two passes and lost four. Which baseline you choose matters.

## The extra reading

The optimizer took 93,012 input tokens with the method alone and 136,303 with history, an increase of 46.5%. Both figures cover 40 logical requests on the target side. The counts exclude generating the work-order answers and do not account for cache savings. Caching and pricing determine what that input costs.

The original [paper and methods](https://arxiv.org/html/2611.18856v2#S4) address a different workload and a longer search. Our short adaptation leaves plenty of room for another result. We reused 30 tasks, limited the menu of changes and counted formatting failures. Related work on [comparing search methods](https://arxiv.org/abs/2607.12227) makes a useful case for testing simple alternatives at a matched budget.

For a migration, we'd first save the current method. Then we'd give the revision history a separate trial with a fixed budget and count which previously failed jobs it rescues.

Download the [paired outcomes for all nine strategies](https://www.utlyze.com/labs/2026-12-13/continuations.csv), [optimizer token counts](https://www.utlyze.com/labs/2026-12-13/optimizer-inputs.csv) or [analysis kit](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip). The outcomes reuse scores where strategies selected the same method. The file contains no private prompts or held-out answers.



---

[Recount the rows](../data/2026-12-13/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance for analysis, writing and visual presentation. The measurements and sources are linked above.
