# Research brief: cross-model swaps and reasoning-token contamination

You are the research worker for `assistant-leader`. Deliver a written evidence report.

## Question

An agent harness can change the LLM serving a live session (for example, OpenAI Codex is said to warn when the user switches models mid-session). Anecdotal reports say task performance degrades after such a swap. The operator's hypothesis has three links:

1. **H1:** Cross-model swaps in a live session cause significant task-performance degradation.
2. **H2:** The degradation is primarily caused by the *reasoning tokens/traces* already in the transcript, produced by the old model, being fed to the new model.
3. **H3:** Therefore, deleting all prior reasoning traces immediately before the swap — leaving only visible conversation and tool results, with only new-model reasoning going forward — should avoid most or all of the degradation.

Test each link separately. Do not assume the hypothesis is true. Look for evidence both for and against. If the literature is silent, say so plainly.

## Required lines of inquiry

1. **Direct evidence on H1.** Search for benchmarks, papers, harness documentation, and issue trackers on mid-session/mid-task model switching. Query terms: "model switching", "mid-conversation model switch", "cross-model continuation", "model handoff", "heterogeneous LLM agents", "agent model migration", "LLM swap". Find the exact OpenAI Codex warning text and its source (repo, docs, changelog), plus equivalents in Claude Code, Cursor, Aider and similar harnesses.
2. **Evidence isolating reasoning traces (H2).** Search work on cross-model reasoning-trace transfer, reasoning distillation, foreign chain-of-thought, reasoning-trace compatibility, thought transfer, off-policy reasoning, and context distillation. Does a new model benefit from, ignore, or get hurt by another model's reasoning?
3. **Mechanics of reasoning tokens on a swap.** What actually happens in real harnesses/APIs: OpenAI Responses API reasoning items and `encrypted_content`, Anthropic signed thinking blocks, Gemini thought signatures, and how pi/codex transcripts retain or replay them. Are foreign reasoning traces even accepted? Are they stripped by default? This determines whether H2 is mechanically possible in each harness.
4. **Alternative explanations for degradation.** Tool-call schema/format mismatch, tokenizer/chat-template differences, system-prompt or prefix changes, KV/prefix cache invalidation, changed instruction-following style, sampling settings, context length, task novelty. Find any ablations that separate these from reasoning traces.
5. **Direct tests of the mitigation (H3).** Search for stripping or removing reasoning traces before a model switch: "strip reasoning", "remove thinking tokens", "sanitize context model switch", "reasoning trace removal". If none exist, say "no direct evidence".
6. **Adjacent evidence on contamination.** How much does prior model-generated content (not only reasoning) anchor or contaminate later model behavior: context poisoning, anchoring, imitation, LLM contagion, self-preference. Distinguish visible-output contamination from hidden-reasoning contamination.

## Deliverable

Write `/home/bitnom/Code/yellowstone/research/model-switch-reasoning-traces/report.md` with:

- **Verdict** — for each of H1, H2, H3: SUPPORTED / PARTIALLY SUPPORTED / CONTRADICTED / NO DIRECT EVIDENCE, with a confidence level and a one-paragraph justification.
- **Evidence table** — source (title, author, year, URL), type (peer-reviewed / arXiv / official docs / issue thread / blog), exact quote, what it shows, and which hypothesis it bears on.
- **Mechanism analysis** — where reasoning traces could plausibly help versus hurt a new model, and what is model-specific.
- **Confounds** — what else changes on a swap and could explain degradation.
- **Falsification test** — a concrete experiment design (same-model vs cross-model × keep vs strip reasoning, plus strip-only and swap-only controls) with metrics and power considerations.
- **Gaps** — what nobody has measured.

Aim for 15-25 sources, prioritizing primary sources. Quote exact passages; do not present a paraphrase as a quote. Cite URLs. Distinguish "the paper measured this" from "the authors speculate".

## Rules

- Use `web_search` and `fetch_content`; check arXiv, ACL Anthology, OpenReview, official documentation, and GitHub issues.
- Do not overstate. Absence of evidence is a finding.
- Finish by writing the report file, then reply to `assistant-leader` with: verdict per hypothesis, 5-10 key sources, and the report path. Keep the reply under 400 words.
- If a line of inquiry dead-ends after a genuine attempt, record it in the report rather than silently dropping it.
