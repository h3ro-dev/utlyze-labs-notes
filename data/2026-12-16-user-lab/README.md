# User Lab browser study mirror · December 16, 2026

Mirror added December 19, 2026 to give developers and automated HTTP clients an anonymous, edge-free copy of the published evidence for [The refresh that got past 480 checks](https://www.utlyze.com/notes/user-lab-browser-tests) (published `2026-12-17T02:33:00Z` / December 16, 2026 MST, `utlyze-website` commit `cc3398c0`).

## Why this mirror exists

1. Plain Python `urllib` clients receive `HTTP 403` at `utlyze.com`'s edge. Every file in this directory and in GitHub release [`2026.12.16-user-lab`](https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/2026.12.16-user-lab) downloads anonymously without a browser User-Agent.
2. When fetched standalone from `utlyze.com` with a browser User-Agent, Cloudflare Web Analytics injects a 367-byte `cloudflareinsights.com/beacon.min.js` tag into `lost-reply.html`, changing its SHA-256 from `3839ec09...` (`10,084` bytes) to `66c2f645...` (`10,451` bytes). Both `user-lab-study.zip` and this GitHub mirror preserve the unmodified `10,084`-byte `lost-reply.html` that matches `SHA256SUMS`.

## Verify offline

Requires Node.js 22 or later and standard shell utilities. No network connection is needed.

```sh
cd data/2026-12-16-user-lab
shasum -a 256 -c SHA256SUMS
node check-study.mjs
```

To run the 156 live cross-engine Playwright recovery checks (`Chromium`, `Firefox`, `WebKit`), clone the pinned MIT repository [`h3ro-dev/user-lab`](https://github.com/h3ro-dev/user-lab) (study pin: [`52e694ee`](https://github.com/h3ro-dev/user-lab/tree/52e694ee6e48fa7320d472ce3bbeca643f9e2dca)) and run `npm ci && npx playwright install chromium firefox webkit && npm run recovery && npm run check:study`.

## Baseline note (web chart vs. PDF)

`benchmark-data.json` records two five-minute baselines against the 9-Mac, 99-worker fleet (`5,098` full-round visits = `4,994` passes + `104` known reproductions across 3 trials taking `289.510 s`, `288.138 s`, and `296.932 s`):

- **Separate 4-worker controls (`494` visits: `188 / 234 / 72`):** ratio **`10.32×`** — plotted in `user-lab-benchmark.png`, `user-lab-benchmark-mobile.png`, and the web article's `<BrowserVisits />` chart.
- **Simultaneous 12-worker / 3-Mac control (`1,018` full-round visits: `654 / 224 / 140`; `1,095` all on-time visits including `77` partial-round visits):** ratio **`5.01×`** (full rounds) or **`4.66×`** (all on-time visits) — plotted on Page 4 of `user-lab-study.pdf`.

## Checksums

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `user-lab-study.zip` | 7188 | `262c67ac5a4019482a34862a12ec2d6af2af6f9c6aae84f0748a87f17e4123c9` |
| `user-lab-study.pdf` | 118643 | `62969f97fbae29b576ce4314aa4ba03ae10d5bebccfb124dd5096774c5f716f1` |
| `benchmark-data.json` | 2593 | `5084f6681c7f5b15e039ef42a16c5a4955e993a95663177a393f5bfbf514acd9` |
| `check-study.mjs` | 4063 | `5cd28f7aa2a7e7195a615cd23efd923deb2b348a892af7fe1962e0c66d0fd602` |
| `lost-reply.html` | 10084 | `3839ec099590ea931af9f07328f4881bc82337f84468bf4ff047b4b031b8d34f` |
| `README.txt` | 898 | `8613afba003679a7f3abfd3aea7f11dd1b2685c185139e0c61f72e6b904b929a` |
| `SHA256SUMS` | 327 | `4432a68374819895f1336cc10b9b59ee95943884ffa86c630bee561646cd5123` |

## Scope and license

The public test harness and fixtures in [`h3ro-dev/user-lab`](https://github.com/h3ro-dev/user-lab) and `check-study.mjs` are MIT-licensed. The three underlying product builds (`Operations workspace`, `Coaching workspace`, and `Practice diary`), their raw traces, and the 9-Mac setup remain private. All visits used synthetic records.
