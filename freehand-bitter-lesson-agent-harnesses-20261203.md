# Freehand: The Bitter Lesson Comes to Agent Harnesses

The thesis is the Bitter Lesson applied to agent harnesses:
mainstream harnesses decide a great deal on the model's behalf —
prompts prescribe how to approach a task, tool suites and timeouts
fix how to act, threshold compaction decides what to remember — and
every such decision is fixed before the model has seen the task.
For weaker models these presets are a crutch; for frontier models
they become a cage. Freehand is built on one rule: **give the model
a shell, its own memory, and a meter — and let it decide everything
else.**

This is the most directly challenging of the three papers filed
Dec 3, 2026, because it tests the opposite instinct from the
direction the fleet has been going. Yellowstone has been adding
scaffolding; Freehand says strip it. That challenge is recorded
here honestly, including the part where the paper's own data puts
the fleet's default model on the other side of the line.

- Paper: Zezi Zeng, Yuke Zhao, Muzhao Tian, Yifan Yang, Qi Dai,
  Bei Liu, Kai Qiu, Bohan Zhuang, Jihua Zhu, Chong Luo —
  "Freehand: The Bitter Lesson Comes to Agent Harnesses" —
  arXiv:2612.02442, submitted Dec 1, 2026 —
  https://arxiv.org/abs/2612.02442
- Code: https://github.com/microsoft/FreeHand — MIT, Microsoft
  Research AgentOpt series. Dec 3 re-check: 1,068 stars, 85 forks,
  79 commits, 2 releases, created 2026-11-17. Alpha: **Freehand
  has no sandbox** — the model's commands run with your
  permissions and nothing asks first; use a container or VM for
  code you do not trust.
- Retrieved: 2026-12-03, abstract + full HTML text + repo README.
  Figures below are the paper's own; see §7 for the caveats that
  travel with them.
- Filed at Tom's direction, third of three papers from the feed,
  after SC2SE (`sc2se-self-correction-self-evolution-20261203.md`)
  and RACE (`race-rule-evolving-agentic-context-engineering-20261203.md`).

## 1. What Freehand is

Freehand retains only the core observe–reason–act loop, and returns
strategy, execution, and working memory entirely to the model. Its
model-facing surface is a ~200-word prompt, a single bash tool, and
runtime context self-management. The prompt describes only how the
execution loop operates, what interface and context-editing
capability are available, and what resource metrics appear in the
status footer: *"Nothing else is decided for you. How you approach
the task, how you use your context, and so on are all yours to
manage."*

- **A shell, with time under the model's control.** One function
  tool, `bash(command, timeout_s?)`, with no task-specific wrappers
  or auxiliary tools; replying without a tool call terminates the
  loop cleanly. The model sets the timeout of every command itself,
  so it can build the abstraction a task needs and wait for a long
  computation instead of polling it. The paper's example: under a
  30-second cutoff, one Terminal-Bench 4 run turns a single wait
  into 334 polling calls, at more than ten times the cost of an
  agent that sets its own timeout.
- **Memory as a file.** The conversation history lives in the
  environment as an editable file in the provider's native message
  format (`transcript.json`), so managing memory becomes one more
  action performed with the same shell — pruning a stale log,
  condensing a finished subtask, checkpointing results to disk.
  Because the format is native, the model can even insert a
  screenshot into its own context to look at it, gaining vision
  without a vision tool.
- **A meter instead of rules.** After every turn the harness
  reports context size, tokens, cost, and elapsed time, telling
  the model where it stands but never what to do about it.

What stays with the host are the boundaries around the decisions:
permissions, sandboxing, and total budgets limit what an agent may
do, not how it should solve the task. Handing back a decision works
only if the model also receives the lever for it — that is the
principle, and it is also the test the fleet should apply to any
borrow: removing a rule without giving the model the lever that
rule was standing in for is not Freehand, it is just a missing
rule.

## 2. What the mainstream harnesses actually decide

The paper audited eight widely used harnesses through source code
and captured API requests — Codex, Gemini CLI, Claude Code,
DeepSeek Harness, OpenCode, Pi, GitHub Copilot CLI, and Aider —
and inventoried them along three axes: behavioral guidance,
specialized tools, and threshold context management. Static prefix
= default instructions + enabled built-in tool schemas.

| Harness | Static prefix | Default tools | Context management |
|---|---|---|---|
| Codex CLI | ~15.1K tokens | 23 | Auto-summarization at 90% window |
| Gemini CLI | ~9.5K | 16 | Threshold compression + output masking |
| Claude Code | ~8.5K | 22 | Auto-summarization + output clearing |
| DeepSeek Harness | ~6.5K | 34 | 8,192-char output pruning + 80% auto-summary |
| OpenCode | ~5.2K | 10 | Overflow summary + recent-tail retention |
| Pi | ~1.2K | 4 (read, write, edit, bash) | Auto-summarization near window limit |
| **Freehand** | **~0.35K** | **1 (bash)** | **Direct model-side context self-management** |

Pi is already the lightest of the audited harnesses by a wide
margin — ~1.2K tokens and 4 tools, against Codex's ~15.1K and 23 —
and it still prescribes how files must be read and edited (read
instead of cat or sed, edit for targeted replacements, write only
for new files or full rewrites). Freehand's point is that even Pi's
remaining rules cost more than they save on frontier models.

## 3. Results

Across five domains and three frontier model families, 11 settings,
191 evaluation rounds, all harnesses pinned to their latest default
versions at evaluation time, run in identical containers and
official verifiers. Benchmarks: Terminal-Bench 4 (63 tasks),
Terminal-Bench Science (70 tasks), Agents' Last Exam (105 tasks),
OSWorld 2.1 (108 Ubuntu GUI tasks), AutomationBench (600 enterprise
workflow tasks). Frontier models: GPT-6-astra, Claude Opus 5.5,
Gemini 4 Carbon. The 11 settings are the 5 benchmarks × Astra and
Opus (10), plus Gemini 4 Carbon on Terminal-Bench 4.

- **Freehand outscores the first-party harness of every model —
  Codex, Claude Code, and Gemini CLI — in all 11 settings, by 5.1
  points on average at 49% lower cost** (cost reduction 30–74%
  across settings), and runs fastest on average. In a controlled
  side-by-side rerun on the same machines, API endpoints, and time
  window, each of the other harnesses takes 17–62% longer.
- Averaged over the ten Astra and Opus settings: Freehand 63.2%
  at $3.23 per task and 31.7 min, against first-party harnesses
  58.4% at $6.70, Pi 59.3% at $4.49, DeepSeek Harness 57.4% at
  $12.76, OpenCode 56.8% at $5.16. Task-level paired permutation
  tests and two-level cluster bootstraps: aggregate score gains
  and cost reductions against first-party and open-source
  harnesses are all statistically significant (p < 0.001, per the
  paper).
- **Pi is named as one of the harnesses Freehand beats, in every
  setting.** Examples: Terminal-Bench 4 Astra, Freehand 57.1% /
  $3.12 vs Pi 51.1% / $3.89; Terminal-Bench Science Astra, 63.8%
  / $7.71 vs Pi 62.9% / $8.96; OSWorld 2.1 Astra, 76.2% / $3.96
  vs Pi 72.0% / $8.17; AutomationBench Opus, 54.4% / $0.19 vs Pi
  53.3% / $0.20. The paper's summary: removing Pi's remaining
  file-tool rules and threshold compaction yields +6.0 points on
  Terminal-Bench 4 Astra and +9.4 points at $3.96 vs $19.58 on
  OSWorld 2.1 Astra (the latter figure is against DeepSeek
  Harness; see Table 2 for the per-setting split).
- It also beats OpenCode, DeepSeek Harness, and mini-swe-agent,
  a bash-only harness that still fixes its workflow and timeouts
  (Terminal-Bench 4: mini-swe-agent 53.7% / $4.21 vs Freehand
  57.1% / $3.12). Fewer tools alone do not explain the gain.

Where the savings come from, per the paper's token accounting:
replacing dozens of built-in tools and MCP schemas with bash
eliminates the ~5.2K–15.1K-token static prefix carried on every
turn (~0.35K in Freehand, −93% to −98%); cumulative input tokens
fall 44–91% relative to first-party harnesses across the 11
settings. Trajectories show what changes when the model decides:
it writes task-specific scripts instead of chaining tool calls
(85.1% of Freehand calls on Agents' Last Exam execute multi-stage
pipelines or bespoke Python scripts, vs 51.5% in Codex), waits
instead of polling (Codex averages 11.6 write_stdin PTY polls per
task on ALE vs 0 in Freehand; Claude Code injects 38–199 runtime
reminders per task), and prunes its context at subtask boundaries
(a matched-pass microarch-modeling run caps peak context 5.0×
lower, 48.7K vs 241.6K, and finishes at $8.60 vs $25.13).

Ablations, inside the same Freehand loop with GPT-6-astra:

- Removing context self-management (replacing it with 90%
  threshold auto-compaction) leaves accuracy statistically
  unchanged on both benchmarks tested, while raising per-task cost
  by 19% and 7%. Capability gains and the bulk of cost savings
  stem from strategy and execution freedom; self-management
  further reduces cost on long-horizon tasks.
- Restoring Codex's prompt and tools, keeping Freehand's loop and
  context self-management intact, drops accuracy by 3.8 points on
  Agents' Last Exam and 2.5 points on Terminal-Bench 4, at +68%
  and +53% cost. Prescriptive prompts and specialized tools are
  the primary driver of both score loss and cost inflation, per
  the paper.
- mini-swe-agent trails Freehand by 3.5 points at 35% higher cost
  with nearly double the cross-round SD, isolating the penalty of
  its six-step SWE checklist and hardcoded 30-second timeout.

## 4. The reversal: lower-tier models, and where Flash sits

The crucial qualifier is stated in the abstract itself, and the
paper tests it directly on Terminal-Bench 4 (63 tasks, 5 rounds
each):

| Model (lower-tier) | First-party harness | Freehand |
|---|---|---|
| GPT-6 Sol | Codex 34.9% | 29.2% |
| Claude Sonnet 5.5 | Claude Code 41.6% | 34.9% |
| **DeepSeek V4.1 Flash** | **DeepSeek Harness 28.9%** | **23.8%** |

First-party harnesses outscore Freehand by 5.1–6.7 points on all
three lower-tier models. On frontier models the order reverses
completely: Freehand leads by 2.5 points on GPT-6-astra (57.1% vs
54.6%), 7.0 points on Claude Opus 5.5 (61.9% vs 54.9%), and 7.6
points on Gemini 4 Carbon (57.1% vs 49.5%). The same DeepSeek
Harness (0.2.2rc2) that aids DeepSeek V4.1 Flash by +5.1 points
trails Freehand by 6.0 points on GPT-6-astra and 4.4 points on
Claude Opus 5.5 — the reversal reflects model capability, not a
weak harness implementation, per the paper (formal
capability-by-harness interaction tests in Appendix G).

**The fleet runs DeepSeek V4.1 Flash 1017 as its default — a cheap
model, not a frontier one — and this paper's own test puts Flash
on the crutch side of the line.** DeepSeek Harness beats Freehand
on Flash by 5.1 points on Terminal-Bench 4. So the honest question
isn't "is Freehand right" but "which side of the line does Flash
sit on, and would the escalation tiers benefit from a
Freehand-style lane while Flash keeps its scaffolding?" That is
testable, and it is the experiment to design if this gets picked
up — see §6.

## 5. Yellowstone relevance — the challenge, honestly

**Yellowstone has been adding scaffolding; Freehand says strip
it.** Leader modes, delegation rules, monitor instructions, prompt
files, beads, checklists — the fleet's whole direction is more
structure deciding more on the model's behalf. Freehand claims
that for frontier models, that structure is a cage, and the
harness that decides least wins on score, cost, and speed at once.
The fleet should not dismiss that claim because it is
inconvenient, and should not adopt it because it is elegant. The
paper's own reversal is the reason to test rather than to argue:
the claim is conditional on model capability, and the fleet's
default model is on the side where the claim does not hold.

**Pi is the fleet's harness, and it is named.** Pi is already the
lightest audited harness, and Freehand still beats it in every
setting in the paper — by 6.0 points on Terminal-Bench 4 Astra,
for example. Note it honestly rather than burying it. Two
mitigations worth recording alongside it: first, Pi's lightness
is already most of the way toward Freehand's direction, so the
remaining gap is the file-tool rules and threshold compaction,
not a whole architecture; second, Freehand's own implementation
is adapted from pi (repo README), so the lineage is not
adversarial — the paper is arguing Pi should go further in the
direction Pi already points.

**The meter is a different answer to termination lag.** The
decision-models thread's approach is an observer / decision model
watching for the end from outside (stage one prompt-based
observer steering delivered, stage two shadow-testing in triage;
termination lag burns a median 35–60% extra tokens after a task
is done). Freehand's third component is a meter the model can
see: context size, tokens, cost, and elapsed time after every
turn. That is an alternative — instead of watching for the end
from outside, give the model its own budget and let it stop
itself. It is cheaper than a second model, and it fails
differently: an observer can stop a lane that won't stop itself;
a meter only helps a model that will. The fleet could test both
on the same tasks and compare, rather than choosing by argument.

**It connects to the Leader Tools and Delegation discussion
already on file.** That space (slug `leader-tools-and-delegation`)
explores removing leaders' hands-on tools so they must delegate
to workers. Freehand is the same instinct pushed further —
remove the harness's decisions, not just the leader's tools.
Record the status honestly: leader-tools removal is under
exploration only, no order to the fleet yet; Tom has tried it
before and it is not as simple as it sounds. Freehand does not
change that status — it adds a reason to test the instinct at
the harness level, where the paper's evidence actually lives,
rather than at the leader level, where the evidence is still
anecdotal.

**One caution from the fleet's own research file, in tension with
Freehand's minimalism.** The DeepSeek super-agent finding: the
model invoked the subagent tool 0 times across 5 runs — models
won't delegate on a soft instruction. "Let the model decide" only
works if the model actually decides well; the super-agent result
suggests delegation needs a hard boundary (the Router has no
execution tools), which is tension with Freehand's minimalism
worth recording. Freehand's answer to that tension is the lever
principle (§1): handing back a decision works only if the model
also receives the lever for it. A Freehand-style lane that
removes delegation rules without giving the model a reason and a
mechanism to delegate is not Freehand — it is the super-agent
experiment again.

## 6. The experiment to design, if this gets picked up

Not a proposal, and not approved — a design sketch, so the
question stays testable instead of becoming an argument:

- **Two lanes, same tasks, same model tier first.** A
  Freehand-style lane (a ~200-word runtime prompt, one bash tool
  with model-set timeouts, transcript-as-file memory, a meter
  after every turn, no prescribed workflow, no file-tool rules,
  no threshold compaction) against the current Yellowstone lane,
  on the same fleet coding tasks, with score, cost, and time
  measured the way the paper measures them — and with the
  fleet's own tasks, not Terminal-Bench, as the arbiter.
- **Then split by tier, because the paper says the answer
  depends on it.** Run the same comparison on Flash (default)
  and on the escalation tiers (GPT-6.2 Sol, Gemini 4 Neon).
  The paper predicts Flash keeps its scaffolding and the
  escalation tiers benefit from stripping it. If Flash also
  benefits, the paper's line is in the wrong place for the
  fleet's workload, and that is a finding in itself.
- **Measure what the paper does not measure for the fleet.**
  Terminal-Bench tasks end with an automatic verifier; fleet
  tasks end with a human judgement, a bead, and a handover. The
  experiment needs a "did the lane actually finish, and did
  anyone have to clean up after it" metric, not just a score.
- **Safety first, because Freehand has no sandbox.** The repo is
  explicit: commands run as you, with your files, network,
  credentials, and environment variables, and nothing asks
  first. Any Freehand-style lane in the fleet runs inside the
  fleet's existing sandboxing, not outside it — the harness
  decisions are what get stripped, not the boundaries.

## 7. What this does and does not support

- **Dec 1 preprint, self-reported, authors' own harness against
  first-party ones.** Microsoft Research authors benchmarked
  their own design against rivals. The code is public under MIT,
  which makes the claims checkable — but nobody outside the team
  has rerun them yet, as far as could be found at filing.
- **GitHub Copilot CLI, Microsoft's own agent, appears in the
  audit but not in the head-to-head results.** That omission is
  worth noting when weighing the paper's framing.
- **Benchmarks are not the fleet's codebase.** Every task here
  ends with an automatic verifier, and Freehand ran in isolated
  sandboxes with scoped credentials. Fleet work is open-ended,
  multi-lane, and judged by humans and by beads — the transfer
  from Terminal-Bench / OSWorld to that workload is unproven,
  which is exactly what §6 is for.
- **The 5.1-point / 49% / 17–62% figures are the paper's reported
  numbers**, on the authors' own setup, at unified list prices.
  The 49% is a mean across settings (30–74% range); the 17–62%
  is from a controlled side-by-side rerun, not the main table.
- **No action taken.** This note records the paper and its
  challenge. No mode file, prompt, lane launch, or model pin was
  changed; §5–§6 are analysis and a design sketch for a future
  decision, not a proposal.

## 8. Sources

- Paper: https://arxiv.org/abs/2612.02442
- Full text: https://arxiv.org/html/2612.02442
- Code: https://github.com/microsoft/FreeHand
- Companion notes: `sc2se-self-correction-self-evolution-20261203.md`,
  `race-rule-evolving-agentic-context-engineering-20261203.md`
- Leader Tools and Delegation space: slug
  `leader-tools-and-delegation` (discussion brief, not an order;
  Tom, Dec 1, 2026)
- DeepSeek super-agent note:
  `deepseek-superagent-parallel-coding-20261130.md` (subagent
  tool invoked 0 times across 5 runs)
- Decision-models thread: termination lag, median 35–60% extra
  tokens after a task is done; stage one observer steering
  delivered, stage two shadow-testing in triage
