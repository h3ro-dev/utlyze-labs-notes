User Lab | Utlyze Labs
https://www.utlyze.com/notes/user-lab-browser-tests

Open lost-reply.html to try the fictional example offline. It changes only
the state of the page. Reload the file to reset it.

With Node.js 22 or later, open a terminal in this directory and run

    node check-study.mjs

The script checks the consistency of benchmark-data.json. It sums the
three separate windows, a simultaneous control and the assigned fleet
workload. It checks the worker counts, full and partial rounds, and the
reported totals for first outcomes. The synthetic visits ran on December
15 and 16, 2026. The script does not execute the apps or reconstruct
private traces.

The real browser exercises are available at
https://github.com/h3ro-dev/user-lab/tree/52e694ee6e48fa7320d472ce3bbeca643f9e2dca

On macOS, verify the files with shasum -a 256 -c SHA256SUMS.
On Linux, use sha256sum -c SHA256SUMS.
