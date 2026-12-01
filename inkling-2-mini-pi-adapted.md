# Inkling-2-Mini-pi-adapted: a pi-tuned LoRA for Inkling 2 Mini

Follow-up to `sensenova-loop-9b-vs-inkling-2-mini.md` (which compared the base
Inkling 2 Mini card against SenseNova-Loop-9B). This note covers the
harness-tuned adapter for the same base model.

- Source: https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted
- Retrieved: 2026-12-01 (page crawled 08:08 UTC). All figures below are from
  this card, under the pi harness, unless stated otherwise.
- The Clement Delangue X post Tom shared only linked to this card, so there
  is no separate X content to record.

## 1. What it is

A LoRA adapter for `thinkingmachines/Inkling-2-Mini`, trained with
reinforcement learning in TRL (AsyncGRPO) to work as the model behind the
**pi** coding agent, at the default reasoning effort `high`. A preview
adapter exists for reasoning effort `none`
(`harness-hub/Inkling-2-Mini-pi-adapted-preview`).

Headline, in the card's own words: same accuracy with much less work. With
a generous time budget it solves as many Terminal-Bench 2.1 tasks as the
base model, with 22–33% fewer tool calls and about 40% fewer output tokens
on the tasks both solve. Under a 1-hour limit per task, that efficiency
turns into +13 points on Terminal-Bench 2.1. It does not make the model
more capable when time is unlimited.

## 2. Results

Evaluation setup (applies to every number below): pi 1.7.0, reasoning
effort `high`, temperature 1.0, 131k-token context, up to 32k output tokens
per turn, 100-step limit, HF Sandboxes, vLLM nightly
(`b976fff86af82c559b19aa676f52ea193eb0c188`), adapter loaded as a runtime
LoRA. Base model and adapter run under the same settings, paired per task.

| Benchmark | Budget | Inkling-2-Mini | pi-adapted | Difference |
| --- | --- | --- | --- | --- |
| Terminal-Bench 2.1, avg@3 | 1 h | 44.2% | **56.9%** | +12.7 ± 6.4 |
| Terminal-Bench 2.1, pass@3 | 1 h | 56.2% | **70.8%** | +14.6 ± 8.0 |
| Terminal-Bench 2.1, avg@3 | 4 h | 58.1% | 61.0% | +3.0 ± 4.7 |
| Terminal-Bench 2.1, pass@3 | 4 h | 69.7% | 73.0% | +3.4 ± 7.3 |
| Terminal-Bench 2.1, avg@3 | 256k ctx, 4 h | 57.3% | 56.2% | −1.1 ± 5.5 |
| Terminal-Bench 2.1, pass@3 | 256k ctx, 4 h | 70.8% | 68.5% | −2.2 ± 7.0 |
| SWE-bench Pro (hard 51), 1 attempt | 2 h | 66.7% | 70.6% | +3.9 ± 14.5 |
| Terminal-Bench 4.1 (10-task subset), avg@3 | 2 h | 10.0% | 10.0% | 0 |
| Terminal-Bench 4.1 (10-task subset), avg@3 | 256k ctx, 6 h | 10.0% | 6.7% | −3.3 |

± is the 95% interval of the paired difference. Only the 1 h
Terminal-Bench 2.1 gains are significant.

### Where the 1 h gain comes from

- **Medium tasks.** The gain is on the 55 medium tasks (+14.5 ± 8.3
  points). On hard tasks it is +6.7 ± 9.6, within noise.
- **Fewer timeouts.** Agent timeouts drop from 124 to 67 of 267 attempts.
- **New tasks.** By pass@3, 14 tasks are solved only by the adapter and 1
  only by the base model.

### With a generous budget, accuracy is about equal

- **4 h per task.** The attempts that timed out at 1 h were rerun with a
  4 h limit. The base model then catches up: 58.1% → 61.0% avg@3
  (+3.0 ± 4.7, not significant), pass@3 69.7% → 73.0% (+3.4 ± 7.3).
- **256k context, 64k output per turn, 4 h.** Both models run from scratch
  on one server. Accuracy is about equal (avg@3 56.2% adapter vs 57.3%
  base, −1.1 ± 5.5; pass@3 68.5% vs 70.8%, −2.2 ± 7.0). Median time to
  solve drops from 12 to 8 minutes (−36%).

### Work per solved task

Means per task over the tasks both models solve (same tasks, same outcome,
so the numbers measure only how much work each needed):

| | Tasks | Tool calls | Output tokens |
| --- | --- | --- | --- |
| Terminal-Bench 2.1 (solved in all 3 attempts by both, 4 h evals) | 33 | 26 → 21 (−22%, [−28, −15]) | 15.8k → 9.8k (−38%, [−46, −28]) |
| SWE-bench Pro (hard 51) | 13 | 72 → 48 (−33%, [−44, −24]) | 39.2k → 23.6k (−40%, [−50, −27]) |

- **Time to solve.** Terminal-Bench 2.1 with the 1 h budget: −40% on
  average (17 → 10 minutes). SWE-bench Pro: median 74 → 40 minutes.
- One illustrated case (Terminal-Bench 4.1 task `embedding-drift-monitor`,
  solved by both): base takes 45 tool calls, 78.7k output tokens, 35
  minutes; adapter takes 16 tool calls, 18.4k tokens, 19 minutes. The card
  flags this as an illustration, not a typical case — on that task the
  adapter solves 3/6 attempts vs the base's 5/6.

## 3. Training

| | |
| --- | --- |
| Method | AsyncGRPO (TRL), LoRA |
| Environment | Harbor tasks, rollouts in HF Sandboxes |
| Harness | pi, reasoning effort `high` (the template default) |
| Tasks | From UltraTerminals: 531 agentic coding tasks (SWE-smith Python 363, SWE-smith Go 159, Tasksmith 9) and 900 cybersecurity tasks (Cedar and OpenFGA authorization), interleaved; listed in the recipe's `pi_adapted_tasks.txt` |
| Reward | The task's verifier result (0 or 1). Solved rollouts also get a tool-efficiency bonus, 0.1 × clip(1 − tool calls / 30, 0, 1), and a length penalty, 0.2 × min(1, generated tokens / 65,536) |
| Steps | 100 (this checkpoint) |
| Learning rate | 2e-5 |
| LoRA | r = 32, alpha = 64, dropout 0, on the language model's attention projections (q, k, v, o) |
| Rollouts | 8 per task, temperature 1.0 |
| Batch | gradient accumulation 16, rollouts up to 16 policy versions stale |
| Hardware | 4× NVIDIA B300: vLLM on 2, the trainer on 2; about 30 minutes per step late in training |

The model learns to do less during training: on solved rollouts, from the
first 10 steps to the 10 steps before step 100, tool calls drop from 10.1
to 7.2 (−28%) and output tokens from 9.8k to 5.9k (−40%).

Training scripts are in the TRL recipe
(`PRESET=pi-adapted bash train_hf_jobs.sh` reruns this training on HF Jobs).

### Contamination check

Every training task was compared against Terminal-Bench 2.1, SWE-bench Pro
hard 51 and the Terminal-Bench 4.1 subset. No training task shares a task,
repository, image or test file with them. The highest instruction overlap
between a training and an evaluation task is a word 5-gram Jaccard of
0.0045. Note the card's own caveat: the training set was not built with an
explicit step that excludes evaluation tasks; it was checked clean after
the fact.

### Evaluation trajectories

Every evaluation attempt behind the card, solved or not, is public in
`harness-hub/harness-adapters-trajectories`, under `inkling-2-mini/`: base
model and adapter, on Terminal-Bench 2.1 (1 h, 4 h and 256k budgets),
SWE-bench Pro and the Terminal-Bench 4.1 subset, with each attempt's grade,
trajectory, harness log and verifier output, scrubbed of secrets.

## 4. Serving with pi

- **vLLM (the evaluated configuration):** Inkling 2 Mini needs a vLLM
  nightly (commit above). Serve with `--enable-lora --max-lora-rank 32
  --lora-modules inkling-pi=./inkling-pi/vllm --enable-auto-tool-choice
  --tool-call-parser inkling --reasoning-parser inkling
  --max-model-len 131072`. The chat template's default reasoning effort is
  `high`; do not set `reasoning_effort` to `none` (use the preview adapter
  for that).
- **Pointing pi at it:** add the server to `~/.pi/agent/models.json` as a
  provider with `baseUrl http://localhost:8000/v1`, `"api":
  "openai-completions"`, model id `inkling-pi`. The `api` value matters:
  without it pi uses the Responses API, which this adapter was not trained
  or evaluated with. Give pi at least 32k output tokens per turn.
- **transformers serve:** a merged checkpoint is served with
  `transformers serve ./Inkling-2-Mini-pi-merged --dtype bfloat16
  --continuous-batching` (lightweight, local use; vLLM is faster under
  load).
- **llama.cpp:** GGUF in `harness-hub/Inkling-2-Mini-pi-adapted-GGUF` —
  merged Q8_0, or the adapter alone as an F16 LoRA over a base-model GGUF
  (`llama serve -hf ...:Q8_0 -c 131072 --alias inkling-pi`, or
  `--lora Inkling-2-Mini-pi-adapted-lora-F16.gguf`). Then
  `pi install git:github.com/huggingface/pi-llama` and
  `pi --model llama-cpp/inkling-pi`. Caveat from the card: the GGUF version
  has **not been re-evaluated**, and the closer the base GGUF is to the
  trained weights the closer the behaviour; Q8_0 is the recommended
  default, lower-bit quants drift further.
- **Merge:** the adapter merges into the base weights with PEFT
  (`PeftModel.from_pretrained(...).merge_and_unload()`); the adapter at the
  repo root uses PEFT's module names, the copy in `vllm/` is for vLLM.

## 5. Yellowstone relevance

- **The finding that matters for the fleet is efficiency under a time
  budget, not capability.** A harness-tuned adapter that cuts tool calls
  ~22–33% and output tokens ~40% on solved tasks, and turns that into +13
  points when the clock is tight, is directly relevant to fleet lanes,
  where turns are time-boxed and token spend is the cost driver. With
  unlimited time it buys nothing on accuracy — so it is a cost/latency
  lever, not a capability upgrade.
- **Training recipe is reusable.** The reward (verifier result + a
  tool-efficiency bonus + a length penalty) is a small, legible recipe, and
  the full trajectories are public. The same shape could be applied to
  another base model the fleet actually runs, or to pi-specific behaviours
  beyond tool-call frugality.
- **Adoption caveats before any fleet use:**
  - The adapter was evaluated under pi 1.7.0 with the upstream pi's
    `openai-completions` path and the `inkling` tool-call parser. The
    fleet runs the Apothic-AI pi fork; the parser, API path and effort
    handling need a compatibility check before any lane points at it.
  - Serving needs a vLLM nightly (or the unevaluated GGUF route) and a
    local GPU host — it is not a Subrouter-hosted model, so it does not
    slot into the current provider pins.
  - Base-model card scores (71.6% on Terminal-Bench 2.1 under pi v0.83.0)
    are **not** comparable to the numbers here (pi 1.7.0, HF Sandboxes,
    vLLM nightly). Compare base vs adapter only within this card.
  - The 1 h gain is concentrated in medium tasks; hard tasks are within
    noise. Lanes doing genuinely hard work should not expect the +13.
- **No action taken.** This note records the card only. No serving test,
  no fleet adoption, no model-pin change.
