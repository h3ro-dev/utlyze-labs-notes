# Every cell was right. The instructions were wrong.

Utlyze Labs · December 13, 2026 · [Original interactive article](https://www.utlyze.com/notes/perfect-tables-wrong-instructions)

All 108 entries in the time-zone table were correct. Then the AI told the next person to move the clock the wrong way.

A colleague following that instruction could have acted an hour early. The assignment was a simulation using real public calendars. Nobody moved money or changed a live schedule. The mistake helped us see what our spreadsheet checks were missing.

![Across five studies with 288 submissions, 217 had every table entry right. Of those, 136 passed the full review, 70 failed other checks with no material error, and 11 had a material error.](../figures/handoffs.png)

## We went back through five studies

In December 2026 we reviewed 288 submissions from five studies of AI research tasks. In 217, every required table entry matched the source. Only 136 passed the full handoff. That left 81 submissions with perfect tables that failed another requirement.

Eleven of those 81 carried an error the reviewer judged material. The other 70 missed requirements such as a reproducible evidence trail or a complete explanation. It would be a mistake to call all 81 dangerous.

The time-zone example comes from a group of four banking and securities assignments. Across 48 submissions in that group, 3,922 of 3,984 required cells matched. Of the 39 submissions with perfect tables, 6 carried a material error. Three guided attempts at the time-zone assignment each got all 108 entries right and still gave a faulty instruction.

## Did a written guide help?

Each study compared three setups. The first could browse, inspect documents, search and calculate. The second also had tools for reading structured source data. The third added a selected procedure to those tools. We built the tools and the procedure selector at Utlyze.

In the banking study, complete handoffs went from 9 of 16 with tools to 6 of 16 with guidance. On matched attempts, three passes became failures and none moved the other way. Two matched sets included extra documentation reads. Removing those sets left 8 passes with tools and 6 with guidance out of 14.

Other studies ran the other way. For product notices, adding guidance took the count from 6 of 16 to 9 of 16. For freight and returns, both setups passed 11 of 16. Even there, four attempts improved and four slipped. The results depend on the work and the procedure.

| Study | Browser | With tools | With tools and guide |
| --- | ---: | ---: | ---: |
| Company operations | 10/24 | 14/24 | 15/24 |
| Field decisions | 7/24 | 7/24 | 13/24 |
| Product notices | 6/16 | 6/16 | 9/16 |
| Banking and securities | 10/16 | 9/16 | 6/16 |
| Freight and returns | 2/16 | 11/16 | 11/16 |

## A test you can use

Give one reviewer the table. Give a second reviewer only the recommendation. Ask each what they would do and when. If they would act at different times, reopen the source before the work goes to anyone else.

[SkillsBench](https://www.skillsbench.ai/) measures what procedural guidance adds across tasks. [Agent Skills Can Be Harmful](https://arxiv.org/abs/2608.11888) documents failures that can appear after supplying a skill. Our narrower contribution is a set of paired handoff scores that lets you separate table accuracy from whether someone could use the answer.

## What the rows mean

Each study used two model configurations and two attempts per job and setup. Within each study, matched attempts had the same budget. The five studies tested different builds and some tasks overlap. One earlier procedure lookup returned no usable instructions. We kept it in the assigned group. The 288 submissions describe the files we reviewed. They are not 288 independent jobs or an estimate of customer risk.

One reviewer scored the evidence and decision before matching grades with setup and model labels. Wording and tools could sometimes give the setup away. Full credit required the table, source evidence and decision to pass together, with no material error.

The [score file](https://www.utlyze.com/labs/2026-12-13/handoffs.csv) contains all five studies, with anonymous job and model labels. Use the [analysis kit](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip) to recalculate the counts. The kit omits internal working papers, so it cannot reproduce the reviewer's judgment from scratch.



---

[Recount the rows](../data/2026-12-13/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance for analysis, writing and visual presentation. The measurements and sources are linked above.
