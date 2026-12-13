# One Mac, two clocks and a speed estimate we had to correct

Utlyze Labs · December 13, 2026 · [Original interactive article](https://www.utlyze.com/notes/one-mac-two-clocks)

Our first estimate gave a busy Mac Studio credit for about 184 tokens a second. When we divided the actual output by the time the batch took, we got about 123. Both numbers came from the same run.

We had multiplied a typical request's writing speed by the number of requests. That shortcut skipped the time the machine spent doing other parts of the job. We also picked the higher of the two middle readings when we calculated the median.

![On one M3 Ultra, output for the whole batch rose from 38.98 to 122.65 tokens per second at 1 to 16 requests. Median per-request decode fell from 43.00 to 10.84. Five single batches on one model.](../figures/mac.png)

## Two clocks on one Mac

A token is a piece of text. The model server reports how quickly each request generates those pieces once it starts writing. For the whole batch, we started a clock before submitting the requests and stopped it after the last response came back. That clock includes reading the prompts and waiting for every request to finish.

Each request read 512 input tokens and produced 256. At 16 simultaneous requests the machine produced 4,096 tokens in 33.40 seconds. The timer recorded 122.65 tokens per second before the elapsed time was rounded for the log.

The two middle readings for individual requests were about 10.23 and 11.45 tokens per second. Their average was 10.84. Even multiplying the corrected median by 16 would answer the wrong question about the batch.

## Where another eight requests got expensive

| Requests at once | Median decode per request, tokens/s | Whole batch, tokens/s |
| ---: | ---: | ---: |
| 1 | 43.00 | 38.98 |
| 2 | 31.69 | 54.55 |
| 4 | 22.30 | 72.37 |
| 8 | 18.94 | 109.22 |
| 16 | 10.84 | 122.65 |

Going from 8 to 16 requests gained about 12% in total output per second. Each request at the median lost about 43% of its writing speed. The eight-request batch took 18.75 seconds.

If people share a machine with a background queue, measure both clocks before choosing how much work to admit at once. For an interactive product, we'd also time the wait for the first visible word. We didn't measure that here.

## What this corrects

Our October 31, 2026 test used one M3 Ultra Mac Studio with 512 GB of unified memory, an 80-core GPU and other work on the host. We served the Huihui variant of Qwen 3.8 Flash Next in UD-Q4_K_XL GGUF with llama.cpp build 5047748 on Metal. We used fresh prompts drawn from source code. Each concurrency level ran once. We measured speed and did not grade answers.

Our [Agent Factory Floor calculator](https://localvssota.utlyze.com/) uses the earlier per-request estimates. Use the wall-clock column here for this batch. Apple's [MLX inference study](https://machinelearning.apple.com/research/mlx-distributed-inference) and the [llama.cpp batched benchmark](https://github.com/ggml-org/llama.cpp/blob/master/tools/batched-bench/README.md) illustrate why the software, model, input length and timing method belong beside a speed claim.

Download the [31 request timings](https://www.utlyze.com/labs/2026-12-13/mac.csv) or [run the calculation](https://www.utlyze.com/labs/2026-12-13/utlyze-labs-data.zip). The measured batch rate repeats on every row of its batch. Count it once.



---

[Recount the rows](../data/2026-12-13/README.md) · [All field notes](../README.md)

Utlyze Labs used AI assistance for analysis, writing and visual presentation. The measurements and sources are linked above.
