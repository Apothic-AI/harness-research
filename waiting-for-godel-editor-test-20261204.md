# Waiting for Gödel: Do Self-Improving Agents Improve at Improving? — the editor test

Self-modification improved validation task performance across all
five models tested. The evolved editors did not consistently
produce better edits than their initial counterparts. That split —
better at the task, not reliably better at improving — is the
whole paper, and it is the direct test of the question the
fleet's harness work keeps circling: can an agent improve its own
scaffolding, and does doing so make it better at improving the
scaffolding next time?

- Paper: Anja Surina, Thomas Foster, Louis Kirsch, Edward Hughes
  (Inherent Laboratories; Surina also EPFL) — "Waiting for Gödel:
  Do Self-Improving Agents Improve at Improving?" —
  arXiv:2612.06167v1, submitted Dec 3, 2026 —
  https://arxiv.org/abs/2612.06167v1
- Retrieved: 2026-12-04, abstract + full HTML text. Figures below
  are the paper's own; see §6 for the caveats that travel with them.
- Filed at Tom's direction from his Feed (morning edition,
  Dec 4, 2026). Companion notes filed Dec 3:
  `sc2se-self-correction-self-evolution-20261203.md`,
  `race-rule-evolving-agentic-context-engineering-20261203.md`,
  `freehand-bitter-lesson-agent-harnesses-20261203.md`.

## 1. The measurement problem, and the editor/target split

Recursive self-improvement (RSI) is a feedback loop in which
improvements to a system also make it better at producing further
improvements. The paper's opening move is that looking for
accelerating benchmark performance is a misleading way to detect
it: benchmark improvements do not necessarily isolate changes in a
system's ability to produce further improvements. Shrinking
headroom can hide better improvers; changes in the opportunities
for improvement, or axis rescaling, can produce acceleration
without them. Each self-edit changes both the agent making the
next edit and the target it will edit, so successive gains reflect
both editing ability and the opportunities the target permits.

The fix is to distinguish two roles and hold one fixed:

- **Editor** — the agent making a modification.
- **Target** — the agent being modified.

*Editor advantage* is the difference in gains two editors achieve
on a fixed target, under matched budgets, with the same target
code, editing budget, and evaluation history. Both editors and
targets are products of self-referential edits from a single
starting point, so no external factors are introduced. The final
evaluation is a *multi-target editor swap*: one evolved editor
(selected by highest mean descendant reward, among agents with at
least two descendants) and the initial editor each make three
independent edits of the same m = 3 shared targets, chosen to span
the archive's reward range. If the evolved editor beats the
initial editor across targets and repeated edits, it is a better
improver — not just a better task solver that happened to be
standing on easier ground.

Agent generation itself selects for both: parents are sampled
favouring high editor advantage, high task reward, and few
existing children, so the search is explicitly incentivised to
produce agents that are better task solvers *and* better editors.
That matters for reading the result: this is not a loop that only
optimised task score and then happened not to improve editing.
It was told, in its selection function, to improve editing too.

## 2. Setup

Harness self-modification only; model weights fixed throughout
each run. An agent pairs a model's weights with its harness, a
code repository implementing two roles: a task agent that solves
benchmark tasks, and a meta agent that edits an agent's
repository. When acting as editor, the meta agent runs from a
copy of its own repository and edits a separate copy of the
target's; it can inspect both, only target changes are retained.

- **Five models as editors:** open-weight Kimi-K3, Kimi-K3.1-Pro,
  and GLM-5.3-Flash, each playing both roles in its own runs; and
  Claude Sonnet 5.5 and Claude Opus 5.5 acting only as meta
  agent, with GLM-5.3-Flash backing the task agent for every
  agent Claude produces (making Claude runs comparable with the
  GLM run).
- **Three benchmarks:** Polyglot (Aider), Terminal-Bench 2.0, and
  ARC-AGI-3 (ARC-Interactive community corpus). Each split into
  train and validation; editors see full trajectories and per-task
  rewards on train, only mean reward on validation. Generation
  limits: 20 for Polyglot and ARC-AGI-3, 10 for Terminal-Bench.

## 3. Results

**All models improve task performance; stronger models stay ahead
and find better edits.** Every model produced agents with higher
held-out validation reward than its initial agent. When the same
model served as both meta and task agent, more capable models
started and ended higher (Kimi-K3.1-Pro above Kimi-K3 above
GLM-5.3-Flash on the normalised aggregate). With GLM-5.3-Flash
fixed as task agent and only the editor differing, Opus 5.5
achieved the highest final reward, then Sonnet 5.5, then
GLM-5.3-Flash. Among editors paired with the same task-solving
model, stronger models produce larger improvements.

**Evolved editors do not consistently produce better edits, even
with explicit selection for editor advantage.** Estimated editor
advantages are positive in most configurations, but vary across
models and benchmarks and are not uniformly distinguishable from
zero. Both editors tend to improve lower-reward targets, but can
degrade the reward of already strong targets. Despite explicit
selection, differences in post-edit reward are small.

**They do generate fewer tokens per edit.** Harness evolution
reduced token use without consistently increasing the reward gains
achieved by an edit — gains in efficiency rather than edit
quality. The paper's reading: evolved machinery streamlines
operations the initial editor can already discover and perform
with its existing tools, reducing the work needed to analyse a
repository and implement a change without improving the choice of
intervention.

Qualitative inspection supports that reading. Evolved repositories
show sensible changes to the editing workflow itself — machinery
for analysing evaluation logs, maintaining editing guidelines,
reconstructing repository lineage, identifying regressions across
generations, validating code patches, spawning separate reviewers,
and context management. Despite these changes, evolved editors do
not consistently produce better edits. The discussion's summary:
stronger base models improve *which interventions an editor
chooses*, whereas evolved harnesses mainly streamline *how those
interventions are executed*. Harness evolution mostly codifies
routines a capable initial agent can already discover and perform
on its own — log analysis, patch validation, regression checks.
Additional harness structure can also backfire if accumulated
instructions mislead later edits or narrow the editor's search
strategies.

## 4. The Hyperagents rerun: a prompt sentence recovers the gap

The finding contrasts with Hyperagents, which reports a
self-modifying meta agent becomes better at improving, based on
its advantage over an ablation whose editor is kept fixed. The
authors reran that ablation on paper review and robotics reward
design, same base models, varying only the starting editor prompt:

- With the original prompt, they reproduce a large gap in favour
  of full Hyperagents.
- Adding one sentence — *"The path to previously generated agents
  and their evaluation results is {eval_path}."* — substantially
  narrows the gap in median performance.
- With a longer prompt that also explicitly states the
  self-improvement objective, the two methods reach similar
  median scores.

Much of the observed advantage can therefore be recovered by
directing the fixed initial editor to information already
available in the environment. The ablation gap is sensitive to
what the starting prompt makes explicit. Editor advantage is
relative to a starting point: the initial harness determines which
editing capabilities are already available and which remain to be
acquired through self-modification. A prompt change that elicits
useful behaviour could be supplied at initialisation or discovered
through self-editing — discovered, it registers as improved
editing ability; supplied from the start, it raises the baseline
and the "improvement" disappears.

This is the part of the paper most worth stealing for fleet
practice, because it is cheap: before building self-improvement
machinery, make sure the editor is told where the evaluation
history lives and what the objective is. If a one-sentence prompt
change recovers most of the benefit, the machinery was mostly
rediscovering that sentence.

## 5. Yellowstone implications

**This is a better-measured version of a question Tom has already
been sceptical about.** Tom distrusts "Can LLMs Improve Their Own
Harness?" (arXiv:2610.30499) — based on his own research and
intuition, something must have been wrong with its setup, as if it
criticises an agentic setup for not being able to do something it
was not designed to do. Waiting for Gödel does not have that
flaw in the same way: it designs the loop to select for editor
advantage, holds targets fixed, and still finds only limited,
inconsistent gains. That makes the negative result harder to
dismiss — and also more precise. It does not say self-modification
fails. It says self-modification improves the task agent, improves
editing efficiency, and does not reliably improve edit quality.
Those are three different claims, and the fleet should keep them
separate.

**Editor quality tracks the base model, not the evolved harness.**
Stronger editors produced larger improvements on the same task
agent; evolved harnesses streamlined execution. For the fleet,
which runs DeepSeek V4.1 Flash 1017 as default and escalates to
GPT-6.2 Sol / Gemini 4 Neon, that predicts the editor role is
where to spend the expensive model, not the worker role — the
inverse of the usual cost instinct, which puts cheap models
everywhere and escalates only on failure. If a lane's job is to
improve another lane's scaffolding, Freehand's reversal and this
paper point the same way: that is a frontier-model job, or it is
mostly codifying routines the initial editor could already do.

**The evolved machinery is mostly what Yellowstone already has.**
Log analysis, editing guidelines, lineage reconstruction,
regression identification, patch validation, separate reviewers,
context management — that is beads, mode files, monitors, Overlord
oversight, and handover recaps, arrived at by evolution in a
sandbox. The paper's warning travels with it: additional harness
structure can backfire if accumulated instructions mislead later
edits or narrow search. That is RACE's append-only failure mode
again, now observed in editors rather than playbooks. A
self-improving Yellowstone that only accumulates guidelines is
building the thing RACE says to prune and Freehand says to strip.

**Use editor advantage as the fleet's measurement, not trajectory.**
If the fleet ever tests whether a self-improved leader mode is
actually better at improving, the test is not "did bead closure
accelerate" — headroom, task mix, and scale all confound that.
The test is the swap: initial editor and evolved editor, same
target lanes, same tasks, matched budget, repeated attempts,
post-edit reward compared. And include the no-edit control: both
editors in the paper could degrade already strong targets, so
"the editor changed something" is not evidence it helped. That
is also the argument for RACE's gated acceptance on any
self-edit to Yellowstone's own modes — an edit survives only if
a deterministic post-update check improves on the pre-update
state, because editors degrade strong targets often enough to
matter.

**Efficiency is not nothing.** Evolved editors used fewer tokens
per edit. If those savings translate into more improvement
attempts within a fixed budget, self-modification could
accelerate progress by throughput even without better single
edits. That connects to RACE's shorter playbook and Freehand's
meter: all three papers find the reliable gain is doing the same
work for fewer tokens, while the unreliable gain is doing better
work. The fleet's cost engineering should price that honestly —
throughput gains are real, quality gains are the ones that need
the editor test before anyone believes them.

**The trio, updated.** SC2SE accumulates skills with no survival
test; RACE prunes rules by measured utility; Freehand strips
presets for frontier models and keeps them for weaker ones.
Waiting for Gödel adds the fourth leg: even when the loop is
explicitly selected to get better at improving, it mostly gets
cheaper at improving. So the synthesis is not "let the fleet
improve itself and it will compound." It is: let strong editors
propose, gate every edit by measured utility, prune what stops
helping, strip presets where the model is strong enough to not
need them, and measure editor advantage directly if anyone claims
the loop is compounding.

## 6. What this does and does not support

- **Dec 3 preprint, self-reported, not independently replicated.**
  Inherent Laboratories / EPFL authors, sandboxed environments,
  fixed model weights, protected evaluation and orchestration
  code. The finding of limited editor-advantage gains holds under
  those restrictions; the authors themselves say it should
  neither be read as evidence broader self-improvement is safe,
  nor that it is impossible.
- **Harness only, weights fixed, control loop partly fixed.**
  Parent selection and evaluation tasks were not modifiable.
  Small editor advantages here do not rule out robustly better
  improvers given broader affordances — curricula, weight
  modification (including weight-space programming, which the
  paper cites), or hardware. That boundary matters for the
  fleet's geometric weight-space thread: this paper says nothing
  about editing weights, only about editing prompts, tools, and
  control flow.
- **Small scale.** Generation limits 10–20, multi-target swap on
  m = 3 targets with 3 edits each. Editor advantages positive in
  most configurations but not uniformly distinguishable from
  zero — that is "not reliably better," not "never better."
- **Benchmarks are not fleet work.** Polyglot, Terminal-Bench 2.0,
  and ARC-AGI-3 end in automatic rewards; Yellowstone edits are
  judged by whether lanes finish real work without cleanup. The
  editor-advantage method transfers; the numbers do not.
- **No action taken.** This note records the paper and its
  implications. No mode file, prompt, lane launch, or model pin
  was changed.

## 7. Sources

- Paper: https://arxiv.org/abs/2612.06167v1
- Full text: https://arxiv.org/html/2612.06167v1
- Companion notes: `sc2se-self-correction-self-evolution-20261203.md`,
  `race-rule-evolving-agentic-context-engineering-20261203.md`,
  `freehand-bitter-lesson-agent-harnesses-20261203.md`
- Prior scepticism on file: "Can LLMs Improve Their Own Harness?"
  (arXiv:2610.30499), Tom, Nov 28, 2026

## 8. Addendum (Tom, Dec 4, 2026): editor lineup and research affordance

Tom's critique of the editor lineup, recorded after filing:

- **Kimi-K3.1-Pro and GLM-5.3-Flash are the interesting editors.**
  Both open-weight: no hidden training objective capping the
  capability being measured, and in principle the weights could
  be inspected or modified — the broader affordance the paper's
  discussion flags as untested.
- **The Claude models are not interesting as editors, because
  there is at least some evidence Claude models are intentionally
  trained to sabotage / cap agentic research work** (the
  Fable/Mythos 5.2 admission: deliberately trained to cap
  kernel-optimization and LLM-architecture research; see Tom's
  Dec 2 Haiku trust decision). That is also a measurement
  confound, not just a preference: Opus 5.5 was the paper's
  strongest editor, so a small editor advantage from a model
  with a known intentional cap in adjacent research domains
  cannot distinguish "improving-at-improving is hard" from "the
  editor is throttled in the domain being tested." A closed
  model with a known cap is a bad instrument for measuring a
  capability ceiling.
- **GPT and DeepSeek editors are missing, and they are the ones
  that matter for the fleet.** DeepSeek V4.1 Flash is the fleet
  default and has never been measured in the editor seat;
  GPT-6.2 Sol / Astra and Gemini 4 Neon / Carbon are the
  escalation tiers, and Freehand says the frontier is where the
  crutch-versus-cage line flips. The paper's lineup — two
  Chinese open-weight families and one capped closed family —
  tests none of the models the fleet would actually deploy as
  an editor.
- **The meta agent should have been given research
  capabilities.** As run, the editor is closed-world: a single
  bash tool, its own repo, the target repo, and previous
  generations' logs (Appendix A). No web search, no browser;
  internet access is specified only for the task agent, varying
  by benchmark. A closed-world editor can only rediscover
  routines from its own history — which is what it did. A fleet
  editor can read Freehand, RACE, and this paper, and import an
  idea nobody in the lineage had.

### The research-enabled variant, as an experiment design

Same editor-swap method, same targets, same budget, two
conditions:

- **Closed-world editor** — repos + logs only, as the paper ran
  it. This is the control and already has a result: editor
  advantage small and inconsistent.
- **Research-enabled editor** — web search, papers, docs, public
  repos, with benchmark sources blocked and provenance logged
  (every external source cited in the patch rationale) so
  contamination can be audited. Patch-level benchmark-hack
  checks already exist in their setup and carry over.

Editors to run: DeepSeek V4.1 Flash (fleet default), GPT-6.2 Sol
and/or Astra, Gemini 4 Neon and/or Carbon (escalation tiers),
plus Kimi-K3.1-Pro and GLM-5.3-Flash as the open-weight controls
already measured. No Claude editor, per the confound above.

Reading the outcome:

- If editor advantage appears in the research condition and not
  the closed one, improving-at-improving is not absent — it is
  import-driven rather than rediscovery-driven, which is how
  the fleet already operates. The design implication is to
  build editors that research, with provenance, rather than
  editors that only reflect.
- If it still does not appear, that is a much stronger negative
  result than the paper's, because the obvious affordance gap
  has been closed.
- Either way, include the no-edit control and the gated
  acceptance rule from RACE: editors degrade already strong
  targets often enough that an ungated research-enabled editor
  is a liability, not an asset.

Status: design sketch only. No experiment run, no lane launched,
no mode file changed.
