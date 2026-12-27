On November 12, the third site in our publishing run waited 69 minutes for its turn.

It needed nothing from the first two.

We’d written a loop. Pick a site, write its post, run the checks, build the site, check the live page. Then pick the next site. If the first job took half an hour, the second job spent half an hour waiting to start.

We changed the loop on November 19. Each site could start its own work. We kept a result for every site, including any that failed.

The same three sites came around again on December 1. This time the third job started 37 milliseconds after the first one. All three posts passed on both days. The time from the first start to the save that recorded all three results fell from 101.3 minutes to 39 minutes.

[See the other eight groups of sites that ran together twice.](https://www.utlyze.com/labs/publishing#sites)

## The fastest day was awful

We had a four-site batch on November 9 that took about ten seconds. It published nothing on the first try.

That day would look great in an average. So we kept two numbers on the same line. How long until we had the results? How many posts actually got through?

Across 94 days, we found nine groups of sites that ran together on both sides of the change. All nine finished sooner. Twenty of 21 posts made the first save before the change. All 21 made it after.

If you keep only groups that got every post through both times, you’re left with eight pairs. Median time fell from **58.5 minutes to 26.8 minutes**.

## Try matching by weekday

We also paired each day in the two weeks before the change with the same weekday two weeks later. One early batch saved its results in two pieces, which left us 13 pairs we could time the same way. Jobs matched in number, but the sites rotated.

| Which pairs count? | Earlier median | Later median | Faster |
| --- | ---: | ---: | ---: |
| Every timed pair | 95.3 min | 27.6 min | 11 of 13 |
| Every post went through both times | 120.5 min | 28.2 min | 6 of 6 |

The second line covers 20 posts on each side. We timed the run through the save. We don’t have a measure of anyone’s labor.

We changed other things during that stretch too. We gave the writer a chance to correct a rejected draft. People reran jobs. The stories themselves were different. These are observations from our own publishing work on Of One and related sites. The two ways of matching reuse some days.

## The question we kept

Does the next job need anything from the one ahead of it?

A page needs a draft before we can check the writing. A live check needs a page. We kept those steps in order. The third site had been waiting on two unrelated stories because we’d put them above it in a list.

[Change the comparison and inspect the 94 days.](https://www.utlyze.com/labs/publishing) The [data and counting script](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/data/2026-12-26-publishing) include the misses.

We asked a different question about a recording in the same collection. [Would you have found the full episode or one of the sixteen edits?](https://www.utlyze.com/labs/publishing#videos)
