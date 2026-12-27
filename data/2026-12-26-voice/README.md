# Did it stay quiet?

[Play two examples](https://www.utlyze.com/labs/interrupt) · [Read the story](https://www.utlyze.com/notes/after-the-interruption) · [Download all 72 recordings and the offline player](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Voice.zip)

We tested a browser player we built at Utlyze. When you interrupt an answer, will the rest of it come back? Will the next answer still play?

| When we sent the two late pieces | Browser code | Old audio played | With the old reply ID | Without an ID | Both parts of new answer played |
|---|---|---:|---:|---:|---:|
| Waiting for next answer | Earlier | 18/18 | 18/18 | 18/18 | 18/18 |
| Waiting for next answer | Revised | 0/18 | 0/18 | 0/18 | 18/18 |
| Waiting for next answer | December | 0/18 | 0/18 | 0/18 | 18/18 |
| After new answer started | Earlier | 6/6 | 6/6 | 6/6 | 6/6 |
| After new answer started | Revised | 6/6 | 0/6 | 6/6 | 6/6 |
| After new answer started | December | 6/6 | 0/6 | 6/6 | 6/6 |

The last column checks that both intended pieces played in full. An old sound can still come between them. The two middle columns count the same runs and overlap.

## Check it yourself

Unpack the ZIP. Open `index.html` in a browser to listen and compare. Use “Ask the room first” to hide the results, or start a group with [the pause](https://www.utlyze.com/labs/interrupt#quiz) followed by [the new reply](https://www.utlyze.com/labs/interrupt#vote-next). Run `python3 hear_replay.py` in this folder with Python 3.9+ and assertions enabled to verify the files and print the counts. Only the Python standard library is needed. Compare with [results.txt](results.txt).

- [runs.csv](runs.csv) contains one row per trial. [audio](audio/) contains the corresponding 24 kHz, 16-bit, mono WAV files. Each file is a browser output recording. It contains synthetic tones and silence. There are no microphones, spoken words or caller data in this study.
- [hear_replay.py](hear_replay.py) reconstructs sample patterns at the seven input frequencies. It locates each packet, checks the entire file against those patterns and silence, verifies the order and recomputes the two counts and the gap. An unexpected partial tone fails verification. Hashes in the CSV cover the original PCM payload only. SHA256SUMS covers entire files.
- You can check the measurements from the captured audio. The private application code and test runtime are outside this download.

## One trial

We took the actual call controller and player immediately before and after the September change and compared both with our December 26 snapshot. We bundled the three with the same dependencies. Each trial ran in a fresh browser context on one machine in headless Chrome 159 with a local simulated socket, a silent output device and the real Web Audio rendering path. An AudioWorklet copied samples at the output. The test sent scripted events directly to the browser. It did not exercise the server’s filtering, a provider, real speech, device hardware or the phone network.

1. Play 330 Hz for 80 ms. Observe the buffer drain and wait 200 ms before sending 440 Hz for 80 ms in the same answer.
2. Start a 1,000 ms tone at 550 Hz in a second answer. Interrupt it once the monitor has seen more than ten active audio blocks. Check that output goes quiet.
3. Send two 140 ms packets. The 660 Hz tone carries the interrupted reply’s ID. The 770 Hz tone has no ID. Change only the timing and order of these packets relative to cancellation and the next answer as described below.
4. Start the next answer with 210 ms at 880 Hz. Send a delayed cancellation notice for the previous answer. Continue the new answer with 100 ms at 990 Hz without an ID.

**While waiting**, the two late packets arrived after a requested 45, 90 or 135 ms delay from the interruption, before the first cancellation notice. Wait 615 ms after that notice before opening the next answer. Each of the three delay groups used all six possible orders of the three versions once, for 18 trials per version.

**During the next answer**, we waited about 90 ms to send the first cancellation notice, then waited 615 ms for the new answer. We submitted the two late packets immediately after the new answer’s first packet, before the delayed cancellation notice and the 990 Hz continuation. They arrived after the new answer began at the input, before it finished playing. Again we used all six version orders. This is a boundary test. We deliberately injected an unlabelled packet that could be mistaken for part of the current answer, much like the legitimate 990 Hz continuation.

Six exploratory runs informed the design and are excluded from all counts. The observations concern these three builds and these event sequences. A server or provider can reject or identify the packet upstream. These trials cannot estimate real incident rates or separate the effects of all the changes shipped together.

## A separate pause in the same recordings

In the first 18 trials per version we counted samples between the end of the first 80 ms tone and the start of the second. The gap includes the requested 200 ms wait, the time to observe the drained buffer and any playback delay. The original player allowed 180 ms of lead time when it scheduled a fresh buffer. The revision used a persistent playback queue.

| Version | Shortest gap | Median | Longest gap |
|---|---:|---:|---:|
| Earlier | 389.3 ms | 400.0 ms | 410.7 ms |
| Revised | 208.0 ms | 218.7 ms | 229.3 ms |
| December | 208.0 ms | 218.7 ms | 229.3 ms |

This measures a gap between two tones. Total voice response latency includes many other factors. The input used an intentional stall. Nothing here establishes how the two designs handle jitter on a live call.

## Reading the rows

Blocks 1–6, 7–12 and 13–18 cover the three delays. Blocks 19–24 cover the second scenario. Order gives each version’s position in that block. Requested and measured delays apply only to the first scenario and use milliseconds on the page clock. The cut, late packet dispatch and new start markers use the browser audio clock, in samples relative to the start of the WAV. For the second scenario the late sample field is blank because dispatch followed the new packet in the same JavaScript turn. The sample clock is block based. It should not be used to infer a precise response time at a speaker. Binary columns use 1 for present and 0 for absent.

Utlyze Labs · James Brady · Tested December 26, 2026 in Denver.
