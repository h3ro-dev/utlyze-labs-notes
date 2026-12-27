# Our file index won 265 searches. Where did it lose?

[See the experiment](https://www.utlyze.com/notes/when-search-loses) · [Compare the recorded searches](https://www.utlyze.com/labs/measured#search) · [Data and code](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/data/2026-12-26-measured) · [One-page handout](https://github.com/h3ro-dev/utlyze-labs-notes/blob/main/press/2026-12-26-measured/utlyze-search.pdf)

Utlyze Labs · December 26, 2026 · James Brady (direction and publication), Rowan and GPT-6 (test, analysis, writing and graphics)

Search for `queue` in three of our projects and you get 227 files. Search for `agent` and you get 255.

On one of our Macs, the first search went faster with the index we built for our AI agents. The second went faster if we just read the files.

We tried each one four times. The winner never changed for either word.

## What the index had to check

We work on a few projects at once. [BORG](https://github.com/h3ro-dev/borg) shares memory between agents. [Plimsoll](https://github.com/CryptoJym/plimsoll) tracks what a coding session used. [User Lab](https://github.com/h3ro-dev/user-lab) tries things in a browser. Looking up a piece of work can mean searching all three.

We took 1,427 text files from those projects and ran our index against ripgrep, a tool that can search the files directly. We asked both tools to list every file whose contents included the term, ignoring case.

The index can rule out a lot of files without opening them. Take the word `agent`. A file has to contain `age`, `gen` and `ent`. But a file with “page”, “general” and “event” has all three. We still have to read the candidate to find out if the word is there.

We ran a separate check to count how many files made it to that last step.

| Search | Files to check | Files that matched | Checked and discarded |
| --- | ---: | ---: | ---: |
| Search for `queue` | 228 | 227 | 1 |
| Search for `agent` | 620 | 255 | 365 |

On the M4, the median time for `queue` was 20.01 milliseconds with a direct scan and 7.81 with the index. For `agent` it was 19.19 and 21.23. We counted candidates outside the timed runs. We can show the extra work. We didn't time each part of it separately.

[Compare the recorded searches on all three Macs](https://www.utlyze.com/labs/measured#search)

## What if you have to build the index first?

We picked 24 terms, including `request_id`, `stale` and `the`. Each got a warm-up, then four timed comparisons on each Mac. Both tools went first twice for each term. The clock included starting a process and collecting its output.

The index finished first in 265 of 288 comparisons. The file lists matched every time. Python also checked the answers against the contents of every file.

Here's what it took to run all 96 searches on each machine. We added the time to list the files and build the index once.

| Mac | Direct scans | Indexed searches with setup | Time saved |
| --- | ---: | ---: | ---: |
| M3 Ultra | 13.342 s | 7.161 s | 6.181 s |
| M4 Pro | 2.623 s | 1.539 s | 1.084 s |
| M4 | 1.986 s | 1.384 s | 0.602 s |

On that M4 it took about 66 milliseconds just to get the index ready. For a single search for `queue` on a fresh checkout, we'd take the scan.

## Give it a job it can't skip

We made 8,192 files of equal size. We put an identifier in one file, then tried other identifiers at different frequencies. Six different identifiers at each frequency gave us 504 more comparisons across the same three Macs.

When one file matched, the index won all 72 comparisons. When every file matched, it won two.

That's the test we'd add to a demo of any tool that saves work by skipping it. Give it one job where it can skip almost everything. Then give it one where it has to look at everything. Count the files it had to check along the way.

## What you can verify

We used ripgrep 15.2.0 and a fixed copy of each project on December 26, 2026. The Macs had other work going on. We didn't measure cold starts from disk, changing files or network searches. Compare the two methods on the same machine. Load varied between machines.

[Download the rows and read the method](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/data/2026-12-26-measured). The Python check recounts the timings and rebuilds the expected file lists. With the three public checkouts it also reconstructs the candidate counts. Repeating our exact timing runs requires Utlyze's internal index program.

[See what changed in the rest of our work](https://www.utlyze.com/labs/measured), including the same 30 alarms before and after a rebuild, three missing hotel messages and a soundtrack edit across 36 exports.
