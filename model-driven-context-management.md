# Letting Models Manage Their Own Context: Where We Stand

Source: https://arxiv.org/abs/2611.34147v1 (arXiv:2611.34147v1)
Authors: Alessio Devoto, Avinash Vem, Tara Safavi, Sanjay Kariyappa, Yu-Hsuan Tseng, Paul Furgale, Ricardo Silveira Cabral
Submitted: 2026-11-25. Saved: 2026-11-26, from a Muse Feed unit. Reference only; no action.

## What it says

Agent harnesses today manage context on the model's behalf: when the window fills, the harness triggers a compaction that summarizes the history. The paper studies the alternative, model-driven context management, in which the model itself decides when and what to compact through a context API.

Tested in nooa, NVIDIA's open source agent harness, on document research and machine learning engineering, across context budgets from 8K to 512K tokens.

## Key results

- Models that use the context API effectively reach higher accuracy, often with fewer input tokens, especially at tight budgets.
- GPT 6.1 nearly triples its score at a 32K budget on OfficeQA Pro v2 (21% to 56%) when it manages its own context.
- Kimi gains with up to 41% fewer input tokens.
- Models differ widely in how often they use the API, how aggressively they compact, and when they start compacting, and prompt changes shift that timing.
- Inference engines can make model-driven edits cheaper: by reusing the KV cache of the unchanged suffix after an edit, prefill compute drops by up to 15% per request with no measurable change in accuracy.
- The authors point to a co-design frontier: models trained to manage their own context, served by inference engines that support KV cache editing.

## Why it matters for Yellowstone / the fleet

- Directly relevant to pi's auto-compact work: today compaction is harness-side and threshold-driven (the fleet runs a flat 40% threshold after the Nov 25 change). This paper says letting the model decide when and what to compact can be dramatically better, especially at tight context budgets.
- The fleet's long agent sessions are exactly the setting where this matters: overlord, yellowstone-leader, and the worker lanes run long turns where compaction quality decides whether work survives.
- Caveat from the paper itself: benefit depends on the model using the API well, and behavior varies a lot by model and prompt. Our fleet default (DeepSeek V4.1 Flash) was not in the reported results, so this is a direction to test, not a result to assume transfers.
- Pairs with the task-vs-interface note in this folder (learning-what-vs-learning-how-harness-training.md): both are about where the harness ends and the model begins.
