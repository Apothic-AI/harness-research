# Decision models for the fleet — research notes, 2026-11-29

Research by Muse, Nov 29, 2026, at Tom's request. Sources: the termination-lag
assessment (`~/.local/state/yellowstone/termination-lag-assessment-20261124.md`,
written by self-improvement-leader Nov 24, 2026), beads swarm-idq and
swarm-rfp, live web checks of JevBench, Hugging Face, and pi.dev (Nov 29, 2026).

## 1. The paper: termination lag

*Termination Lag: Coding Agents Solve Early but Stop Late* (arXiv:2611.14960).

It records and evaluates the repository patch after every agent step. Its
central metric is the gap between the first benchmark-correct patch and the
run's final patch.

- Median normalized lag: **35%** for Qwen3-Coder on SWE-bench Verified,
  **60%** for Laguna-XS.2. Post-fix steps are mainly verification and
  exploration.
- Final correctness regresses in **1–8% of solved trajectories** (the agent
  undoes a correct patch before stopping); many regressions are repaired
  before termination.
- The paper's oracle is retrospective: it knows which patch is correct from
  benchmark evaluation. It is an upper bound, not a deployable stopping
  signal.

Why it matters for the fleet: the fleet pays for those post-fix steps on every
run, and the 1–8% regression risk is a correctness problem, not just a cost
problem.

## 2. Applicability to the Pi fleet (from the assessment)

The fleet's Pi extension API can observe turns, messages, tool execution, and
`turn_end`, but a generic extension cannot prove that a repository patch is
correct. It does not know the task's test oracle, base commit, or whether a
test command is complete and authoritative. `pi-fleet-hooks` is therefore a
suitable place for instrumentation and guardrails, not a universal
correctness-based auto-stop.

Options assessed:

- **Prompt-only instruction** ("stop after tests pass"): cheap but advisory;
  does not prevent a model from exploring or editing again.
- **Hard turn/cost caps**: easy to implement but can truncate the repair
  before a first correct patch and do not distinguish productive work from
  post-fix verification. Useful as a last-resort budget, not the primary
  mitigation.
- **Learned trajectory stopping** (EET / EarlyEval / AgentStop): not ready for
  an unconditional fleet default — the model/provider/task distribution
  differs from the paper and false-positive stops are costly. Needs an offline
  corpus and shadow evaluation first.
- **Harness-aware RL**: outside Pi/fleet scope; requires training data and
  model control.
- **Automatic stop after tests pass**: only safe when the harness explicitly
  identifies a trusted test command, observes exit code 0, confirms the
  working tree has not changed since the command began, and the task contract
  says that command is sufficient. Generic Pi cannot infer these conditions.
- **First-passing-patch snapshot**: valuable, but only after a trusted
  verifier reports pass. A Pi extension can snapshot a patch or temporary Git
  index at a verifier boundary; it cannot restore or submit automatically
  without task-owner policy, because later changes may intentionally improve a
  passing patch.

**Tom's constraint:** he explicitly rejects arbitrary fixed token/turn caps as
the primary mitigation — required work varies substantially by task, model, and
thinking level. The fleet should not impose a numeric post-fix cap.

## 3. The recommended staged path (from the assessment)

1. **Instrumentation / orchestrator first (low risk):** an opt-in observer
   that records per-turn patch identity, source-edit/tool activity,
   test-command boundaries, exit codes, and post-verifier activity. Never stop
   or rewrite the working tree automatically. Use a temporary Git index so
   snapshotting does not alter the checkout.
2. **Trusted verifier contract:** a narrow opt-in command/configuration (for
   example, a task-local `termination.verifier`) rather than parsing arbitrary
   shell commands. Require exit 0, unchanged source state during verification,
   and an explicit verifier declaration.
3. **First-pass snapshot:** when the declared verifier passes, persist the
   patch identity and snapshot artifact outside the worktree. Report
   `first_verified_patch`; do not auto-restore or auto-submit by default. This
   preserves the 1–8% of runs that later undo an otherwise correct patch,
   without imposing a cap.
4. **Post-fix vigilance:** after a verified pass, track whether the agent edits
   source again, reruns verification, explores, or produces a new patch.
   Inject a steering notice that a verified patch exists and ask whether
   continuing is justified. An orchestrator decision based on observed
   behavior, not elapsed turns.
5. **Decision-model shadow evaluation:** feed a compact factual state to a
   stop/continue classifier. Evaluate JEV `jev-latest`, open Apache-2.0
   Strands Decider v2, Perplexity Decider v1.3 / Flash v1.3, and — only with
   authorization — hosted Baseten bison-1 / groundhog-1. Keep thresholds in
   fleet code; low confidence must continue monitoring or ask a human, never
   silently stop. Do not call paid endpoints or install models in this stage.
6. **Policy only after evidence:** consider an automatic stop suggestion or
   explicit rollback command only after shadow data measures false stops,
   missed stops, post-pass regressions, and recovered regressions. No fixed
   cap is required or recommended.

Placement and cost: `pi-fleet-hooks` is best for observation, snapshot
metadata, and steering (it sees Pi events and can remain opt-in/local). The
Herdr harness is best for lane-level budgets and process supervision, but it
lacks repository/test semantics and must not interrupt a working lane based
only on elapsed turns. Agent prompts are best for low-cost behavioral
guidance and weakest enforcement — useful as the first shadow treatment.
Observer cost: one small local metadata write per turn plus a temporary-index
diff; no provider call. Expected savings from early-stop are potentially large
(paper oracle medians 35–60% of post-fix steps), but fleet savings cannot be
claimed until shadow measurements establish how often declared verifiers
correspond to a truly sufficient patch.

Disposition (assessment): do not implement unconditional automatic stopping or
automatic restoration now. Implement the opt-in observer/verifier contract and
shadow metrics first. Reversible, cheap, and produces fleet-specific evidence.

## 4. Where the fleet's decision-model work stands (Nov 29, 2026)

- Nov 24, 2026: Tom raised the decision-model idea in the main chat
  ("decision model... Like JEV... Currently we aren't using any decision model
  but it's been on my radar"). Self-improvement-leader finished the assessment
  the same day at 13:12.
- Two-stage plan: Stage 1 (bead swarm-idq) observer first; Stage 2 (bead
  swarm-rfp) decision model second, shadow-test only.
- **Correction, Nov 25, 2026:** Tom rejected code snapshots. swarm-idq was
  re-scoped to **prompt-based steering only** — agents receive the right
  prompts at the right moments based on observable task/turn lifecycle
  signals. No code snapshots, patch identity capture, temporary Git index,
  automatic stop/restore/submit, or paid model endpoints. The assessment is
  background, not authorization for the rejected snapshot scope.
- **Stage 1 delivered** in that prompt-based form. **Stage 2 (swarm-rfp) has
  NOT started** — it is in yellowstone-leader's P2/P3 triage backlog.
- Bead swarm-rfp (P2, OPEN, assignee yellowstone-leader, created 2026-11-24):
  "Shadow-test decision model for post-verifier stop judgments." Compare JEV
  jev-latest, open Strands Decider v2, Perplexity Decider v1.3, and (if
  authorized) Baseten bison-1/groundhog-1. Feed compact state: goal, verifier
  result, changed files/patch identity, tests, last tool/result, post-pass
  edits, remaining work. Own confidence thresholds in code; low confidence
  must not stop. No fixed token/turn caps, no paid endpoint calls, no
  automatic stop or restore until false-positive/false-negative evidence is
  collected.

## 5. Decision types a decision model could serve

Recorded scope is **stop judgments** (continue/stop after a verifier pass).
Tom's broader framing for where a decision model could help in the fleet:

- compaction decisions (when/what to compact),
- reasoning-effort decisions (which effort level for a call),
- message eviction (what to drop from context),
- plus one further kind Tom could not recall — **not recorded anywhere found;
  left open rather than guessed**.

## 6. Pi extensions and harnesses that already use decision models

None of these is installed in the fleet. The fleet's own Yellowstone
pi-extensions and herdr-plugins contain zero mentions of decision models,
deciders, or Jev. What exists is public, on pi.dev:

- **pi-automode-classifier** (npm, v0.5.1, Nov 25, 2026, MIT, by deepu105,
  1,163 downloads/mo): auto mode for Pi and Hermes agents in the Claude Code
  style — deterministic rules first, then a decision model (LANCET, Kev, Laya,
  or **Jev**), then a chat decider or a confirm prompt. Decides per tool call
  whether it runs, asks, or is blocked. In the author's four Pi sessions, all
  three stages together asked about 4 of 258 calls and called the chat model
  17 times instead of 42. Can run fully local (nothing leaves the machine)
  with a local model in stage 3 or only Kev/Laya/LANCET in stage 2.
- **@logan-robbins/smartypants** (v0.5.0, Oct 8, 2026, Apache-2.0): live
  system diagram, compact IntentCode memory, intent-drift flags. Claude
  decides by default; Typesafe Jev optional.
- **smart-approve** (v2.9.0, Nov 28, 2026, MIT, by mentalfl0w, 722/mo):
  high-risk-only approval hook with LLM risk analysis, behavior detection,
  protected-path interception, and decision memory, for oh-my-pi and pi-agent.
- **meraGPT Decider 1 harness** (blog, Sep 24, 2026): a custom agent harness
  built with Pi and Decider 1 via TypeSafe's JS SDK (`@typesafe-ai/sdk`). Three
  gates, each one Decider 1 call: **Route** (which model handles the request),
  **Guard** (is a shell command safe to run), **Done** (is the answer
  finished). Every question is narrow, asks about one trait, and is phrased in
  the positive form. Confidence is a probability, so the harness can set its
  own threshold (e.g. below 0.6 goes to the larger model).

## 7. JevBench — the decision-model leaderboard

JevBench is real, and "JevBench" is several unrelated projects sharing the
name. The main leaderboard is **Benchmark Heaven's** independent board
(benchmarkheaven.com/jev-models): each system answers 1,500 typed decisions
(300 public, 1,200 sealed) and is scored on Intelligence, Calibration, Speed,
and Cost. Other projects sharing the name: BenchLM's page (republishes an
older Benchmark Heaven release), LeanMCP's open framework, Queen's University
Belfast coherence tests, and jevbench.dev (decision models playing games such
as StarCraft II). Scores do not carry across boards or releases.

- Board v1.8.7 (Nov 3, 2026): baselabs **mammoth-1** leads the open-weights
  Capability ranking at **85.2**; Super Decider leads the hosted-API Composite
  at 78.5. TypeSafe's Jev 1.13.0 and 1.14.0 score **77.1** and **75.0**
  Capability.
- Board v1.6.27 (Oct 17, 2026): **kettei-fat** (Sqwish) leads Capability at
  **86.3**, d1-ultra (Liquid AI) 80.5, Jev 1.14.0 at 75.0 (rank 7).
- JevBench v1.0: GPT-5.6 Luna (low reasoning effort) leads at 97.1%, Jev
  1.13.0 at 96.3% (95% intervals overlap — read the top rows as a group, not a
  podium). Best open rebuild: openjev-sglang (Qwen3.6-35B-A3B) at 95.5%.
  Cheapest metered route: Jev 1.13.0 at $0.027 per 1,000 decisions.
- **Open-weights models do outscore the proprietary Jev on Capability** —
  Tom's recollection is borne out.
- Best calibrated on JevBench v1.0: **DeepSeek V4.1 Flash** (thinking default),
  ECE 0.009 with verbalized probabilities.

## 8. Open-weights decision models (LLM-based)

- **grounded-ai/agent-decision-3b** (Hugging Face, v2 Oct 2026): a LoRA
  adapter for LiquidAI/d1-3B (3.1B) plus `calibration.json`. One forward pass,
  no text generation, a probability for every allowed answer. Typed questions:
  are the tool calls correct (and if not, what is wrong), is this tool call a
  correct next step (also catches actions planted by prompt injection), should
  the agent call a tool / ask the user / decline, is the response supported by
  the context. Test set 2,255 rows never seen in training: **91.9% overall
  accuracy** (v2), 87.7% on "is this tool call a correct next step"
  (AgentDojo, τ-bench), 93.8% on "is the response supported by the context".
  As a cascade's first stage: 75% of decisions come out at 90% confidence or
  more, and 98.3% of those are right.
- **johannhartmann/openbmb_decide-1B** (Hugging Face): MiniCPM-V-4.7-1B
  fine-tuned with LoRA and a Clef-style joint-schema decision head on
  `LocalLLaMA/typed-decisions`. **79.2% accuracy** per decision (base model
  with a fresh head: 30.0%), ECE 0.0175. Caveat: the test split was also the
  training evaluation split, so the ECE is optimistic.
- **RD-Bench paper** (alphaxiv 2611.00774, "Decision-Centric Research: A
  Calibrated Decision Model and Benchmark for Scientific Agents"): a Qwen3-0.6B
  -Base model with LoRA reads candidate answers through a shared token readout
  and restricted softmax — one forward pass, argmax plus calibrated
  probabilities, no autoregressive generation. **89.4% Top-1 accuracy** on
  held-out research domains, vs 27.8% for its question-only counterpart and
  **36.4% for DeepSeek-V4.1-Flash**. 24 decision types in six categories
  (state understanding, evidence and validity, planning and next action,
  research strategy, agent control, human/advisor escalation); the benchmark
  instantiates ten.
- **Intelif** (open decision model): self-hosted on CPU, mentioned in the
  Tetris benchmark paper (arXiv 2603.02348) — plays mid-pack but takes 27 s per
  move on a CPU, about 650x longer than reported on a GPU. Deployment matters
  as much as weights.

## 9. Sources

- Paper: arXiv:2611.14960, *Termination Lag: Coding Agents Solve Early but
  Stop Late*.
- Assessment: `~/.local/state/yellowstone/termination-lag-assessment-20261124.md`
  (self-improvement-leader, Nov 24, 2026).
- Beads: swarm-idq (Stage 1, prompt-based steering), swarm-rfp (Stage 2,
  shadow-test decision model) — both P2, assignee yellowstone-leader.
- JevBench: https://benchmarkheaven.com/jev-models and
  https://jevmodel.org/jevbench/ ; explainer:
  https://parallel.ai/ai/articles/jevbench-benchmark
- grounded-ai/agent-decision-3b:
  https://huggingface.co/grounded-ai/agent-decision-3b
- johannhartmann/openbmb_decide-1B:
  https://huggingface.co/johannhartmann/openbmb_decide-1B
- RD-Bench paper: https://alphaxiv.org/abs/2611.00774v1
- pi-automode-classifier: https://pi.dev/packages/pi-automode-classifier
- smartypants: https://pi.dev/packages/@logan-robbins/smartypants
- smart-approve: https://pi.dev/packages/smart-approve
- meraGPT Decider 1 harness:
  https://meragpt.com/blog/agent-harness-with-pi-and-decider-1

## 10. Open question

Whether to fold these findings into swarm-rfp (the open-weights candidates
and the JevBench numbers) and have yellowstone-leader pick the bead up out of
triage. Tom has not decided yet (Nov 29, 2026).
