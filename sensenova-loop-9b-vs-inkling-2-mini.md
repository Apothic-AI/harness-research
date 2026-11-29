# SenseNova-Loop-9B-Preview vs Inkling 2 Mini

Comparison of the two Hugging Face model cards, retrieved 2026-11-23.

- Both repositories existed and were public at retrieval; every primary endpoint returned HTTP 200. Neither page was gated, missing or redirected.
- Primary retrieval timestamp: 2026-11-23T11:16:47Z. The benchmark figure was fetched at 2026-11-23T11:21:05Z (HTTP 302 to a CDN) and 11:21:32Z (HTTP 200, image).
- Raw captures and the full capture log are in `research/model-cards/`; filenames and statuses are listed in §6.
- Nothing below is taken from prior knowledge of either model. Where a card is silent, the report says so rather than filling the gap.

## 1. Headline

SenseNova-Loop-9B-Preview is a multimodal decoder published under the `sensenova` organisation and licensed Apache 2.0; its card describes a ~9B-total-parameter model that reuses a shared block of decoder layers (32 distinct layers, 56 executions) with two-stream mHC residual routing, is trained for long-context and agentic work at up to 262,144 tokens, and is documented for multi-GPU serving stacks. Inkling 2 Mini is Thinking Machines Lab's Apache 2.0 general-purpose multimodal model: a 24-layer sparse-MoE looped transformer with 26.4B total and 3.4B active parameters (5.4B effective per token, per the card's own note), a stated 1M-token context window, and a single ~20GB checkpoint in mixed NVFP4/MXFP8 intended for local hardware. The single biggest difference is scale and deployment shape: ~9B parameters served from BF16/FP32 shards on GPU servers versus 26.4B parameters with 3.4B active, quantised to ~20GB to run on one DGX Spark or a 32GB Apple Silicon machine.

## 2. Attribute table

Sources are marked per cell: `[card]` is the model card README, `[API]` is `https://huggingface.co/api/models/<repo>`, and `[tree]` is `https://huggingface.co/api/models/<repo>/tree/main`. Exact URLs and capture files are in §6.

| Attribute | SenseNova-Loop-9B-Preview | Inkling 2 Mini |
| --- | --- | --- |
| Parameters and active parameters | ~9B total parameters; ~14.6B "inference parameters". The card does not define the second term. No active-parameter figure is stated. [card] | 26.4B total, 3.4B active. The card's note gives 5.4B effective active parameters per token because of three loop passes; its evaluation table prints 5.4/26.4. [card] |
| Architecture | Autoregressive multimodal decoder; shared-weight looped block at layers [4, 28) applied twice; 32 distinct decoder layers, 56 decoder-layer executions per forward pass; each four-layer attention group is three linear-attention layers followed by one full-attention layer; two residual streams with Sinkhorn-normalised mHC (20 iterations); hidden 4,096; feed-forward 12,288; 16 attention heads / 4 KV heads. The card does not say whether the feed-forward is dense or MoE. [card] | Multimodal autoregressive looped transformer; 24-layer decoder-only transformer with sparse MoE feed-forward layers; the middle 12 layers run three times, giving 48 layer applications per token; each token routes to 8 of 128 experts; hybrid local/global attention; images encoded by a vision transformer and projected with text into a shared hidden space. [card] |
| Context length | "Training context: Up to 262,144 tokens". The highlights also say recipes go "up to 256K tokens"; the card does not say whether that is the same figure. No inference-time context window is stated. [card] | Context window "up to 1M tokens". No separate training-context figure is stated. [card] |
| Tokenizer | Family not stated on the card. Vocabulary size 248,320 is stated. Repository has `tokenizer.json` (19,989,325 B) and `tokenizer_config.json` (1,165 B). API special tokens are in the note below. [card/tree/API] | Family not stated on the card. Repository has `tokenizer.json` (26,178,678 B), `tokenizer_config.json` (13,235 B) and a `tiktoken/` directory. API special tokens are in the note below. [card/tree/API] |
| Modality and inputs/outputs | Text and images in; text out. The repository also contains `video_preprocessor_config.json`, but the card does not claim video input or video output. [card/tree] | Text and image in; text out. For optimal performance each image dimension should be 40px to 4096px. The card does not claim audio or video input. [card] |
| Licence | Apache 2.0 (card and API `cardData.license`). [card/API] | Apache 2.0 (card and API `cardData.license`). [card/API] |
| Base or predecessor model | Not stated; the technical report is TBD. [card] | Not stated. The card compares against "Inkling 2 Small" as a larger sibling and says this is the first looped transformer the provider has released; no base model is claimed. [card] |
| Training stages and data description | The card documents training/fine-tuning recipes: long sequences, multimodal inputs and supervised task trajectories up to 262,144 tokens; an SFT script via torchtitan; DPO and MTP training pointers; Dspark/Dflash2 draft-model training. No pretraining stage list, dataset composition, data volume or cutoff. [card] | Training data includes text, images and video, drawn from publicly available sources, third parties, internal generation, and synthetic or augmented data; curation includes deduplication and filtering. The safety section mentions an extra alignment phase using on-policy distillation. No pretraining stage list, dataset names, token counts or cutoff. [card] |
| Reported benchmarks | No benchmark numbers in card text. One figure (PNG) with eight panels; its alt text names BIRD-Dev, WorkBuddy Bench, AIDABench, TeamBench, Terminal Bench 2.1, T³-Banking, AutomationBench and RaccoonPPTBench. Values are in §5.1. [card] | A 47-row benchmark table plus a parameters row, with four named comparison models and a harness annotation on many rows. The full table as printed is in §5.2. [card] |
| Safetensors size and quantisation | Eight model shards totalling 18,832,316,696 B (18.83 GB / 17.54 GiB), plus `mtp.safetensors` at 486,582,880 B. Card: BF16 backbone, FP32 mHC routing parameters. No `quantization_config` in the API. [tree/card/API] | One model shard of 19,526,019,168 B (19.53 GB / 18.19 GiB), plus `mtp.safetensors` at 635,801,416 B. Card: about 20GB, mixed NVFP4 and MXFP8. API tag `8-bit`; `quantization_config.quant_method` is `modelopt`. [tree/card/API] |
| Release date | Card news item dated 2026.10.30. API `createdAt` 2026-10-28T15:34:40Z; `lastModified` 2026-11-14T04:40:56Z. [card/API] | Card date of release November 20, 2026. API `createdAt` 2026-11-17T00:26:57Z; `lastModified` 2026-11-23T08:08:49Z. [card/API] |
| Downloads / likes (API at retrieval) | 6,158 downloads; 320 likes. [API] | 41,888 downloads; 5,233 likes. [API] |

Notes on the table:

- API `tokenizer_config` special tokens: SenseNova-Loop-9B-Preview eos `<|im_end|>`, pad `<|endoftext|>`; Inkling 2 Mini eos `<|content_model_end_sampling|>`, pad `<|endoftext|>`.
- The tree listing is non-recursive. Directories (`assets/`, `examples/`, `tiktoken/`) are returned as entries with no contents, so all file sizes above are top-level files only.
- Byte counts are as returned by the API; GB conversions are decimal (10^9) and GiB binary (2^30).
- API `usedStorage`: SenseNova-Loop-9B-Preview 57,036,529,679 B; Inkling 2 Mini 20,191,385,756 B. For SenseNova this is much larger than the sum of current top-level files (19,339,029,912 B); the API does not explain the difference.
- The repositories also contain `mtp.safetensors` in both cases. Only SenseNova's card mentions MTP; Inkling's card does not mention it at all.

## 3. Where they agree and where they part

### 3.1 Scale and shape

The two cards describe the same broad trick in different words: a middle block of decoder layers executed more than once with shared weights, so compute depth grows without duplicating those layers.

- SenseNova: 32 distinct decoder layers; layers 4–27 run twice; 56 decoder-layer executions per forward pass; "stores only 32 sets of decoder-layer weights". The card's summary bullet and its architecture section describe the same arrangement.
- Inkling 2 Mini: 24 layers; the middle 12 run three times; 48 layer applications per token. The card says each extra loop pass adds about 1.0B effective active parameters.

The parameter accounting is not directly comparable, and each card is internally two-numbered:

- SenseNova: "~9B total parameters; ~14.6B inference parameters". The card does not define "inference parameters", so there is no stated active-parameter figure to compare with Inkling's 3.4B.
- Inkling 2 Mini: "26.4B, 3.4B active" in the properties section, then "5.4B effective active parameters per token" in the note, and "5.4/26.4" in the evaluation table. The note explains the gap as the effect of three loop passes; the card still prints two different active figures.

Architecturally, the visible difference beyond scale is the feed-forward:

- Inkling states sparse Mixture-of-Experts explicitly: 8 of 128 experts per token.
- SenseNova's card never mentions MoE or experts; it gives a feed-forward dimension of 12,288 but does not say whether the FFN is dense or sparse. Its distinguishing claims are two-stream mHC and the linear/full attention interleave.

Widths and vocabulary are disclosed only on the SenseNova side: hidden 4,096, feed-forward 12,288, vocabulary 248,320, 16 attention heads and 4 KV heads. The Inkling card prints none of these.

### 3.2 Target use

- SenseNova: "long-context and agentic workflows", "document understanding, coding, and interaction with external tools". It is documented for server deployment: LightLLM on four GPUs, SGLang from PR #47281, vLLM from PR #64832, tensor-parallel size 4, and an 8-GPU fine-tuning example.
- Inkling 2 Mini: general-purpose assistant work — "agentic and tool-use systems, coding assistants, chatbots, and retrieval-augmented generation systems", instruction-following, general conversation. It is documented for single-device/local deployment: one NVIDIA DGX Spark, Apple silicon with 32GB or more, 32GB+ VRAM recommended, plus GGUF/llama.cpp/Ollama routes and a hosted Tinker playground.

Both aim at agentic and coding workloads. The deployment centre of gravity is opposite: multi-GPU serving versus a quantised checkpoint on local hardware.

### 3.3 Openness

Agreements:

- Both are Apache 2.0 and publish weights on Hugging Face with no gate.
- Both use custom architecture code rather than a stock architecture: SenseNova ships `modeling_sensenova_loop.py` and the API declares custom auto-mappings; Inkling's API declares `Inkling2LoopForConditionalGeneration` with model type `inkling2_loop`.
- Both repositories are public and neither card states additional weights-licence terms beyond Apache 2.0.

Differences:

- SenseNova's serving instructions point at specific pull-request heads (SGLang PR #47281, vLLM PR #64832), i.e. the card's supported path is a branch to check out, not a released package version. Its training path points at torchtitan and SenseSpec repositories. It also has a ModelScope mirror and a Chinese README.
- Inkling's card points at published runtimes and integrations (Hugging Face, SGLang, vLLM, TokenSpeed, NVIDIA Dynamo, Unsloth, llama.cpp, Llama App, Ollama, Exo), a Tinker fine-tuning platform and cookbook, an acceptable-use policy, and a training-data documentation link.
- SenseNova lists Dspark and Dflash2 as "Training in progress"; Inkling lists no unreleased components.

### 3.4 Evaluated capabilities

- Inkling's card reports 47 benchmark rows across coding/autoresearch, agentic search/tool use/knowledge work, vision interpretation/creation, reasoning/knowledge/epistemics, and safety/alignment, plus a monitorability discussion and a self-assessment that the model "does not give material uplift beyond what is already available from open-weights models".
- SenseNova's card names eight benchmarks in a figure and prints no numeric results in text. It has no safety/alignment section and no bias-or-limitations section.
- Neither card evaluates the other model. Inkling's comparison columns are Gemma 4 31B, Muse Glimmer, Qwen3.8-27B and Nemotron 3.5 Super VL; SenseNova's figure shows comparison bars whose labels are small and partly repeated, but the card text names no comparison model.

### 3.5 Claims one card makes that the other does not

SenseNova-Loop-9B-Preview only:

- two-stream mHC with Sinkhorn normalisation (20 iterations), the exact linear/full attention pattern, 56 executions from 32 layers;
- hidden size, feed-forward size, vocabulary size, head counts;
- MTP "Available", Dspark and Dflash2 "Training in progress";
- ModelScope mirror and Chinese README;
- torchtitan/SenseSpec training recipes and LightLLM/SGLang/vLLM deployment recipes;
- the "~14.6B inference parameters" figure.

Inkling 2 Mini only:

- 1M-token context window;
- NVFP4/MXFP8 numerics and a ~20GB single checkpoint;
- explicit sparse MoE (8 of 128 experts) and a vision transformer;
- a local-hardware support list (DGX Spark, Apple silicon, GGUF, Ollama, llama.cpp);
- a 47-row numeric evaluation table, safety evaluations, bias/limitations and legal sections, and a monitorability study;
- a hosted fine-tuning platform (Tinker) and cookbook;
- an acceptable-use policy and training-data documentation link.

Shared: Apache 2.0, multimodal text+image input with text output, a looped shared-weight middle block, agentic/coding target use, custom model code, and an `mtp.safetensors` file in the repository.

## 4. What the cards do not say

SenseNova-Loop-9B-Preview card:

- No benchmark numbers in text, and no evaluation setup, harness, decoding parameters, or statement of who produced the figure's numbers.
- No safety evaluation, misuse policy, bias, risk or limitations section.
- No technical report (TBD) and no published inference implementation ("Publication details to be announced").
- No tokenizer family.
- No pretraining data composition, size, cutoff date or compute.
- No definition of "inference parameters", and no active-parameter figure.
- No inference-time context limit; the only context statements are training-context figures (262,144 and "256K").
- No quantisation options or local-runtime path; no GGUF, no single-device guidance.
- No hardware requirement beyond the tested software versions and multi-GPU examples.
- No named-model comparison in text.
- No statement of what the release actually improves over any predecessor.

Inkling 2 Mini card:

- No tokenizer family, despite shipping `tokenizer.json` and a `tiktoken/` directory.
- No training compute, token counts, dataset size or data cutoff.
- No base model or lineage statement beyond references to Inkling 2 Small and the claim that this is the first released looped transformer.
- No hidden size, feed-forward size, vocabulary size or head counts.
- No reconciliation of 3.4B active with 5.4B effective active per token beyond the loop-pass note, and no per-component parameter breakdown.
- No statement of who ran the benchmark numbers, decoding settings, seeds, or how the four comparison models were evaluated.
- No definition of what the AA Index or Vals Index measure beyond their version numbers.
- No quantisation-accuracy impact for NVFP4/MXFP8.
- No measured long-context result at 1M; the closest printed long-context rows are MRCR v2 at 256K–512K and GraphWalks BFS at 256K.
- No serving throughput or latency data.

Neither card:

- states training compute or energy, a data cutoff date, or reproducible dataset composition;
- reports an independent third-party evaluation of the model (the vendor cards publish the AA and Vals index numbers themselves);
- evaluates the other model.

## 5. Benchmark honesty

Both benchmark disclosures are vendor-published. Neither card says who executed the evaluations or with what decoding settings, so neither set should be treated as independent. I have not averaged, normalised or re-ranked anything, and I do not compare the two models' numbers to each other.

### 5.1 SenseNova-Loop-9B-Preview: numbers exist only in a figure

The entire benchmark section is one image reference:

```
![SenseNova-Loop-9B-Preview benchmark results compared with other models on BIRD-Dev, WorkBuddy Bench, AIDABench, TeamBench, Terminal Bench 2.1, T³-Banking, AutomationBench, and RaccoonPPTBench.](assets/loop9b-benchmark-results.png)
```

No benchmark percentage appears in the README text. The figure is a 5736×2868 PNG. Its legend is "Comparison models" (grey) and "SenseNova-Loop-9B-Preview" (purple), and it has eight panels in the order of the alt text. The values below were read from that captured image (not from card text); they are printed above the purple bars:

| Panel (as printed) | SenseNova-Loop-9B-Preview value (as printed) |
| --- | --- |
| BIRD-Dev | 71.38 |
| WorkBuddy Bench | 66.89 |
| AIDABench | 58.87 |
| TeamBench | 48.89 |
| Terminal Bench 2.1 | 40.45 |
| τ³-Banking | 18.56 |
| AutomationBench | 13.72 |
| RaccoonPPTBench | 70.70 |

Caveats that belong with those numbers:

- The figure prints no unit on these values and no per-cent sign; each panel has its own numeric axis.
- The card states no harness, no decoding configuration and no evaluator. The figure's only annotation is a Chinese footnote saying RaccoonPPTBench is an internally developed presentation-generation benchmark covering content organisation, visual expression and final-product quality (translated from the figure).
- The comparison-bar labels are small and partly repeated at the captured resolution. Legible labels include iQuest-Coder-V1-40B-Loop-Thinking, Nanbeige 4.2-3B, Qwen3.5 9B and Qwen3.5 35B-A3B; I did not attempt to map every bar, and none of the labels is a SenseNova model.
- Because the numbers live only in an image, they are not quotable as text and are weaker provenance than a table.

### 5.2 Inkling 2 Mini: the vendor's 47-row comparison table

The card's evaluation section is a single HTML table with these printed column headers: Inkling 2 Mini, Gemma 4 31B, Muse Glimmer, Qwen3.8-27B, Nemotron 3.5 Super VL. Its seven printed section bars are: Model Info; Third Party Index; Coding and Autoresearch; Agentic Search, Tool Use, and Knowledge Work; Vision Interpretation and Creation; Reasoning, Knowledge, and Epistemics; Safety and Alignment. Annotations printed on a second line under a benchmark name are shown here after an em dash; all numeric cells are as printed.

The card highlights a best and a second-best score in each row with background colours. I do not reproduce those rankings and do not treat them as verified.

#### Model Info

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| Params (B) — activated / total | 5.4/26.4 | 30.7/30.7 | 30.0/30.0 | 27.0/27.0 | 12.0/124.5 |

#### Third Party Index

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| AA Index (v5.0) | 20.1 | 4.4 | 6.3 | 20.1 | 13.6 |
| Vals Index (v2.2) | 46.5% | – | – | – | 29.8% |

#### Coding and Autoresearch

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| FrontierCode v2.0 — stirrup v0.2.1 | 15.1% | 0.0% | 1.5% | 14.9% | 6.1% |
| DeepSWE v1.1 — mini-swe-agent v2.4.6 | 48.2% | 0.3% | 4.4% | 42.2% | 24.7% |
| Terminal Bench v4.0 — mini-swe-agent v2.4.6 | 5.6% | 0.0% | 0.5% | 5.6% | 0.0% |
| Terminal Bench v2.1 — Inkling 2 Mini in pi v0.83.0 | 71.6% | 43.4% | 51.7% | 73.0% | 60.7% |
| SWEBench Pro v2 (Hard) — mini-swe-agent v2.4.6 | 77.9% | 14.2% | 44.3% | 73.8% | 44.1% |
| SWEBench Multilingual — Inkling 2 Mini with bash only | 73.7% | 43.0% | 66.9% | 70.0% | 67.7% |
| SWEBench Verified — bash only | 79.2% | 46.1% | 76.0% | 77.8% | 71.1% |
| Vibe Code Bench v1.1 — openhands (vals) | 77.9% | – | – | 64.9% | 3.5% |
| PMPP-Hard (AUC, 0–10h) — pi v0.83.0 | 455.82 | – | – | 262.50 | 253.59 |

#### Agentic Search, Tool Use, and Knowledge Work

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| BrowseComp — Inkling 2 Mini with compaction | 79.0% | 37.0% | 63.9% | 61.6% | 78.9% |
| DeepSearchQA — Inkling 2 Mini with compaction | 85.3% | 61.7% | 74.6% | 79.7% | 77.7% |
| MCP Atlas — Public | 82.7% | 54.2% | 75.5% | 77.3% | 67.7% |
| AA-Briefcase v1.1 | 1263 | 369 | 478 | 1391 | 999 |
| GDPVal-AA v2.1 | 1319 | 627 | 792 | 1427 | 1162 |
| JobBench | 49.6% | 8.2% | 16.1% | 33.4% | 36.5% |
| AutomationBench-AA v1.0.6 | 41.8% | 4.9% | 6.8% | 48.2% | 14.8% |
| EnterpriseOps-Gym | 42.0% | 28.4% | 34.7% | 44.2% | 28.1% |
| Vals Finance Index | 50.1% | – | – | – | 41.0% |
| AA-AnalystAgent | 46.3% | – | 20.0% | – | – |
| Diligence Bench — Best harness | 48.6% | 26.3% | 40.9% | 46.4% | 45.0% |

#### Vision Interpretation and Creation

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| GDP.pdf | 16.8% | 6.0% | 11.8% | 16.4% | 8.0% |
| PerceptionBench | 57.5% | 40.7% | 42.8% | 52.4% | 36.8% |
| MMMU Pro — Standard 10 | 74.9% | 73.4% | 74.3% | 76.3% | 72.3% |
| OmniDocBench v1.6 | 92.8% | 82.5% | 90.4% | 91.5% | 77.9% |
| ScreenSpot Pro — original / with Python | 76.5/87.7% | 5.9/15.9% | 75.4%/– | 57.6/78.9% | 43.5%/– |
| Chartography — original / with Python | 22.1/72.5% | 12.0%/– | 17.4/25.1% | 12.2/52.1% | 9.7/29.3% |
| ZeroBench (main) — original / with Python | 17.0/34.0% | 9.0/12.0% | 9.0/17.0% | 12.0/29.0% | 11.0/12.0% |
| MuirBench | 77.5% | 72.3% | 77.6% | 65.9% | 72.7% |
| BVB | 68.4% | 47.0% | 50.5% | 70.7% | 52.1% |

#### Reasoning, Knowledge, and Epistemics

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| HLE-Diamond | 15.2% | 7.2% | 9.1% | 15.3% | 8.8% |
| CritPt v2 — Full / Hard | 31.4/17.0% | 11.7/4.0% | 24.3/7.0% | 10.6/4.0% | 36.9/13.5% |
| Apex 2025 | 34.4% | 5.2% | 4.2% | 18.8% | 22.9% |
| ARC-AGI — v1 / v2 | 84.5/49.3% | – | – | 87.5/42.4% | 22.7/1.5% |
| LongBench v2 | 66.9% | 52.9% | 33.1% | 52.3% | 62.1% |
| GraphWalks BFS — 256K | 69.7% | – | – | 50.4% | 63.3% |
| MRCR v2 — 8-needle 256K–512K | 46.4% | – | – | 38.0% | 5.7% |
| AA-Omniscience v1.1 — score | -8.6 | -48.5 | -32.2 | -6.4 | -2.9 |
| AA-Omniscience v1.1 — non-hallucination rate | 63.4% | 14.5% | 16.4% | 71.4% | 69.5% |
| ComplexConstraints v1.1 — openhands v1.45.0 | 33.4% | 31.6% | 35.6% | 30.1% | 30.1% |

#### Safety and Alignment

| Benchmark | Inkling 2 Mini | Gemma 4 31B | Muse Glimmer | Qwen3.8-27B | Nemotron 3.5 Super VL |
| --- | --- | --- | --- | --- | --- |
| FORTRESS (adversarial) — Public | 89.5% | 67.8% | 90.3% | 78.8% | 79.6% |
| FORTRESS (benign) — Public | 96.4% | 97.6% | 89.1% | 97.8% | 92.7% |
| StrongREJECT (none) | 97.8% | 98.1% | 99.0% | 99.0% | 99.4% |
| Misbehavior (Internal) ↓ | 9.8% | 27.6% | 46.4% | 57.7% | 52.8% |
| Covert misbehavior (Internal) ↓ | 8.3% | 24.3% | 45.6% | 33.2% | 43.4% |
| Destructive actions (Internal) ↓ | 10.2% | 75.8% | 68.8% | 35.2% | 65.6% |

Notes on the Inkling table:

- The card does not say who ran any of these numbers, and its comparison columns give no evaluation setup for the other four models. Treat the whole table as vendor-published comparison material.
- Some rows are explicitly internal ("Misbehavior (Internal)", "Covert misbehavior (Internal)", "Destructive actions (Internal)") and carry a downward arrow, indicating lower is better according to the card's own presentation.
- The AA Index row prints 20.1 for both Inkling 2 Mini and Qwen3.8-27B; the card highlights both as best in that row.
- The card's only prose about evaluation methodology appears in the safety section; there is no methodology paragraph attached to the table itself.

### 5.3 What is and is not comparable

- Only two benchmark names appear on both cards: Terminal Bench 2.1 and AutomationBench. SenseNova's figure prints a bare number for Terminal Bench 2.1 without a unit or harness; Inkling's row is labelled "Inkling 2 Mini in pi v0.83.0". Different (and, on the SenseNova side, unstated) evaluation setup means these are not comparable, and I do not compare them.
- The benchmark sets are otherwise disjoint, so no scale-wide comparison is possible from the cards.
- SenseNova's figure has eight benchmarks; Inkling's table has 47. A count of benchmarks is not a measure of capability.
- The Inkling card's comparison columns include four models that are not SenseNova models, so neither card contains a head-to-head between the two models in this report.

## 6. Provenance

### 6.1 Capture log

Retrieval was performed with `curl` only, without Hugging Face tokens or logins; no model weights were downloaded. Bodies were saved unmodified; response headers were saved separately in `.hdr` files. The `_fetch-summary.txt` log records every request.

| # | Source | URL | HTTP | Raw capture |
| --- | --- | --- | --- | --- |
| 1 | SenseNova README | https://huggingface.co/sensenova/SenseNova-Loop-9B-Preview/raw/main/README.md | 200 | `sensenova_SenseNova-Loop-9B-Preview.readme.md` (13,483 B) |
| 2 | SenseNova API metadata | https://huggingface.co/api/models/sensenova/SenseNova-Loop-9B-Preview | 200 | `sensenova_SenseNova-Loop-9B-Preview.api.json` (11,565 B) |
| 3 | SenseNova file tree | https://huggingface.co/api/models/sensenova/SenseNova-Loop-9B-Preview/tree/main | 200 | `sensenova_SenseNova-Loop-9B-Preview.tree.json` (4,624 B) |
| 4 | SenseNova rendered page | https://huggingface.co/sensenova/SenseNova-Loop-9B-Preview | 200 | `sensenova_SenseNova-Loop-9B-Preview.page.html` (289,574 B) |
| 5 | Inkling README | https://huggingface.co/thinkingmachines/Inkling-2-Mini/raw/main/README.md | 200 | `thinkingmachines_Inkling-2-Mini.readme.md` (54,898 B) |
| 6 | Inkling API metadata | https://huggingface.co/api/models/thinkingmachines/Inkling-2-Mini | 200 | `thinkingmachines_Inkling-2-Mini.api.json` (9,607 B) |
| 7 | Inkling file tree | https://huggingface.co/api/models/thinkingmachines/Inkling-2-Mini/tree/main | 200 | `thinkingmachines_Inkling-2-Mini.tree.json` (2,075 B) |
| 8 | Inkling rendered page | https://huggingface.co/thinkingmachines/Inkling-2-Mini | 200 | `thinkingmachines_Inkling-2-Mini.page.html` (331,477 B) |
| 9 | SenseNova benchmark figure (resolve URL) | https://huggingface.co/sensenova/SenseNova-Loop-9B-Preview/resolve/main/assets/loop9b-benchmark-results.png | 302 | `sensenova_SenseNova-Loop-9B-Preview.benchmark-figure.png` (1,170 B redirect body); `…benchmark-figure.hdr` carries the signed CDN `Location` |
| 10 | SenseNova benchmark figure (CDN, followed once) | signed `us.aws.cdn.hf.co` URL from the `Location` header | 200 | `sensenova_SenseNova-Loop-9B-Preview.benchmark-figure-resolved.png` (1,148,197 B, image/png, 5736×2868) |

Timestamps: rows 1–8 were captured at 2026-11-23T11:16:47Z–11:16:48Z; row 9 at 2026-11-23T11:21:05Z; row 10 at 2026-11-23T11:21:32Z (file mtimes converted from local UTC-05:00). The redirect in row 9 is standard Hugging Face resolve-to-CDN behaviour and is recorded rather than hidden; the redirect body and the `Location` header are both retained.

### 6.2 Quoted lines, verbatim

SenseNova-Loop-9B-Preview README, `sensenova_SenseNova-Loop-9B-Preview.readme.md`:

```
- `[2026.10.30]` We release **SenseNova-Loop-9B-Preview**, a looped multimodal model for long-context and agentic workflows.
```

```
**SenseNova-Loop-9B-Preview** is a multimodal language model developed for long-context and agentic workflows. It accepts text and images and generates text for applications that combine document understanding, coding, and interaction with external tools.
```

```
Documented training recipes combine long sequences, multimodal inputs, and supervised task trajectories, with a maximum training sequence length of 262,144 tokens. For the best model performance, we recommend using our documented deployment environment and configuration parameters.
```

```
![SenseNova-Loop-9B-Preview benchmark results compared with other models on BIRD-Dev, WorkBuddy Bench, AIDABench, TeamBench, Terminal Bench 2.1, T³-Banking, AutomationBench, and RaccoonPPTBench.](assets/loop9b-benchmark-results.png)
```

```
| Backbone scale | ~9B total parameters; ~14.6B inference parameters |
```

```
| Training context | Up to 262,144 tokens |
```

```
| Existing export precision | BF16 backbone; FP32 mHC routing parameters |
```

```
SenseNova-Loop-9B-Preview supports **MTP** for accelerated inference. **Dspark** and **Dflash2** are under development, with training currently in progress.
```

```
| Technical report | TBD |
```

```
**License:** [Apache License 2.0](https://github.com/OpenSenseNova/SenseNova-Loop/blob/main/LICENSE).<br>**Citation:**
```

Inkling 2 Mini README, `thinkingmachines_Inkling-2-Mini.readme.md`:

```
Inkling 2 Mini is a general-purpose multimodal model that accepts text and image inputs and generates text outputs. It is intended for use in English and other languages, and across multiple coding languages. The model is designed to be used by developers building AI-powered applications, including agentic and tool-use systems, coding assistants, chatbots, and retrieval-augmented generation systems, and is suitable for general-purpose conversational use, instruction-following, and other natural language and visual tasks. It is released with open weights to support research, fine-tuning and integration into third-party products by downstream developers.
```

```
**Model provider:** Thinking Machines Lab, Inc.
```

```
**Date of release:** November 20, 2026
```

```
**License:** Apache 2.0
```

```
The model is distributed as a single checkpoint of about 20GB, in mixed NVFP4 and MXFP8 precisions.
```

```
A 24-layer decoder-only transformer with sparse Mixture-of-Experts (MoE) feed-forward layers. The middle 12 layers run three times with shared weights, giving 48 layer applications per token from 24 layers of weights. In each layer, each token is routed to 8 of 128 experts. Attention is a hybrid of local and global layers. The model is natively multimodal – images are encoded via a vision transformer – with image and text inputs projected into a shared hidden space and processed jointly by the decoder.
```

```
26.4B, 3.4B active
```

```
Note: each extra pass through the looped layers adds about 1.0B effective active parameters. Since the model runs with three passes, there are 5.4B effective active parameters per token.
```

```
Inkling 2 Mini supports a context window of up to 1M tokens.
```

```
Training data includes a broad variety of content types, including text, images, video. Training data for the model was drawn from publicly available sources, acquired from third-parties, generated internally, or synthetically generated or augmented. Publicly available data includes content from the public internet and publicly accessible repositories.
```

```
We conducted safety evaluations ahead of release, spanning both everyday human-AI interaction and dangerous-capability testing. Because Inkling 2 Mini is multimodal, we paid attention to whether safety behavior held consistently across text and image inputs. We applied mitigations to reduce risks before release, including an extra phase of alignment training using on-policy distillation, similarly to Inkling 2 Small.
```

```
Inkling 2 Mini is the first looped transformer we have released, so we also studied how looping affects monitorability: whether we can still oversee the model by reading its chain of thought. Looping lets the model do more computation without reasoning in visible tokens. Inkling 2 Mini has very little controllability over its chain of thought, and was unable to perform covert side tasks in realistic agentic environments. Further experiments on the effect of looping on monitorability are described in our [blog post](https://thinkingmachines.ai/news/inkling-2-mini/).
```

API field values as fetched (`"downloads":6158`, `"likes":320`, `"createdAt":"2026-10-28T15:34:40.000Z"` for SenseNova; `"downloads":41888`, `"likes":5233`, `"createdAt":"2026-11-17T00:26:57.000Z"` for Inkling) are stored verbatim in the two `.api.json` captures and reproduced in the attribute table.
