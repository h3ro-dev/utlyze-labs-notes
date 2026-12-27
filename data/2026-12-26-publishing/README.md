# What changed when we stopped making one site wait for another?

[Compare the batches and play the edits](https://www.utlyze.com/labs/publishing) · [Read the field note](https://www.utlyze.com/notes/publishing-in-parallel) · [Print the two pages](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Publishing.pdf)

The first study looks at time and successful publications for Of One and related sites sharing a publishing job. The second looks at how people found one episode of Utlyze Lab Notes on YouTube. The two studies use separate records and separate units.

## Recount the rows

Download [the offline copy](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Publishing.zip), unzip and run `python3 check_publishing.py` in that folder. Python 3.9 or later works with no extra packages. Compare your output with [results.txt](results.txt). Open `index.html` for the interactive version.

## The publishing job

The source is our own version history. Each row of [batches.csv](batches.csv) represents one recorded day from September 24 through December 26, 2026, in Denver. There are 326 saved versions covering 290 distinct combinations of site and date. A record's date stays the same if a job runs again. A missing job with no saved record would be invisible here. We cannot count uncaptured attempts or infer the number of planned posts.

On November 19, after that morning’s batch, we changed the publishing loop. Each site used to wait for the previous one to finish. We started the independent jobs together and waited for each result, including failures, before saving the batch. The clock runs from the earliest recorded start to the Git commit saving the first records together. It includes the work and the delay until the save. The records do not measure anyone’s labor, what time every individual post first became visible or when anyone read it.

| Comparison | Pairs | Faster after | Median minutes before → after | Jobs published on first save |
| --- | ---: | ---: | ---: | ---: |
| Same weekday | 13 | 11 | 95.3 → 27.6 | 31/42 → 36/42 |
| Same weekday, all jobs successful on both days | 6 | 6 | 120.5 → 28.2 | 20/20 → 20/20 |
| Same sites | 9 | 9 | 63.8 → 26.0 | 20/21 → 21/21 |
| Same sites, all jobs successful on both days | 8 | 8 | 58.5 → 26.8 | 18/18 → 18/18 |

**Weekday match.** Pair each date from November 6–19 with the date 14 days later. November 7 had two first saves. Exclude it and its partner from timing. The other 13 pairs match on job count and the split between the two codebases. Sites rotated. The two slower pairs both started with an earlier day on which every job failed. One of the faster pairs ended with zero publications. That is why the complete-day view matters.

**Site match.** Search the full period for every timed group of at least two identical sites on both sides of the change. Each of the nine qualifying groups appeared once on each side. This holds the site list fixed and allows weekdays, calendar distance and articles to change. A date can appear in both approaches. Do not add their sample sizes. All comparisons were chosen after examining the records. These are descriptive medians of each side, with no estimate of causal effect. Draft correction, retries and other changes overlapped.

**Later dates.** From December 4–26, all jobs succeeded at the first save on 18 of 23 days. Their median was 25.4 minutes. On all 23 days together, 62 of 71 jobs succeeded on first save and 64 of 71 by the last save. This window overlaps the site match.

**What counts as published?** We checked the final 259 positive results against a successful build, a recorded live check and a matching publication commit. Deployment tracking recorded 225 ready and 34 untracked. We did not revisit every page for this study. Of 47 jobs left open on the first save, 16 recovered the same day. They first stopped during writing (10), draft checks (3), builds (2) or verification (1). Zero first-save successes became failures. Some repeats involved manual changes. The 31 still open at the end were 12 build failures, 9 rejected drafts, 6 verification failures, 3 writing failures and 1 unfinished job.

**Two checks on quality.** Compare final records with a draft check in the 30 days before and after November 15, excluding that day. Rejections fell from 7/93 to 0/91, with another 0/35 on December 16–26. Nine corrected drafts addressed eleven issues from November 15 onward. All nine published. One is also among the 16 recoveries. During a separate incident, completed builds in the main codebase went from 24/24 passing on December 5–14 to 0/6 on December 15–16 and back to 27/27 on December 17–26. The two daily tables cover several kinds of outcomes. A successful build alone does not prove a post reached its page.

### Reading batches.csv

| Column | Meaning |
| --- | --- |
| day, period | Journal date and position relative to the code change. November 19 counts as before. |
| batch | An anonymous identifier for one set of sites. Identical sets receive the same identifier. |
| jobs, secondary_jobs, versions | Distinct site jobs, the subset in the second codebase, and all saved versions for that day. |
| first, final, recovered | Published at first save, at last save, and changed to published between those saves. |
| timing, elapsed_s, start_gap_s | Timing status, elapsed seconds to first batch save, and seconds between first and last starts. Empty intervals mean unavailable. September 24 lacks a start. November 7 has a split save. |
| shared_with_day_14 | Count of sites also in the batch 14 days later. Available for the first half of the weekday comparison. |
| checked, rejected | Draft checks and failures among final records. |
| corrected, problems, corrected_and_recovered | Corrected drafts, initial issues on those drafts, and overlap of corrections with first-to-last recoveries. |
| primary_builds, primary_passed | Final records with a build step in the main codebase, and the subset that passed. |

We release daily counts, durations and anonymous set matches. The script verifies the arithmetic on those aggregates. Reconstructing site membership, commit timestamps or upload history requires our private originals.

## The video edits

[uploads.csv](uploads.csv) lists the [episode](https://www.youtube.com/watch?v=uDBc1wbk-IY), ten clips and six chapter edits. The release dates span October 31 to November 3, 2026 in Denver. We matched source files to our upload records by length and content digest and checked each public video ID. The title column drops the common episode suffix. Length is in seconds to one decimal. Views are cumulative at the same December 26 YouTube sync, 5:30 p.m. Denver. Current counters may differ.

| Format | Uploads | Views | Median per upload |
| --- | ---: | ---: | ---: |
| Episode | 1 | 24 | 24 |
| Clips | 10 | 5,159 | 426.5 |
| Chapter edits | 6 | 659 | 46 |
| All edits | 16 | 5,818 | 181 |

The last line combines the previous two. The 17 uploads recorded 5,842 views in total. The smallest edit by view count had 13 and the largest had 1,283. Fifteen of 16 edits exceeded the episode. Each had its own subject, release time, title and chance to appear in a feed. The counts cannot distinguish people from repeat views, identify a funnel to the episode, separate paid distribution from unpaid distribution or tell us how many people tried what they saw.

James Brady and Utlyze Labs · December 2026
