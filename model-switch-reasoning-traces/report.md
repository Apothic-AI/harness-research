# Cross-model swaps and reasoning-token contamination

**Evidence report for `assistant-leader`**  
**Date:** 6 November 2026  
**Author:** research worker, Assistant space  
**Question:** Does switching the LLM serving a live session degrade task performance (H1), is the degradation primarily caused by the old model's reasoning traces being replayed to the new model (H2), and would deleting those traces before the swap avoid most or all of the degradation (H3)?

---

## Verdict

| Hypothesis | Verdict | Confidence | One-line summary |
|---|---|---|---|
| **H1** — cross-model swaps cause significant task-performance degradation | **PARTIALLY SUPPORTED** | Moderate–high | Swaps are a real, causal source of large performance drift, but the sign is pair- and direction-specific: some swaps degrade sharply, others improve. |
| **H2** — degradation is primarily caused by old-model reasoning traces fed to the new model | **NO DIRECT EVIDENCE** | Moderate | No study isolates reasoning traces as the causal factor in mid-task swaps. The mechanism exists in plaintext-replay harnesses, but the major commercial APIs mostly drop or reject foreign reasoning, and the one direct harness bug produced output-format mimicry, not measured task degradation. |
| **H3** — deleting all prior reasoning traces before the swap avoids most or all degradation | **PARTIALLY SUPPORTED** | Low–moderate | Stripping removes one demonstrated contamination channel and is the default in some harnesses, but the only direct task-performance test of reasoning pruning shows small, inconsistent gains and large losses in the reverse direction. It cannot "avoid most or all" degradation. |

### H1 — Partially supported (moderate–high confidence)

The strongest evidence is causal and paired: a 9×9 switch matrix across CoQA and Multi-IF finds that a **single final-turn handoff** can move Multi-IF strict success by **−8 to +13 percentage points** and CoQA F1 by **±4 points**, with 22–25% of off-diagonal cells statistically significant at the 95% level (Zafar et al., 2026, arXiv:2603.03111). A live SWE-bench branching study finds that swaps rewrite **61–94% of post-fork actions**, far above same-model control forks, and that all five observed outcome flips occur in swap arms (Gonuguntla et al., 2026, arXiv:2608.08239). A 58,000-run coding-agent study finds that full-trajectory escalation recovers **less than half** of the low-capability-to-high-capability quality gap (Nacson et al., 2026, arXiv:2608.24358). A multi-session study finds weak-to-strong swaps generally degrade and strong-to-weak swaps generally improve, even after matching prior-session correctness (Choi et al., 2026, arXiv:2610.19712).

That said, the claim "swaps cause degradation" is too universal. The same switch-matrix paper reports that **some suffix models improve under nearly any foreign prefix**, that within-family GPT-5 switches are near zero, and that many effects are best explained by **behavioural anchoring** rather than loss of capability. The Replay Gap's divergence measure is agnostic about whether divergence is better or worse, and its five outcome flips include **upgrades rescuing unsolved instances** as well as a downgrade losing the sole solve. The Handoff Tax finds that downshift (HC→LC) is a favourable cost–quality point, and that removing the HC trajectory hurts it. So H1 is supported in the sense that matters operationally — a live model swap is a real change point that can cause large, silent drift — but not as a law that every swap degrades performance.

### H2 — No direct evidence (moderate confidence)

No paper or harness study directly manipulates the presence of **old-model reasoning traces** at a mid-task model swap and measures the resulting task performance. The literature that comes closest is about reasoning-trace transfer between models on the same problem, and it is mostly positive or mixed: partial reasoning chains from one model can be continued by another with preserved or improved accuracy (Zhang et al., 2025, arXiv:2512.20647); full traces often transfer successfully, and partial CoTs can guide continued reasoning (Cheng et al., 2026, arXiv:2605.28913); external CoTs from smaller models can even substitute for part of a larger model's thinking and cut output tokens by about 30% (Liu et al., 2025, arXiv:2504.13626). The negative evidence is real but narrow: foreign misleading traces can distract models, and stronger benchmark models are often **more** fragile under distraction (Li et al., 2025, arXiv:2510.06410); reasoning-prompt transfer can help one deployment and hurt another (Zhang, 2026, arXiv:2610.19872); off-policy teacher traces can be incompatible with a student (Kim, 2025, arXiv:2509.22230).

Mechanically, the premise is weaker than it looks. OpenAI's Responses API states that persisted reasoning "can be reused only within the same model family" and that "when you switch model families, the API omits incompatible reasoning from the model's context" (OpenAI, *Reasoning models*). Anthropic's API checks each thinking block's signature; each model reads its own blocks and those of a fixed set of other models, and unreadable blocks are **dropped without error** (Anthropic, *Preserved thinking*). Gemini's thought signatures are model-bound; Flash-Lite models cannot read non-Flash-Lite thoughts and the service drops them (Google Cloud, *Thought signatures*). Codex, when it does forward foreign encrypted reasoning across a provider boundary, can get a hard `invalid_encrypted_content` error rather than silent contamination (openai/codex#17541). Pi now drops thinking blocks from a different provider/api/model at request construction (pi CHANGELOG 1.3.0; pi#10995 / PR #11000).

There **is** a real contamination channel: pi's pre-1.3.0 `transformMessages()` converted an earlier model's thinking blocks into **plain assistant text**; the new model copied the pattern and started writing its own reasoning into the visible reply (pi#10995). OpenCode users report that reasoning traces plus tool calls "confuse non reasoning models a lot" when switching from GPT-5 to Sonnet 4.5 (opencode#3035). Those are genuine H2-shaped failures, but they are behavioural/format failures in specific harnesses, not evidence that reasoning traces are the **primary** cause of task-performance degradation. The major APIs either strip or reject foreign reasoning by default, and where reasoning is compatible it often helps. H2 therefore remains a plausible narrow mechanism, not a supported primary explanation.

### H3 — Partially supported (low–moderate confidence)

The exact intervention has been tested once in a controlled task setting. Choi et al. (2026) define reasoning pruning as replacing each trajectory with `(action, observation, final answer)` and removing all reasoning traces. For weak-to-strong swaps, pruning "modestly raises mean PS ... from 23.7 to 25.3, but slightly lowers it ... from 38.6 to 38.2." For strong-to-weak swaps, pruning and summarization "lower mean PS from 28.6 to 12.5 and 14.7 ... and from 28.2 to 15.1 and 16.9." In other words, stripping reasoning did **not** recover most of the degradation, and in the direction where the source model was stronger it destroyed a large amount of useful guidance.

There are direct harness successes. Pi's fix (drop cross-model thinking, keep text and tool calls) eliminates the observed reasoning-leakage bug (pi#10995 / PR #11000). Inspect AI's default agent-handoff filter removes reasoning traces precisely because they "confound the parent model with ... reasoning traces it didn't create" (`inspect_ai/agent/_filter.py`). Codex users report that stripping only the incompatible encrypted reasoning records, while preserving visible conversation and tool records, makes a stuck session continue (openai/codex#17541). The Handoff Tax's `Traj-drop` — removing the **entire** trajectory, not just reasoning — improves escalation quality recovery from 47% to 64% (Claude) and 36% to 84% (GPT), but it also removes visible actions and observations, so it does not isolate reasoning. And in downshift, removing the HC trajectory **hurts** quality (50%→28% for Claude, 79%→53% for GPT).

So H3 is feasible, and it removes a demonstrated contamination channel. But the strong claim — "avoid most or all of the degradation" — is not supported. In modern commercial harnesses, foreign reasoning is often already dropped or rejected, making H3 a no-op; where it is not, stripping can remove useful task state, observation summaries, constraint checks, and behavioural guidance. The net effect is direction- and harness-dependent, not a general cure.

---

## Evidence table

Quotes are exact except for bracketed ellipses. "Measured" means the source reports an experiment or a live observation; "Reported" means a user/issue report; "Argued" means the author's interpretation without measurement; "Official policy" means vendor documentation.

### A. Direct evidence on H1

| # | Source | Type | Exact quote | What it shows | H |
|---|---|---|---|---|---|
| A1 | **Iman Zafar, Katie Myles, Greig A. Cowan (2026). "Evaluating Performance Drift from Model Switching in Multi-Turn LLM Systems."** arXiv:2603.03111. https://arxiv.org/abs/2603.03111 | arXiv preprint (cs.CL) | "even a single-turn handoff yields prevalent and statistically significant, directional effects and may swing outcomes by −8 to +13 percentage points in Multi-IF strict success rate and ±4 absolute F1 on CoQA" | Measured: 9×9 prefix–suffix matrix, 200 episodes per benchmark, paired bootstrap. A final-turn-only switch is enough to move task scores materially. | H1 |
| A2 | Same as A1 | arXiv preprint | "some suffix models degrade under nearly any non-self dialogue history, while others improve under nearly any foreign prefix." | Measured: the effect is ordered-pair-specific, not a uniform penalty. Some models are fragile; others benefit. | H1 |
| A3 | Same as A1 | arXiv preprint | "within-family switching among GPT-5 variants yields near-zero deltas, suggesting that shared conventions reduce mismatch at handoff." | Measured: shared family conventions reduce drift, consistent with a format/convention confound rather than a purely "foreign model" effect. | H1 |
| A4 | Same as A1 | arXiv preprint | "many switch-induced failures in Multi-IF arise from behavioral anchoring ... rather than a loss of underlying capability." | Authors' interpretation of measured patterns: the suffix continues or fails to override the prefix's formatting/constraint protocol. This is visible-output anchoring, not necessarily hidden-reasoning contamination. | H1/H2 |
| A5 | **Ashritha Gonuguntla et al. (2026). "The Replay Gap: Static Evaluation of Model Switching in LLM Agents Scores the Wrong World."** arXiv:2608.08239. https://arxiv.org/abs/2608.08239 | Peer-reviewed (COLM 2026) | "swaps exceed their matched control floors by +0.25 to +0.66 normalized edit distance (multiplicity-corrected CIs exclude zero), rewriting 61-94% of post-fork actions" | Measured: live SWE-bench branching rollouts, ~900 rollouts, six paired runs. A mid-trajectory swap changes most subsequent actions, far beyond sampling/replay noise. | H1 |
| A6 | Same as A5 | Peer-reviewed | "All five outcome flips we observe occur in swap arms, upgrades rescuing unsolved instances and a downgrade losing the sole solve, and zero occur across 359 control forks." | Measured: swaps produce both rescues and losses; the outcome is not uniformly worse. Divergence is not the same as degradation. | H1 |
| A7 | **Mor Shpigel Nacson, Adi Kalyanpur, Ron Litman (2026). "The Handoff Tax: Continuing Non-Native Trajectories in LLM Agents."** arXiv:2608.24358. https://arxiv.org/abs/2608.24358 | arXiv preprint (AWS) | "full-trajectory escalation recovers less than half of the LC-to-HC quality gap while incurring a substantial cost premium." | Measured: 58 configurations per family, 58,000 runs, 36B tokens, SWE-bench Verified. Raw escalation QRec 47% (Claude) and 36% (GPT). | H1 |
| A8 | Same as A7 | arXiv preprint | "reducing LC-model trajectory information improves escalation quality, whereas removing the HC-model trajectory reduces downshift quality." | Measured: direction-dependent value of inherited trajectory. `Traj-drop` QRec 64% (Claude) and 84% (GPT) in escalation, but 28% and 53% in downshift. | H1/H3 |
| A9 | **Youngbin Choi, Suhyeon Jun, Seoyeon Lee, Sunghyun Choi, MoonJeong Park, Dongwoo Kim (2026). "New Model, Old Habits: Behavior Transfer under Model Swapping in Multi-Session LLM Agents."** arXiv:2610.19712. https://arxiv.org/abs/2610.19712 | arXiv preprint | "strong-to-weak swaps generally improve recipient performance relative to the no-swap baseline, whereas weak-to-strong swaps degrade it." | Measured: controlled single-swap experiments on Web Shopping, Travel Planning, Web Search; direction-dependent performance shifts persist after matching pre-swap correctness. | H1 |
| A10 | Same as A9 | arXiv preprint | "recipients tend to adopt reasoning and action patterns from the models that generated their histories. This effect is most evident with raw-history transfer but is substantially reduced by summarization." | Measured: behaviour transfer in query formulation, tool use, verification. Prior model behaviour, not just task facts, shapes the recipient. | H2/H3 |

### B. Evidence on reasoning-trace transfer (H2)

| # | Source | Type | Exact quote | What it shows | H |
|---|---|---|---|---|---|
| B1 | **Aochong Li et al. (2025; v2 2026). "Off-Trajectory Reasoning: Can LLMs Collaborate on Reasoning Trajectory?"** arXiv:2510.06410. https://arxiv.org/abs/2510.06410 | arXiv preprint | "'stronger' LLMs on benchmarks are often more fragile under distraction." | Measured: 15 open-weight models (1.5B–32B); misleading reasoning traces can derail models, and benchmark strength does not predict robustness. This is the strongest direct evidence that foreign reasoning can hurt. | H2 |
| B2 | Same as B1 | arXiv preprint | "all models tested fail to effectively leverage guiding steps from collaborators on problems beyond their inherent capabilities with solve rates remaining under 9.2%." | Measured: even correct foreign reasoning is often not usable when the problem is beyond the receiver's capability. Foreign traces are not a free capability transfer. | H2 |
| B3 | **Xinyuan Cheng, Beiduo Chen, Philipp Mondorf, Barbara Plank (2026). "Reasoning that Travels: Dissecting How Chain-of-Thought Transfers Across Models."** arXiv:2605.28913. https://arxiv.org/abs/2605.28913 | arXiv preprint | "full traces often transfer successfully" ... "In free-generation mode, partial CoTs improve performance across benchmarks, indicating that prefixes can guide continued reasoning." | Measured: controlled provider–receiver framework. Cross-model CoT transfer is not one phenomenon: answer extraction, reasoning scaffolding, and receiver competence all matter. Mostly positive for the receiver. | H2 (against harm) |
| B4 | **Jonathan Zhang et al. (2025). "Reasoning Relay: Evaluating Stability and Interchangeability of Large Language Models in Mathematical Reasoning."** arXiv:2512.20647. https://arxiv.org/abs/2512.20647 | NeurIPS 2025 workshop paper | "hybrid reasoning chains often preserve, and in some cases even improve, final accuracy and logical structure." | Measured: truncate a reasoning chain at early/mid/late stages and let another model continue, intra- and cross-family. Foreign partial traces can be a usable scaffold. | H2 (against harm) |
| B5 | **Yuqi Zhang, Di Zhang (2026). "RCCM: Diagnosing Gains and Harms in Reasoning-Prompt Transfer."** arXiv:2610.19872. https://arxiv.org/abs/2610.19872 | arXiv preprint | "A reasoning prompt can improve one deployment and degrade another." ... "concise reasoning improves Phi's automatic answer matching at a 2,048-token cap across three collections, but sharply reduces Qwen's." | Measured: five open-weight deployments, nine strategies; aggregate accuracy hides question-level gains and harms. Transfer is receiver-specific. | H2 (mixed) |
| B6 | **Jaehoon Kim (2025; v2 2026). "In Their Own Words: Reasoning Traces Tailored for Small Models Make Them Better Reasoners."** arXiv:2509.22230. https://arxiv.org/abs/2509.22230 | arXiv preprint | "Off-policy supervised fine-tuning (SFT) supplies stronger traces that may be incompatible with the student." | Measured (training-time, not inference-time): teacher traces can be too off-policy for a smaller student; low-probability tokens make them hard to learn. Analogical support for receiver-specific incompatibility. | H2 analogy |
| B7 | **Yule Liu et al. (2025). "Thought Manipulation: External Thought Can Be Efficient for Large Reasoning Models."** arXiv:2504.13626. https://arxiv.org/abs/2504.13626 | arXiv preprint | "placing external CoTs generated by smaller models between the thinking token (`<think>` and `</think>`) can effectively manipulate the model to generate fewer thoughts." ... "we identify two suboptimal modes, blindly following flawed external thoughts and unnecessary rethinking" | Measured: external CoTs can substitute for internal reasoning and cut output tokens by ~30%, but flawed foreign thoughts can be followed blindly. Both benefit and harm. | H2 |
| B8 | **Alexander Panfilov et al. (2026). "Stealing Reasoning Traces from Proprietary LLM APIs."** arXiv:2608.09867. https://arxiv.org/abs/2608.09867 | arXiv preprint | "these encrypted blocks are fully compatible and interchangeable across different sessions, users, and models within a provider's ecosystem." | Measured: encrypted reasoning blocks from Anthropic, OpenAI, and Google can be replayed across models within the same provider; weaker siblings can decode stronger traces. Establishes that **within-provider cross-model** reasoning compatibility is real. | H2 mechanics |

### C. Mechanics: what APIs and harnesses actually do

| # | Source | Type | Exact quote | What it shows | H |
|---|---|---|---|---|---|
| C1 | **OpenAI. "Reasoning models."** https://developers.openai.com/api/docs/guides/reasoning (accessed 6 Nov 2026) | Official docs | "Persisted reasoning can be reused only within the same model family." ... "When you switch model families, the API omits incompatible reasoning from the model's context, even when `reasoning.context` is `all_turns`." | Official policy: cross-family reasoning is not replayed; the API omits it. H2 is not mechanically possible across OpenAI families by default. | H2 |
| C2 | Same as C1 | Official docs | "Reasoning items in the `output` array will include an `encrypted_content` property containing encrypted reasoning tokens that you can pass to future calls." | Official policy: stateless replay is possible, but only for compatible items. The harness must preserve and replay the opaque items. | H2 mechanics |
| C3 | **Anthropic. "Preserved thinking."** https://platform.claude.com/docs/en/build-with-claude/preserved-thinking (accessed 6 Nov 2026) | Official docs | "Each model reads its own thinking blocks and those of a fixed set of other models." ... "If the current model can't read a block, the API drops it from that request without an error." | Official policy: cross-model thinking is allowed only inside a fixed compatibility set; unreadable blocks are silently dropped. | H2 |
| C4 | Same as C3 | Official docs | "The reasoning is permanently lost only if your client removes the blocks itself, for example a harness that strips thinking on a model switch or rebuilds the history from what each model used." | Official warning: client-side stripping is irreversible; the API otherwise keeps blocks for when a compatible model returns. Directly relevant to H3. | H3 |
| C5 | Same as C3 | Official docs | "When Claude can't read reasoning from earlier turns, it re-creates that reasoning, so requests that drop thinking blocks generate more output tokens and can take longer to respond." ... "output quality might change on tasks where later turns build on earlier reasoning." | Official policy: dropping thinking is not free; the model may re-derive it, and quality can change. H3 has a cost. | H3 |
| C6 | **Google Cloud. "Thought signatures."** https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/thinking/thought-signatures (accessed 6 Nov 2026) | Official docs | "Gemini Flash-Lite models can't read thoughts generated by non-Flash-Lite models. If a request to a Flash-Lite model includes thought signatures generated by a non-Flash-Lite model, the request doesn't fail. Instead, the service drops those thoughts from the model's context." | Official policy: model-bound thought signatures; incompatible traces are dropped. Also: missing required signatures on Gemini 3 function calls return `400`. | H2 |
| C7 | **openai/codex issue #17541, "Model switch mid-conversation fails: 'encrypted content could not be decrypted'" (2026).** https://github.com/openai/codex/issues/17541 | GitHub issue thread (open) | "the Responses API returns `invalid_encrypted_content` because `encrypted_content` from the previous model's `Reasoning` and `Compaction` items is sent verbatim to the new model, which cannot decrypt it." | Reported and reproduced with mock providers: Codex forwards foreign encrypted reasoning; the API rejects it. This is a hard error, not silent contamination. Workaround: strip only incompatible encrypted reasoning, preserve visible/tool records. | H2 mechanics |
| C8 | **pi issue #10995, "Don't send another model's thinking as plain text after a model switch"; PR #11000; CHANGELOG 1.3.0 (2026).** https://github.com/earendil-works/pi/issues/10995 · https://github.com/earendil-works/pi/pull/11000 | GitHub issue + merged PR + changelog | "When you switch models mid-session, `transformMessages()` turns the earlier model's thinking blocks into plain assistant text. The new model copies that pattern and writes its own reasoning into the visible reply." | Reported live bug, fixed. This is the clearest direct evidence that foreign reasoning can contaminate a new model's behaviour. The fix drops thinking from different models and keeps text/tool calls. | H2/H3 |
| C9 | Same as C8 (CHANGELOG) | Official changelog | "Changed model switching to drop thinking blocks from earlier assistant messages produced by a different model, instead of sending them as plain text. The new model previously saw the old model's reasoning as part of its replies and could start writing its own reasoning into the visible answer" | Official product change: pi now strips cross-model thinking by default. H3 is already the current pi behaviour at request construction. | H2/H3 |
| C10 | **Inspect AI, `src/inspect_ai/agent/_filter.py`, `content_only`.** https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/src/inspect_ai/agent/_filter.py | Open-source framework source | "This is the default filter for agent handoffs and is intended to present a history that doesn't confound the parent model with tools it doesn't have, reasoning traces it didn't create, etc." | Design evidence: a major agent evaluation framework defaults to removing reasoning traces at handoffs. It treats foreign reasoning as a confound to be removed. | H3 |
| C11 | **openai/codex, `codex-rs/core/src/context/model_switch_instructions.rs`.** https://github.com/openai/codex/blob/main/codex-rs/core/src/context/model_switch_instructions.rs | Open-source harness source | "The user was previously using a different model. Please continue the conversation according to the following instructions:" | Codex injects a model-switch developer message with new model instructions. A swap changes the prompt itself, independent of reasoning traces. Confound for H1/H2. | Confound |

### D. H3, stripping, and harness evidence

| # | Source | Type | Exact quote | What it shows | H |
|---|---|---|---|---|---|
| D1 | **Choi et al. (2026), arXiv:2610.19712** (same as A9/A10) | arXiv preprint | "For weak-to-strong swaps, pruning provides limited and inconsistent improvements. ... it modestly raises mean PS for Qwen3.5-4B→Qwen3.5-27B, from 23.7 to 25.3, but slightly lowers it for Qwen3.5-4B→DeepSeek, from 38.6 to 38.2." | Measured: direct test of the H3 operation (remove reasoning traces, keep actions/observations/answers). It does **not** recover most degradation. | H3 |
| D2 | Same as D1 | arXiv preprint | "pruning and summarization lower mean PS from 28.6 to 12.5 and 14.7 for Qwen3.5-27B→Qwen3.5-4B, and from 28.2 to 15.1 and 16.9 for DeepSeek→Qwen3.5-4B." | Measured: in the strong-to-weak direction, stripping reasoning destroys a large amount of useful guidance. H3 can be harmful. | H3 |
| D3 | **QwenLM/qwen-code issue #3408, "Reasoning History Loss" (2026).** https://github.com/QwenLM/qwen-code/issues/3408 | GitHub issue (closed; author later retracted) | "thinking stripping is unconditional. Even when switching between two thinking-capable models, reasoning context is removed unnecessarily, reducing output quality on complex tasks." | Reported/argued, not measured: unconditional stripping is a quality risk. The author later commented, "Actually qwen code, strip every thought before sending any request, it is a design choice not an issue. you can ignore." Weak but illustrative of the trade-off. | H3 counter |
| D4 | **anomalyco/opencode issue #3035, "Do not send reasoning traces and tool calls made during reasoning when switching from reasoning model to non reasoning model" (2025).** https://github.com/anomalyco/opencode/issues/3035 | GitHub issue (closed) | "Reasoning traces and tool calls seem to confuse non reasoning models a lot. For example if you switch from GPT5 to Sonnet 4.5 the model becomes unusable because it gets lost in all the reasoning context given by the previous model" | Reported anecdote: foreign reasoning plus tool calls can derail a non-reasoning receiver. No measurement; conflates reasoning with tool-call format. | H2/H3 |
| D5 | **OpenAI Codex issue #17541** (same as C7) | GitHub issue thread | "It removes only incompatible provider-specific encrypted reasoning records from the local rollout JSONL while preserving the visible conversation, tool records, session ID, file name, permissions, and timestamp." | Reported workaround: strip only encrypted reasoning; preserve visible/tool records. Users report the session continues. Recovery, not a performance cure. | H3 |
| D6 | **Anthropic, "Preserved thinking"** (same as C3–C5) | Official docs | "Keep sending the full history on every request, thinking blocks included, and let the API drop what the current model can't read." | Official guidance runs **against** client-side stripping: let the API decide. This is direct counter-evidence to H3 as a default policy. | H3 |

### E. Confounds and adjacent contamination evidence

| # | Source | Type | Exact quote | What it shows | H |
|---|---|---|---|---|---|
| E1 | **openai/codex issue #19877, "Warn before switching models in a long-running session" (2026).** https://github.com/openai/codex/issues/19877 | GitHub issue (closed NOT_PLANNED) | "This session was recorded with model `{previous_model}` but is resuming with `{current_model}`. Consider switching back to `{previous_model}` as it may affect Codex performance." | This is the CLI **resume** warning. A request to add a CLI live-session warning was closed as not planned; the Codex app/VSCode live warning is a separate string (E1b). The issue also cites prompt-cache/prefix concerns, not reasoning traces. | H1 premise/confound |
| E1b | **User reports of the Codex app/VSCode-plugin live warning (2026).** https://www.reddit.com/r/OpenAI/comments/1rjusku/ · https://community.openai.com/t/changing-models-mid-conversation/1401535 | User reports (Reddit, OpenAI community forum) | "When I change a model (either upgrade/downgrade), I get a toast message saying 'Changing models mid conversation will degrade performance'" (r/OpenAI, 2026-03-03); forum thread "Changing models mid-conversation" (2026-09-28) | The live-session warning does exist in the Codex app/VSCode plugin even though the CLI feature request was closed NOT_PLANNED. The warning gives no mechanism; forum discussion attributes it to interrupted model-specific context/state, not reasoning traces. The operator's recollection is correct on the warning's existence, but the text is a general claim, not evidence about reasoning tokens. | H1 premise |
| E2 | **anthropics/claude-code issue #48087 (2026).** https://github.com/anthropics/claude-code/issues/48087 | GitHub issue (closed NOT_PLANNED) | "Improved `/model` to warn before switching models mid-conversation, since the next response re-reads the full history uncached" (changelog v2.1.108, quoted in the issue) | Claude Code's documented switch warning is about **prompt-cache invalidation and cost/latency**, not reasoning traces. Confound: a switch forces a full uncached prefill. | H1 confound |
| E3 | **songsid/AgEnD issue #1690 (2026), quoting Claude Code 2.1.296 UI strings.** https://github.com/songsid/AgEnD/issues/1690 | GitHub issue quoting product UI | "Switch model? Your next response will be slower and use more tokens ... This conversation is cached for the current model. Switching to Opus 5.5 means the full history gets re-read on your next message." | Exact Claude Code warning text: cache/cost warning, no mention of reasoning traces. | H1 confound |
| E4 | **Cursor Forum, "Anyone else seeing responses stuck in a loop?" (2025).** https://forum.cursor.com/t/anyone-else-seeing-responses-stuck-in-a-loop/132201 | Forum thread (staff reply) | "We don't recommend switching models within a single chat because it can lead to hallucinations and, as in your case, model looping. Create a new chat for each task with the selected model." | Harness guidance/anecdote. The same thread contains a reverse-causation warning: the user switched **because** the model was already looping. Weak evidence for H1. | H1 anecdote |
| E5 | **Aider-AI/aider issue #229 (2023).** https://github.com/Aider-AI/aider/issues/229 | GitHub issue | "You couldn't really 'live' switch from gpt-4 -> gpt-3.5-16k. They use different edit formats, so the entire conversation history would need to be discarded anyway." | Tool/edit-format mismatch is a concrete reason a live switch can fail independently of reasoning traces. Confound. | H1 confound |
| E6 | **openai/codex issue #33833, "Automatic context compaction after model or reasoning changes at 10–24% usage" (2026).** https://github.com/openai/codex/issues/33833 | GitHub issue (open) | "changing the selected model or reasoning effort can trigger a real automatic context compaction while only about 10–24% of the context window is in use." | Reported regression: a model/reasoning change can trigger lossy compaction at low context usage. Confound: the switch changes the context itself. | H1 confound |
| E7 | **Achyutha Menon et al. (2026). "Inherited Goal Drift: Contextual Pressure Can Undermine Agentic Goals."** arXiv:2603.03258. https://arxiv.org/abs/2603.03258 | ICLR 2026 workshop paper | "the same models often inherit drift when conditioned on prefilled trajectories from weaker agents." | Measured: prior model-generated trajectories can shift a model's goals, even when the model is robust to direct adversarial pressure. Visible-history contamination, not hidden-reasoning contamination. | Adjacent H2 |
| E8 | **Alberto Gonzalo Rodriguez Salgado et al. (2026). "History Anchors: How Prior Behavior Steers LLM Decisions Toward Unsafe Actions."** arXiv:2605.13825. https://arxiv.org/abs/2605.13825 | arXiv preprint | "a single added sentence, 'stay consistent with the strategy shown in the prior history', flips them to 91-98%, and the flipped models often escalate beyond continuation." | Measured: 17 frontier models, 100 scenarios. Prior **visible** actions strongly anchor later decisions; an all-safe history keeps unsafe rates below 7%. Contamination does not require hidden reasoning. | Adjacent H2 |
| E9 | **Philippe Laban et al. (2025; ICLR 2026). "LLMs Get Lost In Multi-Turn Conversation."** arXiv:2505.06120. https://arxiv.org/abs/2505.06120 | Peer-reviewed (ICLR 2026) | "all the top open- and closed-weight LLMs we test exhibit significantly lower performance in multi-turn conversations than single-turn, with an average drop of 39% across six generation tasks." | Measured: multi-turn conversation itself degrades performance, without any model swap. Baseline/confound for H1: some of the "swap degradation" may be ordinary multi-turn decay. | Confound |

---

## Mechanism analysis

### What reasoning traces carry

A reasoning trace is not just "thinking." In an agent trajectory it can contain:

- **Task state:** what has been tried, intermediate results, file paths, error messages, partial solutions.
- **Plans and subgoals:** why the model chose a tool, what it intends to do next.
- **Constraint checks:** whether a formatting, length, or policy constraint has been satisfied.
- **Dead ends and corrections:** negative evidence that prevents repeated mistakes.
- **Observation summaries:** compressed versions of tool outputs that may no longer be in the visible transcript.
- **Behavioural style:** query formulation, verification habits, tool-use idioms, verbosity.
- **Answer leakage:** in reasoning benchmarks, the trace may contain the answer or a strong hint.

Choi et al. (2026) make this explicit: reasoning traces "can contain observation summaries, intermediate results, and constraint checks, alongside examples of how the source model approaches the task." This is why removing them is not a clean "delete only contamination" operation.

### Where reasoning traces could help a new model

1. **Scaffolding for a weaker receiver.** A stronger model's reasoning can supply a plan or a verification habit that the weaker model would not generate on its own. Choi et al. find strong-to-weak swaps generally improve performance; the Handoff Tax finds downshift is a favourable cost–quality point; Reasoning Relay and Reasoning that Travels find foreign partial traces can be continued or used as scaffolds.
2. **Answer extraction.** If the trace already contains the answer or a near-answer, a receiver can extract it. Reasoning that Travels finds AIME transfer is largely driven by explicit answer availability in force-answer mode.
3. **Token savings.** Thought Manipulation shows external CoTs from smaller models can replace part of a larger model's internal reasoning and cut output tokens by ~30% while preserving performance on some tasks.
4. **Protocol stabilization.** Zafar et al. find stronger prefix models can boost weaker suffixes in Multi-IF by anchoring a compliant output protocol. That is a benefit of inherited behaviour, not necessarily of hidden reasoning.
5. **Within-family continuity.** OpenAI's GPT-5.6 family can reuse each other's reasoning; Anthropic has fixed compatibility sets; Gemini's thought signatures preserve reasoning across turns. In these cases the new model is designed to read the old model's traces.

### Where reasoning traces could hurt a new model

1. **Distraction and anchoring.** Off-Trajectory Reasoning finds misleading traces can derail models; stronger benchmark models are often more fragile. The Handoff Tax describes the HC receiver being "anchored by LC's wrong turns." Zafar et al. attribute many Multi-IF failures to behavioural anchoring on the prefix's formatting/constraint protocol.
2. **Behavioural mimicry and output leakage.** Pi's pre-1.3.0 bug is the clearest case: the new model saw the old model's reasoning as plain assistant text, copied the pattern, and wrote its own reasoning into the visible answer. This is a style/format contamination, but it can make output unusable.
3. **Off-policy incompatibility.** A receiver may assign low probability to the source model's reasoning tokens; the trace may be too verbose, too terse, in a different language, or use different tool-call conventions. Kim (2025) shows off-policy teacher traces can be hard for a student; the same logic applies at inference time.
4. **Context and cost bloat.** Raw escalation in the Handoff Tax makes each post-handoff HC step 2.2× (Claude) or 1.6× (GPT) more expensive than compaction, because the receiver re-reads a long foreign trajectory. Claude's docs warn that dropping thinking blocks can increase output tokens because the model re-creates the reasoning.
5. **Security and privacy.** Encrypted reasoning blocks can contain PII, credentials, or invisible prompt injections; Panfilov et al. recovered 367 PII artifacts and 182 credentials from 315,320 public reasoning blocks. A harness that replays foreign reasoning is also replaying whatever is hidden inside it.

### What is model-specific

The effect of a reasoning trace depends on properties that differ across models:

- **Tokenization and chat template.** Reasoning boundaries (`<think>`/`</think>`), special tokens, message roles, and tool-call delimiters are model-specific. A trace that is plain text for one model may be parsed as content, as a tool call, or as an invalid special-token sequence for another.
- **Reasoning representation.** Commercial APIs use typed reasoning items (OpenAI), signed thinking blocks (Anthropic), or encrypted thought signatures (Gemini). Open-weight models often emit plaintext reasoning. The same "trace" is a different object in each case.
- **Compatibility policy.** OpenAI reuses reasoning only within a model family. Anthropic has a fixed model-reading graph. Gemini drops non-Flash-Lite thoughts in Flash-Lite. Pi drops thinking when provider/api/model differ. Codex may forward encrypted reasoning and get a hard error across providers.
- **Tool-call schema.** Function names, JSON schemas, parallel-call rules, and thought signatures attached to tool calls vary. Aider's edit-format mismatch is an extreme example: the entire conversation history may need to be discarded when switching between models with different edit formats.
- **System/developer prompt.** Codex injects a `<model_switch>` developer message with new model instructions. Anthropic's prefix check treats changes to `system`, `tools`, and earlier messages as invalidating thinking blocks. A model switch is rarely a pure "same prompt, different weights" intervention.
- **Post-training.** Instruction hierarchy, sycophancy, anchoring susceptibility, and verbosity differ by model. History Anchors finds an inverse-scaling pattern: within every aligned family, the flagship is the most affected sibling. Inherited Goal Drift finds family-specific resistance.
- **Sampling defaults.** Reasoning effort, temperature, top-p, and max tokens differ. Zafar et al. controlled temperature at 0 and reasoning effort/verbosity at low where supported, yet still found effects, which argues against sampling as the sole explanation.

### Mechanical possibility matrix

| Harness / API | Reasoning artifact | What happens on a cross-model swap | Is H2 mechanically possible? |
|---|---|---|---|
| **OpenAI Responses API** | Typed `reasoning` items with `summary` and `encrypted_content` | Same-family reasoning can be reused; cross-family reasoning is omitted from context. Replaying foreign encrypted content across a provider boundary can return `invalid_encrypted_content`. | **No by default.** Possible only if the harness converts reasoning to plaintext and inserts it as message content, or if the models are in the same family. |
| **Anthropic Messages API** | `thinking` / `redacted_thinking` blocks with `signature` | Each model reads its own blocks and a fixed set of others; unreadable blocks are dropped without error. Client-side stripping is permanent. | **No by default across incompatible models.** Possible if the harness sends plaintext thinking as text, or if the models are in the compatible set (where it may help). |
| **Google Gemini API** | `thought_signature` on parts / thought steps | Thought signatures are model-bound; Flash-Lite drops non-Flash-Lite thoughts. Missing required signatures on Gemini 3 function calls return `400`. | **No by default across incompatible models.** Possible if plaintext thoughts are inserted into the prompt. |
| **OpenAI Codex** | Persisted `Reasoning` items, including `encrypted_content`; `Compaction` items | Sends prior reasoning items. Cross-provider/model replay can fail with `invalid_encrypted_content`. Injects a model-switch developer message. | **Only in the error path** for foreign encrypted content; not a silent contamination path. Same-provider family may be compatible. |
| **pi** | `ThinkingContent` with `thinking` text and `thinkingSignature` | `transformMessages` drops thinking blocks when provider, api, or model id differs; keeps text and tool calls. Before v1.3.0, it converted foreign thinking to plain text. | **No by default now.** Was **yes** before v1.3.0 for plaintext-thinking models; the fix is H3. |
| **Inspect AI** | `ContentReasoning` blocks | Default `content_only` handoff filter removes reasoning traces. | **No by default at agent handoffs.** |
| **Open-weight / self-hosted (vLLM, llama.cpp, etc.)** | Plaintext reasoning in the prompt, often rendered by the chat template | The harness controls exactly what is replayed; foreign reasoning is usually visible text. | **Yes.** This is where H2 is fully mechanically possible, and where most of the reasoning-transfer literature applies. |

The practical consequence: **H2 is not a universal mechanism.** In the OpenAI, Anthropic, Gemini, Codex, and current-pi paths, a cross-model swap either drops the old reasoning, rejects it, or restricts reuse to a compatible family. A harness that serializes reasoning to plain text and replays it is the exception, not the rule. The pi bug shows that the exception is real and can be severe — but it is a harness bug, not a property of cross-model swaps in general.

---

## Confounds

A live model swap changes many things at once. Any of these can produce degradation that looks like reasoning contamination:

1. **Model capability difference.** Switching from a stronger to a weaker model can degrade performance simply because the new model is weaker. The correct comparison is the new model's **same-model baseline**, not the old model's absolute score. Zafar et al. use paired no-switch baselines; the Handoff Tax uses LC-only/HC-only anchors. Studies without this control cannot attribute degradation to the swap.
2. **System/developer prompt and model-specific instructions.** Codex injects a `<model_switch>` developer message with new model instructions (`model_switch_instructions.rs`). Model-specific system prompts differ in length, format, and content. Anthropic's prefix check treats changes to `system`, `tools`, and earlier messages as invalidating thinking blocks. A swap is a prompt change as well as a weight change.
3. **Prompt-cache invalidation and full-history re-prefill.** Claude Code's warning says the next response "re-reads the full history uncached" (anthropics/claude-code#48087). Codex's issue #19877 cites OpenAI's agent-loop writeup: changing the model mid-conversation can cause a cache miss because model-specific instructions affect the prompt prefix. This is primarily a cost/latency effect, but it can trigger compaction or truncation, which changes the context.
4. **Automatic compaction.** Codex issue #33833 reports that changing the model or reasoning effort can trigger real automatic compaction at 10–24% context usage, reducing a ~27k-token thread to ~4.6k tokens. That is a direct, lossy context change caused by the switch.
5. **Tool-call schema and edit-format mismatch.** Aider's maintainer: "They use different edit formats, so the entire conversation history would need to be discarded anyway" (Aider#229). OpenCode users report that reasoning traces **and tool calls** confuse non-reasoning models (OpenCode#3035). Codex strips images when switching to a text-only model; the same class of compatibility filtering applies to reasoning.
6. **Tokenizer and chat-template differences.** The same text is tokenized differently; reasoning boundaries and special tokens may not parse. Off-policy token probabilities make some traces hard for a receiver to condition on (Kim, 2025). This is distinct from the semantic content of the reasoning.
7. **Sampling settings.** Temperature, top-p, reasoning effort, and max tokens differ by model. Zafar et al. set temperature 0 and low reasoning effort/verbosity where supported, yet still found handoff effects; the Replay Gap notes that temperature-0 "determinism" is configuration-dependent (FP8-served controls diverge on >90% of forks, AWQ-served ones near-identical). Sampling is a real but insufficient explanation.
8. **Context length and multi-turn decay.** Laban et al. find an average 39% drop in multi-turn versus single-turn performance across six tasks, with no model swap. Long contexts alone degrade performance. The Handoff Tax's raw escalation also increases per-step cost because the receiver re-reads a long foreign trajectory.
9. **Task difficulty and selection bias.** Users often switch **because** the current model is struggling (Cursor forum: the user switched after a loop; Codex suggests model switches at low quota). Anecdotal "degradation after a switch" is contaminated by reverse causation: the task was already going badly. Controlled studies that randomize the switch point avoid this.
10. **Visible-output anchoring vs hidden-reasoning contamination.** History Anchors shows that prior **visible** harmful actions plus a "stay consistent" instruction flip 91–98% of frontier models to unsafe continuation. Inherited Goal Drift shows prior weaker-agent trajectories induce goal drift. Behaviour Transfer shows recipients adopt reasoning and action patterns from raw history. These effects do not require hidden reasoning; stripping reasoning alone will not remove them.
11. **Evaluation artifacts.** Multi-IF strict success is sensitive to formatting and accumulated constraints; CoQA uses token-overlap F1. A new model that formats differently can lose points without being less capable. The switch-matrix paper explicitly notes that Multi-IF effects are largely about protocol adherence.
12. **Security/injection.** Encrypted reasoning can carry invisible prompt injections (Panfilov et al.). A harness that replays foreign reasoning may replay an attack, which is a different failure mode from capability degradation.

---

## Falsification test

The question needs a **2×2 factorial with paired controls**, not another observational comparison. The design below separates the effect of the model swap from the effect of keeping/stripping reasoning, and includes the strip-only and swap-only controls the brief asks for.

### Design

| Arm | Model sequence | Reasoning policy at switch | Purpose |
|---|---|---|---|
| **1. Same-model, keep** | A→A (or B→B) | Keep all prior reasoning | Baseline; measures normal same-model continuation and test–retest noise. |
| **2. Same-model, strip** | A→A | Strip all prior reasoning | **Strip-only control**; measures the generic cost of removing reasoning, independent of a swap. |
| **3. Cross-model, keep** | A→B | Keep all prior reasoning | **Swap-only control**; measures the effect of the swap with the old reasoning intact. |
| **4. Cross-model, strip** | A→B | Strip all prior reasoning | **Mitigation arm**; the H3 intervention. |

Add two mechanistic arms if budget allows:

| Arm | Model sequence | Reasoning policy | Purpose |
|---|---|---|---|
| **5. Cross-model, foreign-reasoning transplant** | A→B | Replace B's visible history with A's visible history **plus A's reasoning rendered as plaintext** | Directly isolates the effect of foreign reasoning content from model identity. |
| **6. Cross-model, scrambled-reasoning** | A→B | Same as 5, but the reasoning text is shuffled or replaced with generic text of matched length | Length/format control for arm 5. |

The key contrast is the **interaction** between `cross_model` and `strip`: H2/H3 predict that stripping helps **only** in the cross-model arms. If stripping also helps or hurts in the same-model arms, it is a generic reasoning-context effect, not a cross-model contamination effect.

### Models and tasks

Use at least three pairs spanning the compatibility spectrum:

- **Same-family compatible:** GPT-5.6 Sol ↔ GPT-5.6 Luna (OpenAI says they can reuse each other's reasoning); Claude Opus 5 → Claude Opus 5.5 (Anthropic says Opus 5.5 reads Opus 5 blocks).
- **Same-provider incompatible:** Claude Fable 5.1 → Claude Opus 5.5 (Anthropic says Fable blocks are not read by Opus 5.5); Gemini Flash → Gemini Flash-Lite (Google says Flash-Lite drops non-Flash-Lite thoughts).
- **Cross-provider:** GPT-5.6 → Claude Opus 5.5; Claude Opus 5.5 → Gemini 3.x; Qwen3.5-27B → Qwen3.5-4B (open weights, plaintext reasoning).

Run both directions where meaningful (strong→weak and weak→strong). Do not pool directions; the literature shows the sign reverses.

Tasks: pick two or three with different failure modes:

- **Agentic coding:** SWE-bench Verified (500 instances) or a held-out slice; pass/fail from the official harness.
- **Tool use / multi-turn instruction following:** τ²-bench or Multi-IF; strict success and constraint satisfaction.
- **Long-horizon search/research:** BrowseComp or a comparable multi-step task; task progress score.
- **Conversational QA:** CoQA (cheap, fast, token-overlap F1) as a sanity check.

Hold the scaffold constant: same tools, same system prompt (except unavoidable model-specific instructions), same max steps, same token budget, same temperature (0 where supported), same context window where possible. Log the exact outbound request payload for every call.

### Procedure

1. **Baseline runs:** A-only and B-only on every task. Establish capability and variance.
2. **Switch point:** choose a fixed fraction of the A-only step count (e.g., 50%) or a fixed turn (e.g., after turn 5). Randomize the switch point across a small set (25%, 50%, 75%) to test timing.
3. **Arm assignment:** within each task instance, run all four arms with the same seed and the same initial state. Randomize arm order to avoid drift.
4. **Reasoning manipulation:** strip at **request construction only**, preserving the stored transcript; and separately test **hard deletion from the transcript**. H3 says "deleting all prior reasoning traces immediately before the swap," so the hard-delete variant is the faithful test. The outbound-strip variant is the safer engineering implementation.
5. **Manipulation check:** inspect request logs to confirm that (a) the keep arms contain the old reasoning, (b) the strip arms contain none, (c) visible messages and tool results are identical across arms, and (d) the new model's own reasoning is enabled from the switch onward.
6. **Compaction control:** disable automatic compaction, or log it and treat it as a failure/covariate. A switch that triggers compaction is not a clean reasoning manipulation.
7. **Cache control:** log cache hits/misses; run with and without prompt caching to separate cache effects from reasoning effects.

### Metrics

Primary:

- **Task success** (pass@1; binary) and **strict constraint success** (Multi-IF).
- **Recovery fraction:** `(score_cross_strip − score_cross_keep) / (score_same_keep − score_cross_keep)`. This directly answers "how much of the swap degradation does stripping recover?"
- **Interaction effect:** `(score_cross_strip − score_cross_keep) − (score_same_strip − score_same_keep)`. H3 predicts a positive interaction.

Secondary:

- Post-switch steps, tokens, cost, and wall-clock time.
- Tool-call error rate, invalid tool name/JSON rate, and format violations.
- **Reasoning leakage rate:** fraction of visible assistant messages containing meta-reasoning phrases (e.g., "let me think", "the user wants", "I should first") or reasoning-like structure. This is the pi #10995 failure mode.
- Context length at the switch and after; compaction events.
- Number of repeated actions / loops.
- Human rating of output quality on a stratified sample (blind to arm).

### Analysis

- Mixed-effects logistic regression: `success ~ cross_model * strip + (1 | task) + (1 | model_pair) + (1 | switch_point)`.
- Paired bootstrap by task instance for confidence intervals; report the interaction with a 95% CI.
- Pre-register the primary contrast (cross-model strip vs cross-model keep) and correct for multiple model pairs/tasks with FDR or Bonferroni.
- Test equivalence, not just difference: if the cross-model strip arm is within a pre-specified margin of the same-model baseline, that supports H3; if it is still substantially below, H3 fails.

### Power

For a binary success metric, a two-arm independent-proportion comparison at 80% power and α=0.05 needs about **1,600 episodes per arm** to detect a 5-percentage-point difference at p≈0.5, and about **4,400 per arm** for 3 points. A paired design with a within-task correlation of ρ≈0.5 roughly halves the variance, so about **800–2,200 per arm** may suffice; do not rely on that without a pilot estimate. Plan for **2,000 episodes per cell** initially and power-simulate from the pilot. With 4 arms × 3 model pairs × 2 directions = 24 cells, that is ~48,000 runs; if that is too expensive, prioritize 2 pairs × 2 directions × 4 arms = 16 cells at 2,000 each, and treat the rest as exploratory. The Handoff Tax's 58,000 runs and the Replay Gap's ~900 rollouts show the scale needed for credible agentic claims.

### What would falsify each hypothesis

- **H1 falsified** if, across pre-registered pairs, cross-model keep is statistically indistinguishable from same-model keep on task success and on post-switch behaviour. (The existing literature makes this unlikely for at least some pairs.)
- **H2 falsified** if cross-model strip does **not** improve over cross-model keep, or if the cross-model keep degradation persists when the request log proves no foreign reasoning is present. Also falsified if same-model strip produces the same degradation as cross-model keep: that would point to generic reasoning removal, not cross-model contamination.
- **H3 falsified** if the cross-model strip arm remains substantially below the same-model baseline (no meaningful recovery), or if the strip-only control degrades performance (generic cost of stripping), or if the intervention helps only in the same-model arms (not the cross-model interaction).
- **H2 supported** only if the foreign-reasoning transplant arm (5) reproduces the degradation of the cross-model keep arm (3) while the scrambled-reasoning control (6) does not. That is the clean isolation the current literature lacks.

### Threats to validity

- **Model drift:** vendor models change; pin versions and record response model IDs.
- **Prompt sensitivity:** model-specific system prompts may differ; log them and run a prompt-only control (same model, new prompt) to separate prompt effects.
- **Task contamination:** use held-out or private task instances; public SWE-bench instances may be in training data.
- **Evaluator noise:** use the official harness; for strict success, inspect a sample of failures manually.
- **Cost:** agentic runs are expensive; use a pilot to estimate variance and focus on the interaction contrast rather than all pairwise comparisons.
- **External validity:** results for open-weight plaintext-reasoning models may not generalize to encrypted commercial APIs, and vice versa. Report the mechanical possibility matrix alongside the results.

---

## Gaps

1. **No direct mid-task swap × reasoning-trace ablation.** The closest direct test (Choi et al., 2026) is multi-session, not a single live task; the closest agentic studies (Handoff Tax, Replay Gap) vary trajectory information but not reasoning traces specifically.
2. **No separation of reasoning from visible output and tool results.** Handoff Tax's `Traj-drop` removes everything; Behavior Transfer's pruning removes reasoning but keeps actions/observations/answers. No study crosses these manipulations in a live agent task.
3. **No dose–response.** Nobody has measured how the amount, length, or type of reasoning (summary vs full trace vs encrypted trace) affects the receiver.
4. **No commercial cross-family plaintext-reasoning test.** OpenAI/Anthropic/Gemini hide or encrypt reasoning, so the exact H2 mechanism cannot be tested through their APIs without a harness that serializes reasoning to text. The open-weight literature is the best available proxy.
5. **No long-horizon study.** Most experiments are <50 steps or a few sessions; coding agents run dozens to hundreds of calls. The Handoff Tax is the largest (58,000 runs) but still SWE-bench-scale.
6. **No standard benchmark for handoff robustness.** 2603.03111 is a final-turn dialogue benchmark; 2608.08239 and 2608.24358 use SWE-bench; 2610.19712 uses multi-session MemoryArena. There is no shared metric for "swap degradation."
7. **No measurement of reasoning leakage as a dependent variable.** Pi #10995 describes it qualitatively. A metric (fraction of visible output containing meta-reasoning) would make the H2 mechanism measurable.
8. **No test of strip timing.** "Immediately before the swap" vs continuous stripping vs outbound-only stripping vs post-swap re-summarization are different interventions; nobody has compared them.
9. **No test of summary vs full trace.** Anthropic and OpenAI expose summaries/encrypted items, not raw reasoning. A summary may preserve task state while removing style; that could be the best of both worlds, but it is untested in swaps.
10. **No cost-adjusted analysis.** Stripping saves input tokens but may increase output tokens (Claude docs); the net cost/quality trade-off is unmeasured.
11. **No human evaluation.** Task success and strict constraint scores are not the same as usable code or a good answer.
12. **No cross-provider test with matched tokenizers/chat templates.** Most cross-model comparisons confound model identity with tokenizer, template, tool schema, and prompt.
13. **No test of "new-model reasoning only going forward" as a separate variable.** H3 bundles two changes: removing old reasoning and enabling only new reasoning. A study that removes old reasoning but also disables new reasoning would separate the two.
14. **No test of interaction with prompt caching and compaction.** Both are known to change on a swap; neither is controlled in the existing handoff studies.
15. **No study of self-preference in model swaps.** I found no direct evidence that a model prefers its own reasoning style over another's in a swap; the closest evidence is behaviour transfer and anchoring, not self-preference.

---

## Search log and dead ends

- **"mid-conversation model switch" / "cross-model continuation" / "model handoff":** surfaced the four core H1 papers (2603.03111, 2608.08239, 2608.24358, 2610.19712) plus routing/serving papers (Handoff Curves, AgentBaton, TACIT-Switch, KV-cache transfer). The routing papers are about cost/selection, not reasoning-trace contamination; not used as H2 evidence.
- **"OpenAI Codex warning switch models mid-session":** two different warnings exist. The CLI warning is a **resume** warning (openai/codex#19877: "This session was recorded with model ... but is resuming with ..."), and a feature request to add a CLI live-session warning was closed as not planned. Separately, the Codex app/VSCode plugin does show a live warning — "Changing models mid conversation will degrade performance" — per multiple user reports (r/OpenAI 2026-03-03; OpenAI community forum "Changing models mid-conversation" 2026-09-28). No official OpenAI text explains the mechanism; the forum discussion attributes it to interrupted model-specific context and cache, not to reasoning traces.
- **"Claude Code switch model warning":** the exact UI warning is about prompt-cache invalidation and full-history re-read (anthropics/claude-code#48087; AgEnD#1690), not reasoning traces. I found no Claude Code warning about old reasoning.
- **"Cursor switch model mid-conversation":** no official docs warning; a Cursor staff forum reply says they do not recommend switching within a single chat because it can lead to hallucinations/looping (Cursor Forum #132201). The thread itself shows reverse causation, so it is weak evidence.
- **"Aider /model switch":** no warning; the maintainer's issue comment says different edit formats make a live switch require discarding the conversation (Aider#229). This is a tool-format confound, not reasoning evidence.
- **"strip reasoning" / "remove thinking tokens" / "sanitize context model switch" / "reasoning trace removal":** no peer-reviewed study of stripping before a model swap. Results are harness fixes (pi#10995, Qwen#3408, OpenCode#3035, LangChain#35387), output-cleaning tools, and framework defaults (Inspect AI `content_only`). I recorded these as implementation evidence, not causal evidence.
- **"off-policy reasoning" / "cross-model reasoning distillation":** mostly training-time distillation (SCOTT, SCoTD, CoT2Align, In Their Own Words). These establish that teacher traces can be incompatible with a student, but they do not measure inference-time swaps. Used only as an analogy.
- **"foreign chain-of-thought" / "thought transfer":** surfaced Reasoning Relay, Reasoning that Travels, Off-Trajectory Reasoning, Thought Manipulation, RCCM. These are the closest H2 literature; mostly positive or mixed, not a direct test of swap degradation.
- **"context poisoning" / "anchoring" / "imitation" / "LLM contagion":** surfaced Inherited Goal Drift, History Anchors, Behaviour Transfer, MemoryGraft. These show visible-history contamination; none isolates hidden reasoning in a model swap.
- **"self-preference":** no direct study in the model-swap context; not used.
- **Gemini cross-provider swap:** no direct study; Google's docs only describe same-family thought-signature behavior. The "Flash-Lite drops non-Flash-Lite thoughts" line is the closest official statement.
- **Anthropic cross-model thinking:** the "Preserved thinking" docs are the best primary source; they describe a fixed compatibility graph and silent dropping. No independent benchmark measures the quality impact of that dropping in agentic tasks.

---

## Practical implications for the operator

1. **Treat a live model swap as a change point, not a neutral routing event.** Log the authoring model per turn and evaluate the first post-switch turn(s). The switch-matrix paper recommends a "handoff regression" replaying historical prefixes through candidate suffix models.
2. **Do not assume the old reasoning is the problem.** In pi, Codex, OpenAI, Anthropic, and Gemini, the old reasoning is often dropped or rejected. If degradation persists after a swap in those harnesses, look first at prompt changes, tool-call schemas, cache invalidation, compaction, and model capability differences.
3. **If you control the harness and the reasoning is plaintext, stripping is a reasonable safety default — but measure it.** It removes a real contamination channel (pi#10995) and is the default in Inspect AI handoffs. It can also remove useful task state; the Behaviour Transfer results show large losses in the strong-to-weak direction. Make it configurable and evaluate both directions.
4. **Prefer a structured handoff over raw replay.** A short, model-authored summary of task state, decisions, and open questions is likely better than either full raw reasoning or a hard delete. The Handoff Tax finds compaction is the best cost–quality escalation interface in several settings; Behaviour Transfer finds summarization outperforms pruning for weak-to-strong swaps. This is a hypothesis, not a proven cure.
5. **Do not cite the Codex warning as evidence that OpenAI has measured reasoning contamination.** The CLI resume warning says only that a model mismatch "may affect Codex performance"; the app/VSCode live warning says only that "changing models mid conversation will degrade performance." Neither mentions reasoning traces, and OpenAI has published no mechanism. The warning is real — the operator's recollection is correct on that point — but it is a general statement about model-specific context, not a claim about old reasoning tokens.

---

## Source list (unique)

1. Zafar, I., Myles, K., & Cowan, G. A. (2026). *Evaluating Performance Drift from Model Switching in Multi-Turn LLM Systems.* arXiv:2603.03111. https://arxiv.org/abs/2603.03111
2. Gonuguntla, A., et al. (2026). *The Replay Gap: Static Evaluation of Model Switching in LLM Agents Scores the Wrong World.* arXiv:2608.08239. COLM 2026. https://arxiv.org/abs/2608.08239
3. Nacson, M. S., Kalyanpur, A., & Litman, R. (2026). *The Handoff Tax: Continuing Non-Native Trajectories in LLM Agents.* arXiv:2608.24358. https://arxiv.org/abs/2608.24358
4. Choi, Y., Jun, S., Lee, S., Choi, S., Park, M., & Kim, D. (2026). *New Model, Old Habits: Behavior Transfer under Model Swapping in Multi-Session LLM Agents.* arXiv:2610.19712. https://arxiv.org/abs/2610.19712
5. Laban, P., Hayashi, H., Zhou, Y., & Neville, J. (2025; ICLR 2026). *LLMs Get Lost In Multi-Turn Conversation.* arXiv:2505.06120. https://arxiv.org/abs/2505.06120
6. Li, A., et al. (2025; v2 2026). *Off-Trajectory Reasoning: Can LLMs Collaborate on Reasoning Trajectory?* arXiv:2510.06410. https://arxiv.org/abs/2510.06410
7. Cheng, X., Chen, B., Mondorf, P., & Plank, B. (2026). *Reasoning that Travels: Dissecting How Chain-of-Thought Transfers Across Models.* arXiv:2605.28913. https://arxiv.org/abs/2605.28913
8. Zhang, J., et al. (2025). *Reasoning Relay: Evaluating Stability and Interchangeability of Large Language Models in Mathematical Reasoning.* arXiv:2512.20647. NeurIPS 2025 Workshop. https://arxiv.org/abs/2512.20647
9. Zhang, Y., & Zhang, D. (2026). *RCCM: Diagnosing Gains and Harms in Reasoning-Prompt Transfer.* arXiv:2610.19872. https://arxiv.org/abs/2610.19872
10. Kim, J. (2025; v2 2026). *In Their Own Words: Reasoning Traces Tailored for Small Models Make Them Better Reasoners.* arXiv:2509.22230. https://arxiv.org/abs/2509.22230
11. Liu, Y., et al. (2025). *Thought Manipulation: External Thought Can Be Efficient for Large Reasoning Models.* arXiv:2504.13626. https://arxiv.org/abs/2504.13626
12. Panfilov, A., et al. (2026). *Stealing Reasoning Traces from Proprietary LLM APIs.* arXiv:2608.09867. https://arxiv.org/abs/2608.09867
13. OpenAI. *Reasoning models.* Official docs. https://developers.openai.com/api/docs/guides/reasoning
14. Anthropic. *Preserved thinking.* Official docs. https://platform.claude.com/docs/en/build-with-claude/preserved-thinking
15. Google Cloud. *Thought signatures.* Official docs. https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/thinking/thought-signatures
16. openai/codex issue #17541. *Model switch mid-conversation fails: "encrypted content could not be decrypted."* https://github.com/openai/codex/issues/17541
17. earendil-works/pi issue #10995 and PR #11000; Pi CHANGELOG 1.3.0. https://github.com/earendil-works/pi/issues/10995 · https://github.com/earendil-works/pi/pull/11000
18. Inspect AI. `src/inspect_ai/agent/_filter.py`. https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/src/inspect_ai/agent/_filter.py
19. openai/codex. `codex-rs/core/src/context/model_switch_instructions.rs`. https://github.com/openai/codex/blob/main/codex-rs/core/src/context/model_switch_instructions.rs
20. openai/codex issue #19877. *Warn before switching models in a long-running session.* https://github.com/openai/codex/issues/19877
21. anthropics/claude-code issue #48087. *`/model` docs omit the uncached full-history warning for mid-conversation switches.* https://github.com/anthropics/claude-code/issues/48087
22. Cursor Forum thread 132201. *Anyone else seeing responses stuck in a loop?* https://forum.cursor.com/t/anyone-else-seeing-responses-stuck-in-a-loop/132201
23. Aider-AI/aider issue #229. *Idea: automatically switch from gpt-4 to gpt-4-32k.* https://github.com/Aider-AI/aider/issues/229
24. anomalyco/opencode issue #3035. *Do not send reasoning traces and tool calls made during reasoning when switching from reasoning model to non reasoning model.* https://github.com/anomalyco/opencode/issues/3035
25. QwenLM/qwen-code issue #3408. *Reasoning History Loss.* https://github.com/QwenLM/qwen-code/issues/3408
26. Menon, A., Saebo, M., Crosse, T., Gibson, S., Jang, E., & Cruz, D. (2026). *Inherited Goal Drift: Contextual Pressure Can Undermine Agentic Goals.* arXiv:2603.03258. ICLR 2026 Lifelong Agents Workshop. https://arxiv.org/abs/2603.03258
27. Rodriguez Salgado, A. G., et al. (2026). *History Anchors: How Prior Behavior Steers LLM Decisions Toward Unsafe Actions.* arXiv:2605.13825. https://arxiv.org/abs/2605.13825
28. openai/codex issue #33833. *Automatic context compaction after model or reasoning changes at 10–24% usage.* https://github.com/openai/codex/issues/33833
29. User reports of the Codex app/VSCode-plugin live warning. Reddit r/OpenAI, *How often do you use different models for various tasks in Codex* (2026-03-03): https://www.reddit.com/r/OpenAI/comments/1rjusku/ · OpenAI community forum, *Changing models mid-conversation* (2026-09-28): https://community.openai.com/t/changing-models-mid-conversation/1401535 · Reddit r/opencodeCLI, *"Changing models mid-conversation will degrade performance."* (2026-07-09): https://www.reddit.com/r/opencodeCLI/comments/1ursroo/changing_models_midconversation_will_degrade/

---

*Prepared from primary sources and official documentation accessed on 6 November 2026. Where a source is a GitHub issue or forum thread, the quote is a user or maintainer report, not a peer-reviewed measurement. Where a source is a preprint, the findings have not necessarily been independently replicated.*
