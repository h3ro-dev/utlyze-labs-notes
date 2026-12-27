I can make our voice assistant stop talking and still fail a very simple test.

Did it stay quiet?

In the earlier build we cut off an answer. The player stopped. Two pieces of the old answer were still on their way. By the time they got to the player, it had gone quiet. It played them both.

[Hear the difference in about four seconds.](https://www.utlyze.com/labs/interrupt#listen)

## Give every answer a name

We changed how our browser player keeps track of a reply. When you interrupt, it remembers which answer you cut off. If another piece of that answer comes in, the player can throw it away. It can also ignore a piece with no name while it’s waiting for the next answer.

We tried it with tones. We could tell exactly which pieces came back by checking the pitches in the recording.

While the player was waiting, the earlier code let the old answer back in 18 times in 18 tries. The revision let it back in zero times. The next answer played in full every time. We got the same result when we repeated the test on our December build.

## Then we moved two sounds

We held the same two pieces until the player had begun a new answer. One piece carried the old answer’s name. The other had no name.

The player threw the first one away. It played the second one right in the middle of the new answer. Six tries, six times.

Try the second setting in the [listening test](https://www.utlyze.com/labs/interrupt#next). Listen for the little step down in pitch.

We sent those pieces straight to the browser. The server has its own checks. This tells us what one player does with that input. It can’t tell us how often a caller gets that input, or if they ever do.

The next time someone shows me how quickly a voice stops, I’m going to wait for the next sentence.

[Check all 72 recordings and the count.](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/data/2026-12-26-voice)
