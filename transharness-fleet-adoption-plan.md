# TransHarness for the Yellowstone fleet — adoption plan

Checked 2026-11-28. **Planning only — no code, no configuration, no commits.** Everything below is
either read off this tree, read off the two papers, or explicitly marked as unverified at the end.

Sources actually consulted: `arXiv:2611.33757v1` (html and abstract page; v1 submitted Wed 25 Nov
2026 by Tianze Xia, who is the corresponding author — the HTML lists Zimo Wang first), and
`arXiv:2610.30499v2` ("Can LLMs Improve Their Own Harness? A Controlled Study on ARC-AGI-3",
abstract page), plus this tree: `AGENTS.md`, all nineteen `src/**/DECISIONS.md`, the twelve
`src/pi-extensions/*` package manifests, the two `src/herdr-plugins/*`, `src/skills/fleet-skills`,
`home/.pi/agent/modes/*.json`, `test/run.sh`, `test/run-tests.sh`, `research/ft97-factory-droid-fleet-port-plan.md`,
the pi extension event reference at
`/home/bitnom/.local/lib/pi-apothic-7102ddee7/node_modules/@earendil-works/pi-coding-agent/docs/extensions.md`,
`~/.agents/skills/behold-roster/SKILL.md`, and one measurement pass over
`~/.pi/agent/sessions`. Not consulted: any live lane run, any paid inference, and the Amazon
paper's body (abstract only).

**Standing caveat, applies to every TransHarness gain quoted below.** The paper's headline numbers
carry paired 95% intervals that cross zero: DeepSWE v1.1 gain `[-2.4, 8.8]`, Terminal-Bench 2.1 gain
`[-1.1, 12.4]`, N=3 runs per configuration, across-run SD 1.0 point. Only the ablation gaps
(72.6 / 65.5 / 67.3 against 76.4) are large enough to read as anything but directional, and they are
single-configuration numbers with no interval published. Nothing in this plan should be justified by
"TransHarness gains 5.6 points"; it is justified by the paper's *method* — a policy that separates
its trigger from its guidance, a replay filter on that trigger, and recovery and regression counted
as two numbers — and by the fleet's own defects, which are visible in this tree without the paper.

---

## 1. Verdict

**Worth doing, narrowly.** Adopt three things and refuse three things.

Adopt:

1. **The policy as the unit of harness change** — one addressable artifact coupling an *observable
   trigger* to *diagnostic guidance*, separate from the code that fires it.
2. **Replay as the merge gate** — a trigger is not merged until its activation has been counted on
   executions that did not produce it, with the paper's two rejections (near-indiscriminate
   activation, and activation that singles out successful executions more often than failed ones).
3. **Paired recovery/regression per component** — "executions that now succeed" and "executions that
   used to succeed and now fail", counted separately, with the paper's regression budget
   `q < ((1-p0)/p0)·r` used as an explicit gate rather than an aspiration.

Refuse:

1. **Any automated evolution loop.** No component in this tree should author, select and deploy its
   own interventions unattended. The paper does not do this either — it freezes the harness before
   target evaluation and puts an independent reviewer between author and merge — but a fleet of
   autonomous lanes is exactly the setting where the missing piece (an independent selector) is
   hardest to keep independent, because the selector is another lane running the same model on the
   same corpus.
2. **Policies that are only prose.** Under this plan a policy that has no machine trigger is not a
   policy; it is a skill sentence or a mode line, and the fleet already has ~16 KB of that in
   `home/.pi/agent/modes/leader.json`. The paper's "no learned triggers" ablation is the formal
   version of this refusal: delivering the same guidance at the first eligible event instead of a
   learned trigger scored 72.6 against 76.4, with recovery essentially unchanged (12.7 versus
   13.0) — the loss is almost entirely in disrupted successes, which is what untriggered prompt text
   does to a lane.
3. **A 100-task evolution set.** There is no such set here and no way to build one honestly (see §4).
   Building a benchmark-shaped corpus to evolve against would import the paper's problem — benchmark
   overfitting — into a fleet whose real distribution is the operator's actual work.

The one thing I would adopt that is not in the paper's method list: **the reviewer field in the
decisions ledger**. The paper's authoring review is what separated 76.4 from 67.3 (fourteen
unreviewed interventions), and the fleet's decisions template has no place to record who reviewed a
policy or what they checked. That is the cheapest single change and it is available today.

---

## 2. Policy format for fleet components

### 2.1 Where it lives

One file per policy, in the component that fires it:

```
src/pi-extensions/<component>/policies/<slug>.md
src/herdr-plugins/<component>/policies/<slug>.md
test/policies/<slug>.md          # for policies attached to test/run.sh gates
```

with a single `policies/INDEX.md` per component listing slug, status, interface and the current
replay counts, so a lane can read the set without opening every file. The extension loads the
markdown files it owns; the index is generated from them, never hand-maintained (the fleet has been
bitten by narrating a count instead of computing it — `test/run.sh` carries a long comment about
"7 gates", "8", "9" and "10" in one session, and answers it by computing `gates_run` from the
traversal).

Rationale for markdown-with-a-key-block rather than JSON: a policy's payload is prose guidance, and
prose in JSON files in this tree is already a known hurt (`scripts/json-edit.js` exists because
hand-editing JSON is error-prone). The key block is machine-readable; the guidance is not, and should
not be.

### 2.2 The artifact

```
# POLICY: <slug>
component: src/pi-extensions/pi-fleet-hooks
status: proposed | active | retired
mechanism: prompt | rewrite | block        # how it can intervene
interface: tool_execution_end | tool_call | agent_settled | session_compact | diff
trigger:
  all: [ ... conditions over the observable context ... ]
  none: [ ... suppressions ... ]
  cap: 1                                    # activations per run
guidance: |
  <the question, the evidence to consult, the obligation class — never the edit>
source:
  failed: <project/session-file>#<turn>
  succeeded: <project/session-file>#<turn>
  task: bead:<id> | issue:<n> | lane:<name>
replay:
  cohort: <named rule, see §3>
  N: 0   n_minus: 0   n_plus: 0   n_pm: 0
paired_outcome:
  base: <policy-set-version>   executions: 0   N01: 0   N10: 0
reviewer: <lane that did not author it>
review:
  diagnosis_supported: unresolved
  source_independent: unresolved
  evidence_grounded: unresolved
```

`review` mirrors the paper's three semantic verdicts exactly (supported diagnosis, independence from
the source solution, guidance grounded in failed checks or explicit requirements), because those are
the three ways a policy authored from one incident fails when it reaches another.

### 2.3 What a trigger can actually observe in a pi/herdr lane

Verified against the pi extension reference (`docs/extensions.md`, Events section) and this tree:

| Observable | Source | Reality check |
|---|---|---|
| tool name + input, mutable | `tool_call` (`event.input` is mutable in place) | already used by `pi-fleet-hooks/src/nonblock.ts` to rewrite `jobs attach` → `jobs output` |
| tool result, exit code, stderr, every finalized call | `tool_result`, `tool_execution_end` | `tool_execution_end` fires for blocked/aborted calls too, so it is the honest hook for counting |
| turn structure, end of run | `turn_start`, `turn_end`, `agent_end`, `agent_settled` | `agent_end` is not final idle; `agent_settled` is (doc is explicit about this) |
| compaction events | `session_before_compact`, `session_compact`, `session_compact_failed` | available; count sessions carry 29 compaction entries in the sample measured below |
| context pressure | `ctx.getContextUsage()`, `~/.overlord/tools/lane-fields <lane> ctx-used ctx-max ctx`, `behold roster --lane <lane> --json` → `fields.P-11.observed.context_percent` | measured field, not inferred |
| model/thinking changes | `model_select`, `thinking_level_select` | relevant because a policy applied under a different model is a different policy |
| verifier commands and their exit status | `tool_execution_start`/`end` on `bash` with a pattern list | the pattern list already exists as `DEFAULT_VERIFIER_PATTERNS` in `pi-fleet-hooks/src/verified-pass-steering.ts` and already includes `test/run.sh` and `run-tests.sh` |
| conversation shape (repeated edit loops) | session JSONL: `tool_execution_*`, message entries | needs a counter over the session log, not a new store |
| pane death, pane status | herdr plugin surface | **unverified** — I did not confirm which state names herdr reports; see §9 |
| other lanes' state | `behold roster`, `rooms_read` | read-only, and a policy may not *act* on another lane without a message |

What a trigger cannot observe, and must not pretend to: whether a patch is correct (there is no oracle
in the loop), whether a failure was the agent's fault or infrastructure (the paper adjudicates this
by hand — "infrastructure-only interruptions are replaced under the same rule across methods" — and
the fleet has no such adjudication), and the intent behind an edit. `pi-fleet-hooks/src/verified-pass-steering.ts`
already states this discipline in its own header: "The paper's oracle is retrospective, so nothing
here claims to know which patch was correct. What a Pi extension CAN observe is narrower and honest."

### 2.4 What "diagnostic guidance, not a prescribed fix" means for a lane told to fix its own work

The fleet's lanes are already instructed to finish their own work, so a policy that says "finish your
work" adds nothing and a policy that says "change the cache key to include the tenant" supplies an
answer that belongs to one incident. Between those two, TransHarness's guidance names **a class of
evidence to consult and a decision to re-open**, and leaves the correction to the agent.

The write-test I would apply at review, and it is mechanical enough to be cheap:

> Delete every noun, path and identifier that comes from the source task. If the guidance still reads
> as an instruction, it is diagnostic. If it becomes vacuous ("be careful", "verify your work"), it
> was never a diagnosis. If it becomes wrong, the source solution was inside the guidance.

The paper's own rejected example is the same test applied to a real candidate: guidance that "treated
existing repository behavior as binding whenever the instruction was ambiguous" was rejected because
it prescribed an implementation at a point where the available evidence supported only further
verification.

### 2.5 Three worked policies

**(a) `pv-verifier-pass` — `src/pi-extensions/pi-fleet-hooks`, rewriting an existing hook.**

The shipped `verified-pass-steering.ts` is already trigger-shaped: it watches `tool_execution_end`,
matches the command against `DEFAULT_VERIFIER_PATTERNS`, and fires when an edit tool has run since
the pass. Its payload, however, is a fixed instruction to keep going — which is the "prescribed
correction" variant the paper measured at 65.5 with recovery 8.8 and regression 16.5, against 76.4 /
13.0 / 9.7 for evidence-based reassessment (no interval published; treat the size of the gap as
directional, not as a prediction).

```
trigger:
  all:
    - tool_result.exit_code == 0
    - tool_result.command matches DEFAULT_VERIFIER_PATTERNS
    - count(edit|write|multi_edit since that result, same run) >= 1
  cap: 1
guidance: |
  A verifier passed and you have edited source since. Before you continue, state which
  requirement that verifier was supposed to prove and which assertion names it. If the command
  you ran is not the gate for this change — test/run.sh for the repo, `npm test` for a
  component under src/pi-extensions — say which gate you have not run.
```

The evidence names are the requirement, the assertion, and the gate. No file, no diff, no fix.

**(b) `gc-unverified-completion` — `src/pi-extensions/pi-goal`.**

`goal_complete` is a hard, observable, *labelled* event, which makes it the best contrast source in
the fleet: a run that claimed complete and then had to be reopened is a failure with an exact turn
index, and a run that claimed complete and stood is its pair.

```
trigger:
  all:
    - tool used == goal_complete
    - no command matching verifier patterns in the trailing 12 tool calls of this run
    - at least one todo still in_progress
  cap: 1
guidance: |
  You are about to claim completion. Name the artifact that proves it — a path, a commit sha, a
  test count — and the command that produced it. If the proof is another lane's report rather
  than a file you can read, that is `reported`, not `verified`.
```

The obligation ("name the artifact") comes from the fleet's own invariant, not from the source
incident: `~/AGENTS.md` already says a lane's report is `reported` and only a file, commit, test count
or live read makes it `verified`. The policy converts a prose rule the model must remember into a
question asked at the exact moment it is tempted to skip it.

**(c) `gw-unwired-control` — `test/`, attached to an existing gate.**

`test/run.sh` already contains `gate_wiring`, which fails the run if a `test/verify-*.sh` is not
invoked by a wrapper, on the principle that "a control that no wrapper runs is a file, not a check."
The policy is the diagnostic attached to that mechanical failure, for the lane that has to repair it.

```
interface: diff          # fires when a run's diff adds test/verify-*.sh
trigger:
  all:
    - diff adds a path matching test/verify-*.sh
    - the same diff does not touch test/run.sh or test/run-tests.sh
  cap: 1
guidance: |
  A control that no wrapper runs is a file, not a check. Find the traversal that would invoke
  this script and quote the line; if no traversal exists, the script is not a gate and must not
  be reported as one until it is wired.
```

### 2.6 The delta to the Decisions practice — stated exactly

The fleet's rule (`AGENTS.md`, "Decisions — record why each harness edit was made") already asks each
component to keep a `DECISIONS.md` whose entry records problem, change, why this approach, what it was
rejected against, what it was tested against, and what breaks if reverted. That template already
contains most of what this plan needs: **"Tested: what it was tested against, and what happened"** is
a replay record in prose.

The delta is four fields and one rule, not a second system:

| Add | Why the existing template cannot carry it |
|---|---|
| `Policy:` path or `none — not policy-shaped` | forces the author to say whether the change is a trigger+guidance policy or a plain fix; today every change looks the same |
| `Replay:` N, n−, n+, n±, cohort name | "what it was tested against" is prose and cannot be compared run to run |
| `Paired outcome:` base version, executions, N01, N10 | the fleet has no field where a recovery and a regression can both be written down |
| `Reviewer:` | the template has no independent reviewer, and the paper's largest single gap (76.4 versus 67.3 with fourteen unreviewed interventions) is a review gap |
| rule: a policy without a machine trigger is a skill sentence, not a policy | keeps the practice from absorbing advisory prose |

Nothing else changes: `DECISIONS.md` stays per component, stays append-only, stays a few lines per
entry, and stays the first thing a lane reads before changing that component. The policy files are
the *deployable* form of the decisions that are policy-shaped; every policy file must have a
corresponding decisions entry, and the entry is the one that says what breaks if it is reverted.

**Data reality, stated plainly.** All nineteen `src/**/DECISIONS.md` files are the untouched template
(17 lines, ~530–543 bytes each, every one still reading "none yet — entries are appended going
forward, not backfilled"), added in a single commit on 2026-11-28 titled "DECISIONS.md for every
component under src/". There is **no recorded decisions history in this tree today** — no problem, no
change, no rejected alternative, no test result, for any component. §5's ranking criterion "which
components have the most recorded DECISIONS history" therefore has no data behind it, and I rank on
other grounds.

---

## 3. Cross-task replay equivalent

The paper's filter is `G(n) = 1[n±/N < 0.9] · 1[n− ≥ n+]` over `N` trajectory pairs from *other*
source tasks — reject near-indiscriminate event-triggered activation, and reject triggers that fire
on successful executions more often than failed ones. Two properties matter: the cohort excludes the
motivating task, and the policy is frozen before it is evaluated on anything new.

The fleet's analogue, from most to least useful:

| Set | What it is | What it can prove | What it cannot prove |
|---|---|---|---|
| **The session archive** — `~/.pi/agent/sessions/<project>/*.jsonl`, 1165 files, 1.68 GB, median 360 KB per file | real lane runs with tool calls, results, exit codes, compaction, usage, model | activation counts (n−, n+, n±, N) over executions that did not produce the policy, at **zero new executions** — the same trick the paper uses for its measured Mini-SWE construction, which "uses replay and semantic review to screen policies for transfer, with zero new scored source runs" | anything about outcome: the archive has **no per-run success label**, so it cannot yield recovery or regression, only activation |
| **`test/run.sh` container suites** — 9 suites (smoke, install, idempotent, partial, mirror, failures, builder, resolvers, behold), 1323 lines in `test/run-tests.sh` | install/boot/idempotence/mirror coherence of the harness itself | that a policy's *mechanism* (a hook, a rewrite, a message) does not break the harness; per-check identity exists (`ok`/`bad` print a check name and `FAILED_NAMES` collects `"[suite] name"`) | nothing about agent behaviour: no model runs inside these suites, so they are not trajectories |
| **`test/run.sh gates`** — the host-side gates, run in one traversal that counts itself (`gates_run`, `gates_failed`) and fails if any `test/verify-*.sh` is unwired | subrepo/vendor/mirror/install-source coherence, with network and a real git | repo-level invariants a policy edit must not break | ditto — no lane, no model, no trigger |
| **Per-component test suites** — `npm test` per extension; measured test-file counts: pi-profile-switch 55, pi-goal 33, bizzy 27, pi-cache-optimizer 23, pi-modes 17, pi-rooms 12, pi-fleet-hooks 11, apothic-todo 9, pi-persist 9, pi-parameter-tools 8, **behold 0, pi-pretty-tui 0** | unit/smoke coverage of one extension | that the hook still compiles and its covered paths behave; a policy in a component with 0 test files has no replay at all | selectivity: unit tests are not task executions |
| **`src/herdr-plugins/unblock`** — `test/` (JS) plus `e2e/` with 14 `.e2e.py` scope scenarios | the human-escalation path end to end | that an intervention which touches the ask/wake path still resolves asks and preserves secrets | transfer — one component's scenarios are one distribution |
| **`src/skills/fleet-skills/tests`** + `check_spawn_instructions.py` | skill text and spawn-instruction checks | that a skill-shaped change still validates | any behavioural claim at all |

So the honest replay configuration is **two-stage**: mechanism replay against the suites (cheap,
mechanical, already wired), then activation replay against the archive (cheap, but needs a parser and
a defined unit of execution). A policy that fails either does not merge; a policy that passes both is
*still* not proven to help, only not proven indiscriminate.

**What makes the archive independent of the incident that produced the policy**, in the order the
fleet can actually enforce it:

1. Exclude the motivating task's own sessions — same project directory *and* same bead/issue/lane id.
2. Exclude the whole project directory, not just the task. The paper excludes the task; the fleet
   should be stricter, because one project's conventions leak across its sessions far more than one
   benchmark task's conventions leak across a benchmark.
3. Select the cohort by a deterministic rule (hash of project directory name), so the cohort cannot be
   curated after seeing which policies survive. The paper's cohort construction has exactly this
   property: "a deterministic task-name split reserves approximately one quarter of tasks with only
   failed executions."
4. Include mixed-outcome sessions deliberately. If the cohort is all failures, `n+` is zero by
   construction and the second rejection `n− ≥ n+` becomes vacuous — the paper's cohort mixes
   "additional failed executions, and mixed-outcome executions from other source tasks" precisely to
   keep that half of the gate meaningful.

---

## 4. Independent evolution set equivalent

The paper: 100 tasks from the 731-task SWE-bench Pro release, three runs each = 300 trajectories,
repository identifiers disjoint from both target benchmarks, difficulty-ranked (mean historical
resolution 7.2%), with a coverage floor so no single owner dominates. Its purpose is to make "the
tasks you learned from" and "the tasks you are judged on" different distributions.

**The fleet has no equivalent and should not fake one.** What it has is 1165 session files across
project directories, of wildly varying size (median 360 KB, p90 2.3 MB, max 183.8 MB) and with no
outcome label. Proposing "100 tasks" here would mean inventing a benchmark, and the fleet's real
distribution is the operator's work, which is not a benchmark and must not become one.

What I would build instead, in descending order of confidence:

**Unit.** One lane-run of one task, keyed by `(project directory, bead/issue/lane id, session file)`.
This is the only unit the fleet can enumerate today without new instrumentation.

**Size.** Aim for **40 lane-runs from at least 8 project directories, with ≥3 runs on any task used
for a contrast**, and a reserved tail of ~10 tasks that only ever failed (mirroring the paper's
one-quarter failed-only reserve). The paper's own source-budget comparison is the argument for
insisting on size rather than convenience: a smaller source budget produced a *larger* regression loss,
17.1 versus 9.7 points, and the paper attributes the 100-task result to fewer disrupted successes
rather than more recoveries. A policy set evolved from three incidents will look like the small-budget
harness: equal recoveries, more regressions.

**What is plausibly there today.** The archive is dominated by `--tmp--` (83 sessions),
`Documents-Fleet` (68), `Documents-Assistant` (63), `.overlord` (53), `Gemini-Accounts` (47), `$HOME`
(37), `.pi` (33), `Code-sub2api` (28), `Code-yellowstone` (25, this tree), `Code-apothic-monorepo-workspace`
(17). That is ten directories with ≥16 sessions each — enough *names* for a project-level split, and
**not** enough to claim 40 labelled lane-runs until someone counts runs that ended in a verified
artifact. That count does not exist yet (see §6).

**How independence is enforced** — three mechanisms, all cheap:

1. **Pre-registration.** The reserved list (project directories + task ids) is committed before any
   policy is authored, with a date, and cited in each policy's `replay.cohort` field.
2. **Deterministic selection.** The list is produced by a rule (sort by a hash of the project
   directory name, take the first k), not by an agent choosing "representative" examples. An agent
   choosing its own held-out set is the failure mode this section exists to prevent.
3. **A source-independence check with teeth.** A policy whose guidance or trigger can only be
   *described* using identifiers from the reserved set is rejected on the spot, by the same reviewer
   who checks the three semantic verdicts. In the paper this is the `v_s` verdict and it is what
   rejected a candidate that "treated existing repository behavior as binding whenever the
   instruction was ambiguous."

**Power, stated honestly.** With 40 paired units and a binary outcome, the smallest difference you can
distinguish at 95% is on the order of ±15 points — worse than useless for confirming the paper's
±5-point effects, and adequate only to falsify gross harm. The paper's own 339 paired executions still
gave `[-2.4, 8.8]`. The fleet's set therefore answers one question only: *does this policy fire
mostly on failures and not on successes, across projects* — which is the replay gate, not the
evolution set. Calling 40 lane-runs an "evolution set" would be a lie; it is a **replay cohort with a
reserved tail**.

---

## 5. Which components first

Ranked by blast radius (what a wrong intervention costs), test coverage (what can catch it), and
whether the component has a *trigger surface* at all. The requested criterion "most recorded DECISIONS
history" is unavailable — see §2.6; all nineteen files are empty templates.

| # | Component | LOC / tests (measured) | Why here | Blast radius | Verdict |
|---|---|---|---|---|---|
| 1 | **`pi-fleet-hooks`** | 10 hook files, 2263 LOC, 11 test files | the component whose whole purpose is "make fleet rules structural instead of advisory"; two of its hooks (`nonblock`, `verified-pass-steering`) are already trigger+payload shaped, so the delta is the payload discipline and the replay record, not new machinery | bounded: one rewritten tool input, one blocking refusal, one steering message per run; everything is OFF by default behind `~/.pi/agent/*.json` or a `PI_*` env var, which is itself a policy-gating precedent worth reusing | **first** |
| 2 | **`pi-goal`** | 9392 LOC, 33 test files | `goal_complete` / `goal_blocked` / `goal_wait` are labelled, timestamped, per-run events — the only hard success/failure signal the fleet emits on purpose; a premature completion is a recovery-capable failure with an exact provenance | high (it is the completion contract) → policies must be `mechanism: prompt` only, never `block` | **second, advisory only** |
| 3 | **`test/run.sh` + `test/verify-*.sh`** (not an extension, but a component) | 9 container suites, ~22 `ok` / ~61 `check` / ~28 `bad` call sites, plus the gate traversal | the only place in the tree that already prints **per-check identity** (`ok`/`bad "name"`, `FAILED_NAMES+=("[suite] name")`), which is what makes paired recovery/regression computable at all; also where the fleet's own "a control that no wrapper runs is a file, not a check" rule lives | medium, and failures are cheap to see | **third — and first for measurement**, see §6 |
| 4 | **`pi-rooms`** | 3190 LOC, 12 test files | the fleet's intervention *channel* (a policy that needs mid-turn delivery goes through it), and its delivery states (`queued`/`delivered`, no ack) are already honest | medium: a wrong policy on a message path loses asks silently | fourth — as transport, not as a policy host |
| 5 | **`behold`** | 923 LOC, **0 test files** | read-only roster; the context field (`P-11`) is a real trigger input, but behold itself has no action surface | low | use as a *sensor*, do not host policies here |
| 6 | **`herdr-plugins/unblock`** | `test/` + 14 `e2e/*.e2e.py` | best end-to-end coverage of anything outside the extensions; but it is the human-escalation path, where a wrong intervention costs an operator ask | high | later, if at all |
| 7 | **`pi-cache-optimizer`** (31582 LOC, 23 test files), `pi-profile-switch` (8272 LOC, 55 test files), `bizzy` (5272 LOC, 27 test files), `pi-modes` (6010 LOC, 17), `pi-persist` (2132 LOC, 9), `apothic-todo` (2054 LOC, 9), `pi-parameter-tools` (2710 LOC, 8) | — | each has a real trigger (cache ratio drop, profile switch, background-task exit, compaction state); none has a failure corpus yet | varies | after 1–3 |
| 8 | **`pi-pretty-tui`** (6443 LOC, **0 test files**) | — | presentation; a wrong intervention is invisible and untestable | low | not a policy host |
| 9 | **`home/.pi/agent/modes/*.json`** — `leader.json` 14,266 B, `worker.json` 1,939 B | 0 tests, no trigger surface | this is where the fleet's advisory prose already lives, and it is *exactly* the paper's "guidance with no learned trigger" ablation (72.6 versus 76.4). Adding policies here is the one thing the paper's evidence argues against | high, and unbounded — a mode edit changes every lane | **last, and then only to carry pointers to policies** |

Note what is absent from this table: `src/skills/fleet-skills` (16 skills, plus `skills.tsv`,
`check_spawn_instructions.py` and a `tests/` directory). Skills are procedural memory for a *lane*,
not interventions in an *execution*. The one exception is a skill whose procedure is itself a
triggered reaction (`unblock`, `fleet-maintenance-pause`); those are better expressed as policies in
the component that owns the trigger, with the skill as the long-form explanation.

---

## 6. Measuring recovery vs regression per component

### 6.1 The pair the paper counts

For paired outcomes `N_ab` (base outcome `a`, evolved outcome `b`) over `N` runs of `n` tasks:
recovered `= 100·N01/(Nn)`, regressed `= 100·N10/(Nn)`, net gain `= (N01 − N10)/(Nn)`. Critically,
**all executions enter the counts, including those where no check fired** — so a policy cannot look
good by only being counted when it activates. The conditional rates `r = N01/(N01+N00)` and
`q = N10/(N10+N11)` give the budget `Δ > 0 ⇔ q < ((1-p0)/p0)·r`: the higher the base success rate, the
smaller the regression budget. For a fleet at high base success, this is the whole argument in one
inequality.

### 6.2 What the fleet already has

- **Per-check identity in the container suites.** `test/run-tests.sh` prints `ok "<name>"` /
  `fail "<name>"` and accumulates `FAILED_NAMES+=("[$CURRENT_SUITE] $1")`, and ends with
  `"%d passed, %d failed"`. That is a stable check id per assertion.
- **A self-counting gate traversal.** `test/run.sh gates` increments `gates_run` / `gates_failed`
  from the calls actually made and fails on `gate_wiring` if any `test/verify-*.sh` is unwired.
- **Per-message usage in every session.** Assistant message entries carry
  `usage`, `model`, `provider`, `durationMs`, `stopReason` — measured in a sample session: 20,367
  message entries, 5,699 `custom`, 200 `context_edit`, 29 `compaction`.
- **Context usage as a measured field** per lane (`P-11`), not inferred.

### 6.3 What it does not have, and would need per run

| Missing | Why it blocks the count |
|---|---|
| **A machine-readable run summary.** No `results.json` / `run-summary` is written anywhere in `test/` (measured). The suite prints; it does not record. Two runs cannot be joined without parsing stdout. | Without it there is no `N01`/`N10`, only a pass rate — which is the number the paper says is insufficient |
| **Run identity.** Nothing records the git sha + dirty flag with a run. | A "base" cannot be named, so a regression cannot be attributed |
| **An outcome label per lane-run.** Sessions carry no `success` field. | The fleet's behaviour-level recovery/regression — the thing a policy actually changes — is **currently unmeasurable**. Only proxy labels exist, and each is a choice: a commit landed; `test/run.sh` green; a bead closed; a lane's own `goal_complete` |
| **An activation record per policy.** Nothing logs which policies fired, at which turn, in which run. | Without it, a recovery cannot be attributed to a policy rather than to the model or the task |
| **Task ids on runs.** Sessions are keyed by project directory and timestamp, not by bead/issue. | Pairing two runs of the *same task* — which is what makes the contrast same-task rather than cross-task — has no key |

### 6.4 The minimum ledger that makes both numbers exist

One line per lane-run, appended to a durable store the fleet already trusts (a bead note or a file
next to the run, not a new service):

```
run: <project>/<session-file>
task: bead:<id> | issue:<n>
policy_set: <version>            # hash of the active policies/*.md
outcome: verified:<path|sha|test-count> | reported | abandoned
checks: {suite: {check_id: pass|fail}}      # for suite-backed components
activated: [<policy-slug>@<turn>, ...]
usage: {in, out, cache_read, cache_write}
gate_result: test/run.sh gates -> {gates_run, gates_failed}
```

Then per component:

- **Extensions** — execution = one test case id from the component's `npm test` (node/vitest ids are
  stable per file+name); base = the same suite at the parent commit; `N01` = failed at base, passes
  now; `N10` = passed at base, fails now. This is available today for eleven of twelve extensions and
  for none of `behold` / `pi-pretty-tui`, which have zero test files.
- **Suite-backed components** — execution = one check id from `[suite] name`; same join, requires the
  run summary above.
- **Behaviour-level (the one that matters for policies)** — execution = one lane-run of one task with
  the same `task:` key at two `policy_set:` versions; `N01`/`N10` from the `outcome` field. This is
  the number to report, and it is the number the fleet cannot produce today.

### 6.5 Reporting rule

Report the pair, never the rate: `recovered x / executions`, `regressed y / executions`, and the
budget check `q < ((1-p0)/p0)·r` with `p0` measured on the base policy set for the same tasks. A
policy that improves the pass rate while raising `N10` is refused even if the net is positive, because
the fleet's base success rate is high and the paper's inequality is tightest exactly there.

---

## 7. Token cost

The paper's evolution cost is 132.7M tokens — construction plus source validation, "with cached
inputs counted once", excluding shared archive collection and target evaluation — and it is the lowest
among the compared methods. The reason it is low is stated in the paper: "Fresh source executions
account for over 99% of the recorded evolution tokens for Meta-Harness and Self-Harness. TransHarness
instead replays archived trajectories", and its measured construction used 14 archived trajectory
pairs with "zero new scored source runs."

**Why the fleet's number is different, and mostly smaller.** Two of the paper's three cost terms do
not exist here: the archive is already collected (the fleet's "trajectories" are session logs it keeps
anyway), and the target evaluation is the work the fleet is doing regardless. What remains is reading:
authoring and reviewing pairs, and the runtime cost of the interventions themselves.

Measured basis for an estimate: in a 44-file random sample of the 1165 session files, median total
token usage per session is ~255k (p25 ~19k, p75 ~8.4M — the distribution is dominated by a handful of
very long sessions, max 183.8 MB on disk). So:

| Activity | Fleet estimate | Basis |
|---|---|---|
| Read 14 success/failure pairs (one pass, one lane, compacting to a table) | **~4–8M tokens** | 14 × ~255k median per session ≈ 3.6M, plus the author's/reviewer's own reasoning |
| Semantic review of 8–14 candidates (three verdicts each, no replay statistics shown) | **< 1M tokens** | candidates are pages, not transcripts |
| Activation replay over the archive (N ≈ 40 sessions) | **~2–10M tokens**, or ~0 if the replay is a script over JSONL | reading the sessions is the cost; a counting script is nearly free |
| **Total per evolution pass, replay-only** | **≈ 5–20M tokens** | roughly 4–15% of the paper's 132.7M |
| Validating by *fresh executions* instead | **≈ 30M+ per policy set**, and unbounded | 40 runs × 3 repeats × ~255k median = ~31M, and if the sampled runs land in the p75 tail (8.4M) it is instead ~1B. This is the paper's >99% term appearing here |

**What would make it expensive**, in order:

1. **Fresh executions instead of replay.** Exactly the paper's own split. The recommendation is
   therefore structural: replay for activation, and at most one fresh execution per policy, on a task
   that is *already in the ledger*, never a freshly constructed suite.
2. **Reading long sessions in one lane.** The fleet's own context rule applies — a lane that opens a
   2 MB session and reads it in pieces pays for the whole transcript repeatedly. Replay must run as a
   script that emits a compact table, not as an agent reading transcripts.
3. **Validating the same policy per project.** The reserved cohort is shared; re-running the replay
   per project multiplies the read cost by the project count for no new information.
4. **Model choice is not the cost driver here.** The fleet runs DeepSeek models, which are cheap in
   dollars; the constrained resource is tokens-in-context, not spend. A cheaper model does not make a
   20M-token pass free — it makes it affordable, which is a different claim.

---

## 8. Relation to the Amazon critique

The operator's critique of `arXiv:2610.30499` is that its harness revisions were **blind
replacements**: each model "revises the entire codebase twice", and the abstract states it plainly —
"No revision retains its parent." Reformulated as a defect: the study generates whole-harness
candidates, replaces the parent wholesale, and therefore has no mechanism by which anything that
worked survives except by luck of the rewrite.

The paper's own numbers support the reading, and add the second half of the diagnosis: two revisions
raise mean held-out RHAE by only 2.80 points with a 95% interval of `[-1.44, 7.35]`, and development
gains overstate held-out improvement. Then this line, which is the most important sentence in it for
this plan: a post hoc rule that selects among *existing snapshots* by development score raises the
held-out gain to 4.53 points `[0.81, 8.68]`, "separating the generation of revisions from the decision
to deploy them."

Three parts of this plan answer exactly that defect:

1. **A policy is additive and individually revertable; a harness rewrite is not.** A policy is one
   file with a trigger and a payload. Composition is a set, the parent is retained by construction,
   and reverting one policy does not require reproducing the parent's code from memory. The Amazon
   protocol's unit of change is the whole harness, so "retain what worked" is not expressible in it;
   here it is the default state.
2. **The deployment decision is separated from the generation, and that is the half the Amazon study
   found value in.** Authoring produces candidates; the replay gate and the independent reviewer
   decide. Nothing self-deploys. This is the same separation that turned `2.80 [-1.44, 7.35]` into
   `4.53 [0.81, 8.68]` in that study — selection among existing candidates, not better generation.
3. **Retention becomes measurable.** `N10` per policy is a count of "this used to work and now does
   not". Without that number "retains what worked" is an assertion; with it, it is a gate.

Where this plan is **still vulnerable to the same defect**, stated so it is not discovered later:

- **Modes are the fleet's blind replacement.** `home/.pi/agent/modes/leader.json` (14,266 bytes) is a
  single prompt blob that is overwritten wholesale, with no per-line provenance and no revert
  granularity. Any policy scheme that composes into a mode file reproduces the Amazon defect exactly.
  This is why §5 ranks modes last and why §2 keeps policies in files the component loads.
- **N=1 per task.** The fleet rarely runs the same task three times, so a single lucky lane-run can
  read as a recovery and a single unlucky one as a regression. The paper's 3-runs-per-task design is
  what makes its contrasts credible; the fleet's equivalent is the ledger's `task:` key plus a
  deliberate repeat policy for the reserved cohort.
- **The reviewer may not be independent.** In the paper an independent selector reviews without
  seeing replay statistics. In the fleet the reviewer is another lane, on the same model, often on the
  same corpus, and "independent" is a convention rather than an enforcement. There is no verification
  here for the reviewer's independence — I flag it rather than designing around it.
- **A policy can be incident-shaped and harmless.** The fleet's incidents are fleet-shaped (worktrees,
  rooms, goals, mirrors). A policy tuned to them will fire on fleet incidents and perhaps nothing else,
  which is not benchmark overfitting but is the same category of error with a smaller blast radius.
  §4's project-level exclusion is the only defence available.

---

## 9. Open questions and what would falsify the plan

**Open questions, in the order they would bite:**

1. **Does the fleet produce same-task success/failure pairs at all?** The paper's entire derivation
   needs two executions of *the same task* from the same base harness. The fleet has no `task:` key on
   runs, and repeats are rare. If a count over the coming weeks finds fewer than ~5 same-task pairs,
   there is nothing to contrast and the whole policy line should stop at §2.6's four template fields.
2. **Can an outcome label be made both cheap and trustworthy?** Every available label is either
   self-reported (a lane's `goal_complete`) or proxy (a commit, a green suite). A policy evaluated
   against self-reported outcomes is self-graded. Unresolved.
3. **Does a policy-set version reach a lane deterministically?** `pil` decides the profile from the tab
   or role and overrides `.pi/launch.env` (documented in this tree's `AGENTS.md`), so which policy set
   a lane loaded is a launch-time property that would need its own record. **Unverified.**
4. **Which events can a herdr plugin observe?** I confirmed herdr plugins exist and that `unblock`
   ships `hooks/` and `e2e/` scenarios, but not the pane state names available to a plugin trigger.
   **Unverified** — §2.3's pane row is a guess about capability, not a measurement.
5. **Is the archive replayable in practice?** 1165 files, 1.68 GB, 20k+ message entries in one large
   session alone. A replay script over that is a real piece of work, not an afternoon, and this plan
   did not build it.

**What would falsify this plan.**

- **The indiscriminate result.** If, on a first replay cohort, most candidate triggers fire on ≥90% of
  eligible executions (the paper's `n±/N < 0.9` rejection), then policy-shaped interventions add
  nothing over the prose the fleet already has, and the honest conclusion is: keep the `DECISIONS.md`
  extensions, drop the policy directory.
- **The prescription result.** If policies only change behaviour when the guidance prescribes a fix —
  i.e. diagnostic guidance yields no recoveries — the paper's central mechanism does not reproduce at
  fleet scale, and the correct adoption is the measurement parts (§3, §6) alone.
- **The measurement result.** If the run ledger cannot be made to carry a trustworthy outcome label,
  `N01`/`N10` do not exist, and every policy claim degrades to a pass rate — which the paper's own
  argument says is not evidence of improvement. Abandon the policies; keep the replay gate as a
  lint on triggers.
- **The regression result.** If the first three landed policies show `q ≥ ((1-p0)/p0)·r` on the
  reserved cohort, stop: at the fleet's base success rate there is little room to recover and a lot to
  lose, which is the paper's own conclusion for strong baselines.
- **The incident result.** If the same policy is proposed twice from two different incidents with
  different guidance, the guidance is incident-shaped rather than principled and should be rewritten
  toward the requirement/evidence class or refused.

**What I could not ground in this tree**, listed once so it is not read as measured: any recorded
`DECISIONS.md` entry (none exist); any per-lane-run outcome label or task id; any machine-readable test
run summary; any herdr plugin-trigger capability beyond the existence of `hooks/` and `e2e/`; any
policy-set-to-lane binding mechanism; the number of lane-runs in the archive that ended in a verified
artifact; and the Amazon paper beyond its abstract.