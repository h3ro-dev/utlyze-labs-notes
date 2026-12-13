# The score fell by one. Which 23 answers changed?

Utlyze Labs · December 13, 2026 · [Original interactive article](https://www.utlyze.com/notes/one-less-correct-answer-23-changes)

Reversing a list of records changed which answers passed in 23 cases. The total score moved by just one.

In a December 2026 Workgrade test, AI systems got 396 of 435 decisions right. We reversed the order of the records, keeping the right answers the same. The systems got 395 right. One item on the new list switched a customer from an email to a phone call.

![Out of 435 matched decisions, 12 correct answers became wrong and 11 wrong answers became correct. The total fell from 396 to 395. Twenty-three pass or fail results changed.](../figures/order.png)

## The invoice that changed the next step

The invoice was $1,290. The customer had paid $345 and had a $220 approved credit. That left $725. The fictional desk calls when at least $800 is due. Everyone else gets an email.

In the first run, DeepSeek V4.1 Flash chose record B, calculated $725 and recommended email. With the five records in reverse order, it chose B again, returned $820 and recommended a call.

The citation checked out. The arithmetic and the action both changed. [Open the invoice and compare the two answers](https://workgrade.org/research/?test=order&industry=finance&model=deepseek-v4.1-flash-1017-iq2-xxs&slot=reverse#order).

## How a net loss of one hid 23 changes

We matched every decision to itself, by task and configuration. There were 384 passes both ways and 28 failures both ways. Of the rest, 12 went from right to wrong and 11 went from wrong to right.

The changes clustered. Eight of 29 configurations accounted for all 23. Two accounted for 13. In 12 of the 23 changes the system identified the correct source both times. In 10, its recommended action changed. Those groups overlap.

## What happened when we kept the order

The invoice has one more twist. We gave that configuration the original list twice more. It returned $725 once and $755 once. Both answers recommended email. Even without reversing anything, an answer could move.

Across all 435 pairs, 393 passed on all three original-order calls. Another 35 never passed. The remaining 7 changed pass status at least once. Of the 23 changes after reversal, 18 came from cases that had been consistent on all three original-order calls. Repetition helps expose variability. We still cannot assign every change to ordering.

## What to put beside the score

Print the losses and the gains separately. Then look at the action someone would have taken. Two systems can have nearly identical totals while disagreeing about which customer needs a call.

[CheckList](https://aclanthology.org/2020.acl-main.442/) established a practical way to test behavior under small changes to input. [Beyond the Mean](https://arxiv.org/abs/2604.27405) examines answer changes across model versions. Our comparison holds the configured route fixed and changes record order within a set of synthetic work orders.

Utlyze operates [Workgrade](https://workgrade.org/research/). We submitted 15 tasks together in each call, with one task per industry. Of 30 configured routes, 29 returned both orders and both original-order repeats. The 435 decisions share calls and include related model families. A pass requires the right record, quantity and action. A change between two wrong answers does not count as a pass/fail change.

Download the [four sets of scored answers](https://www.utlyze.com/labs/2026-12-13/records.csv) or the [analysis scripts](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip). The [original data](https://workgrade.org/api/v1/context-study.json) and [signed receipt](https://workgrade.org/api/v1/research-receipt.json) are public.

## Inspect the invoice

![Workgrade's record comparison shows how the selected amount and recommended action changed.](../figures/workgrade-invoice-reversal.png)

---

[Recount the rows](../data/2026-12-13/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance for analysis, writing and visual presentation. The measurements and sources are linked above.
