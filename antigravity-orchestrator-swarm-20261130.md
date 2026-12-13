# Antigravity Orchestrator and /swarm: managed switching and the collision problem

Google's shipped answer to two problems the fleet has already met on the
ground: running several agents over one repository without their edits
colliding, and changing model mid-task without letting the agent decide for
itself. It is a vendor interview, not a measurement — read it as an
architecture statement and a set of claims, not as results.

- Source: Lindsay Schneider, "How autonomous agents are reshaping software
  engineering" — interview with Varun Mohan, Antigravity lead, Google
  DeepMind. Google blog, 30 Nov 2026 —
  https://blog.google/innovation-and-ai/technology/developers-tools/google-antigravity-varun-mohan/
- Retrieved: 2026-12-01, full text. Every figure below is Google's own claim
  from this interview; no method, harness configuration or eval artefact is
  published alongside it.
- Companion: `deepseek-superagent-parallel-coding-20261130.md` (the DeepSeek
  Router/Worker prototype, its 8-bug parallel test, and the measured merge
  loss). The two should be read as a pair: that note is what parallel
  execution costs when the merge gate is missing, this one is what a
  commercial vendor ships in its place.
- Update 2026-12-03: the official `/swarm` docs and the Gemini 4 Carbon
  launch blog are now live, and they confirm the interview claims and add
  the mechanics — coordinator / worker / verifier / monitor roles,
  zero-token idle, the shared board, per-role model pinning, and the
  Orchestrator four-stage loop with its re-planning triggers. See §9.

## 1. What shipped

Antigravity rolled out Gemini 4 Neon, Hydrogen and Carbon alongside three
agentic features — Orchestrator, `/swarm` and Remote Agents — across the
desktop app, CLI and IDE extensions. The model roles are fixed editorial
choices, not a menu:

- **Neon** — the everyday workhorse across broad codebases.
- **Carbon** — the heaviest reasoning and verification.
- **Hydrogen** — fast execution, with four adjustable thinking levels.

## 2. Orchestrator: switching inside the harness, not by the agent

Orchestrator dynamically switches between Carbon and Hydrogen **inside a single
task**. Carbon maps the architecture and builds a plan, then hands off to
Hydrogen to write code, update packages and run tests; Carbon steps back in if
Hydrogen hits unexpected friction. The interview calls it bidirectional
re-planning.

The contrast Google draws is against static "model router" tools that "guess
task difficulty on turn one and lock the whole session into a single model".
Their argument is that complexity shifts mid-flight as new dependencies
surface — which is the same reason a single pinned model is a poor fit for a
long agent turn.

Claimed result: on Terminal-Bench 4.0, Orchestrator reaches **near-Carbon
success rates while finishing 19% faster and using 24% less quota**. No
per-task, per-model or confidence detail is given, and "near-Carbon" leaves the
size of the gap unstated. Treat it as a direction, not a number.

## 3. `/swarm`: isolation plus verifiers

When a task outgrows one session — a migration spanning dozens of files —
`/swarm` coordinates a team of parallel agents **in isolated workspaces so
edits never collide**, and pairs them with **verifier agents that run tests and
challenge diffs**. Carbon can lead architecture and verification while faster
models take routine edits in parallel.

This is the same decomposition as DeepSeek's Router/Worker, with two
differences that matter: workspace isolation is part of the product rather than
something the user constructs, and a verification role exists as a first-class
participant rather than as a test that either passes or does not.

The interface is explicitly a reaction to a request. Five weeks of internal
testing on multi-package migrations and cross-subsystem root-cause
investigations shaped it, and "engineers made it clear they didn't want an
opaque black box" — hence the built-in Swarm UI: a live message board, an agent
roster, and an interactive trajectory graph, so any agent can be inspected and
steered at any point. The interview also says the same feedback drove
Orchestrator's bidirectional re-planning and Hydrogen's thinking-level controls.

## 4. Remote Agents and the Plugin Marketplace

Remote Agents run independently in cloud VMs: start a refactor or feature
build, leave the laptop, check progress asynchronously from a mobile or desktop
browser, and return to passed tests and a pull request awaiting review. The
Plugin Marketplace pulls context across 50+ developer tools, cloud services and
MCP servers.

Google also reports that more than 100,000 Googlers build with Antigravity and
Gemini 4 daily across production repositories, and calls that the proving
ground that shaped the features. Unverifiable, but the only claim in the piece
that speaks to scale rather than to a benchmark.

## 5. Design for verifiability

The section worth keeping verbatim in spirit: *an agent is only as reliable as
the feedback loops you give it to verify its own work*. Concretely named:

- fast, deterministic tests;
- clean compiler and lint signals;
- isolated test environments;
- clear repository context — reusable skills and living specs.

If the test suite takes 45 minutes or local environments are brittle, the agent
cannot self-correct. The interview's summary — "good software engineering
hygiene turns out to be an enormous multiplier for agents" — is the same claim
the fleet's own rule ("green means the task's own check") makes from the other
direction.

And the caveat that should travel with every benchmark number in this corpus:
traditional coding benchmarks are clean, self-contained and unambiguous — one
isolated bug, a pre-written test. Real production engineering has implicit
contracts outside the diff, cross-service dependencies, performance trade-offs
at scale, and requirements you have to notice are underspecified.

## 6. What this does and does not support

- **Vendor interview, no instrument.** No eval code, no harness configuration,
  no per-task results. The 19% / 24% figures sit in a Google blog post and are
  not comparable to numbers measured elsewhere in this corpus.
- **"Near-Carbon success" is unfalsifiable as stated.** It does not say whether
  the difference is 1 point or 10 on Terminal-Bench 4.0, nor on which subset.
- **Internal evidence is unquantified.** "Five weeks", "100,000 Googlers" and
  "engineers made it clear" are organisational facts, useful as signals about
  what a large vendor prioritised, not as measurements.
- **The architectural claims are checkable against the DeepSeek prototype** and
  hold up: isolation by workspace, a verifier role, and an inspectable
  trajectory are all defensible design responses to failure modes that have
  been measured elsewhere.

## 7. Harness relevance

- **`/swarm` is the commercial answer to the collision problem measured in the
  companion note.** DeepSeek's 8-bug test lost 4 of 8 fixes because workers
  edited shared files and were merged by file copy in completion order — last
  writer won, and one overwritten fix passed a green suite. Google's response
  is not a better merge algorithm: it is *isolated workspaces so edits never
  collide*, plus verifier agents that run tests and challenge diffs. That is
  the fleet's worktree-first rule with a second agent standing at the rebase
  gate. It also confirms the failure was not a DeepSeek quirk; a vendor with
  production users arrived at the same constraint.
- **Orchestrator is the managed form of the thing the fleet removed.** On
  1 Dec 2026 the fleet removed model and reasoning-effort switch allowances
  from all prompts, including self-switching, after the Overlord switched
  itself to Claude; the standing rule is that an agent may not switch, and the
  operator performs switches himself (Yellowstone `2d72d5d94`). Google's design
  is the version that survives that objection: the switch is made by the
  harness under rules, not by the agent under judgement — the model does not
  choose, cannot refuse, and does not know it is on rails. The two positions
  are compatible: what the fleet banned was agent discretion, not mid-task
  routing.
- **If the fleet ever allows switching, it should look like the managed kind.**
  From this design the conditions are legible: a fixed, pinned model set; switch
  points defined by harness-observed state (test failure, repeated tool error,
  plan handoff) rather than by the agent's sense of difficulty; every switch
  logged with the signal that triggered it; and no path by which a lane can
  select a provider or cost tier. Anything looser is the free-will version the
  fleet already decided against.
- **The fleet's current pinning is the static router Google criticises.** Lanes
  are launched with a model and a reasoning level and keep them — precisely the
  "guess on turn one, lock the session" pattern. That is the right conservative
  choice after the Dec 1 decision, but it should be recorded as a known
  trade-off, not as an optimal design: the cost shows up when a task's
  complexity ramps mid-run and the lane has only the model it started with.
- **The Swarm UI validates our own observability rule.** Engineers rejected the
  opaque black box and the product shipped a message board, roster and
  trajectory graph. The fleet's equivalent rule — never conclude a lane is fine
  from a status field, read the footer, an artefact or the run — is the same
  lesson arrived at from an outage rather than a survey.
- **Verifiability is the adoptable part, and it is free.** Fast deterministic
  tests, clean lint/compiler signals and isolated environments are repository
  properties, not product features, and they multiply every agent that touches
  the repo. That argument is worth having ready whenever the fleet argues about
  repo hygiene.
- **No action taken.** This note records an interview and its claims. No mode
  file, prompt, lane launch or model pin was changed; the switching paragraph
  above is analysis for a future decision, not a proposal.

## 8. Update 2026-12-03 — the docs are live, and the mechanics check out

Retrieved 2026-12-03, full text of both pages below. This update
confirms §2–§3 rather than revising them, and adds the parts the
interview only sketched.

- `/swarm` docs: https://antigravity.google/docs/swarm
- Carbon launch blog: https://antigravity.google/blog/gemini-4-carbon-in-google-antigravity
  (published 2026-11-10; `/swarm` in preview, Carbon for Google AI Ultra
  subscribers, in the App, CLI, and IDE extensions)

### 8.1 `/swarm`, as documented

When you run `/swarm <task>`, your current conversation becomes the
swarm's **coordinator**, and it:

1. Splits the task into pieces that don't collide (one worker per file
   or package), naming each worker (`@parser`, `@api-tests`, `@docs`)
   or a numbered group (`@fix-1` through `@fix-4`) for a pool of
   similar workers.
2. Gives each worker a **public brief** — what it owns, what it must
   not touch, and what "done" looks like — posted to the board so
   every member can see who is doing what. Each worker starts with a
   clean context in its own conversation.
3. Adds a **`@verifier`, usually one for every two to four workers.**
   It reads the diffs, runs the tests, and reports problems to the
   worker that wrote the code, which then fixes them.
4. Runs everything on a **shared message board** with `@name`,
   `@group`, or `@all` mentions. Workers don't message each other
   privately, so the whole team conversation stays in one place, in
   order.
5. Parks idle members at **zero token cost.** A worker with nothing
   to do, or a coordinator waiting for reports, goes to sleep on the
   board without using tokens, and wakes automatically when another
   member mentions it.

The coordinator also adds a **`@monitor`** worker. It stays asleep
while the swarm is making progress, and posts only if every member
has gone quiet before the work is done, to call on whoever can get it
moving again. The coordinator doesn't do the technical work itself —
it hands out tasks, judges what comes back, and reports to you.

**Models and workspaces, as documented:** workers run on the same
model as your conversation by default; you can ask for a different
model for one worker or all of them (e.g. "run the verifier on a
different model than the workers"), and a waiting worker can be moved
to another model later while keeping its conversation. Workers share
your workspace by default; when several edit or build at the same
time, the coordinator can give each one its own working copy of your
repository. Removing a worker deletes its working copy, so the
coordinator has the worker land its changes first.

**Member states:** Active (running a turn), Waiting (asleep, using no
tokens until mentioned), Killed (removed, can't be revived — the
coordinator adds a new worker instead). If a member runs out of quota
it pauses instead of retrying: you see the quota error once, and it
stays paused until a new post, a model switch, or a message from you.

**Swarm UI:** Board (live feed, with sender, recipients, number, and
time per post), Members (coordinator, then workers grouped Active /
Standing by, retired workers collapsible), and Graph (who mentioned
whom, arrows weighted by post count, with replay controls). Open it
from the coordinator's reply, or in the CLI with `/swarm board` /
`Alt+S`.

**When to use it, per the docs:** `/swarm` works best when the pieces
of a task can proceed independently. The docs give a ladder — use
subagents for a focused side task, `/boost` when the problem is hard
rather than broad (race conditions, algorithms, tricky refactors,
challenged and re-verified over rounds), `/swarm` when the task is
broad and divides cleanly, and `/teamwork` for multi-milestone,
hours-to-days projects with a scoping interview, a dedicated project
directory, and milestone audit gates (Sentinel, Project Orchestrator,
Critic / Challenger / Auditor / Success Auditor).

**One independent field report, not a benchmark:** Luis Aviles ran a
full-stack upgrade (Angular 21, Express, Firebase) with six agents
on Gemini 4 Neon, split across separate git worktrees, and reports
"in about 12 minutes, they updated more than 40 files and got 31
tests passing with zero merge conflicts" —
https://luixaviles.com/posts/parallel-full-stack-upgrades-swarm-antigravity-cli/
Treat it as an anecdote that the file-ownership + worktree mechanism
works in practice, not as a measured result.

### 8.2 Orchestrator, as documented — the four-stage loop and its triggers

Orchestrator launched 12 Nov 2026 with Carbon and Argon, and
Orchestrator (Neon) was added 18 Nov 2026. Three profiles, all pairing
a frontier planner/reviewer with Gemini 4 Hydrogen as executor:

- Orchestrator (Carbon) — Ultra only.
- Orchestrator (Neon) — Pro and Ultra.
- Orchestrator (Argon) — Pro and Ultra.

Hydrogen is a high-speed coding model adapted from Carbon, with a
1,048,576-token context window. The docs are explicit about what
Orchestrator is not: "Orchestrator isn't a router that classifies
your prompt upfront and sends the whole request to a single model."
Both models hand control back and forth within the same task, in a
single agent conversation.

The four stages, from the docs:

1. **The planner plans (read-only).** Each prompt starts with a
   read-only planning phase: the planner explores the codebase,
   resolves ambiguities, and writes an implementation plan
   **including re-planning triggers.** If the message needs no edits,
   the planner answers directly.
2. **Hydrogen does the work.** It applies file edits, writes code,
   runs builds and tests, and checks results against the plan.
3. **Control returns on unexpected friction.** The planner steps back
   in to inspect state, repair the plan, and return execution to
   Hydrogen.
4. **The planner reviews progress.** On longer tasks, or whenever you
   send a message while Hydrogen is working, Hydrogen reports
   progress to the planner, which checks completed steps against the
   plan and wraps up, continues, or updates the plan.

The re-planning triggers the docs name, as examples of friction:

- a verification check fails **twice** (one failure is Hydrogen's to
  fix; two means the plan may be wrong);
- an interface behaves unexpectedly;
- a design choice the plan didn't settle (the planner decides rather
  than letting the executor improvise);
- you send a message while Hydrogen is working.

That trigger list is the concrete, stealable part for the fleet —
see §8.3. The 19% faster / 24% less quota claim from §2 is unchanged
and still unaccompanied by method; nothing in the docs adds per-task
detail to it.

### 8.3 What this update adds to the fleet take in §7

- **The monitor rule is now precise, and it is better than
  Overlord's.** Antigravity's `@monitor` fires only when *every*
  member has gone quiet *before the work is done*. It does not fire
  on a single lane looking idle. That is the stall rule the fleet
  should be using: idle + open work = stalled, idle alone = resting.
  (Cf. the Overlord Check 6/7 flaw and bead swarm-bh5z, Dec 3.)
- **Zero-token idle is event-driven, not polled.** Waiting members
  wake on `@mention`, not on a timer. That is the rez/hibernation
  idea with a cheaper wake condition — a lane shouldn't burn tokens
  just to be "standing by", and it shouldn't need a periodic wake to
  check whether anything changed.
- **The verifier ratio is now a number: 1 per 2–4 workers.** The
  fleet has verifiers in places but not as a fixed ratio; if a
  swarm-style fan-out is ever adopted, that ratio is a defensible
  starting point.
- **The Orchestrator trigger list is adoptable as-is.** "Verification
  fails twice" is a cleaner escalation rule than "agent feels stuck":
  one failure belongs to the executor, two belongs to the plan.
  Combined with the §7 conditions (fixed pinned model set, switch
  points defined by harness-observed state, every switch logged with
  its trigger, no path for a lane to select a provider or cost tier),
  it is now a complete spec for managed switching, not just a
  direction.
- **The tool ladder is worth copying as a decision rule.** Subagent
  for a focused side task; `/boost`-style challenge loop for a hard,
  tightly-coupled problem; swarm for a broad task that splits
  cleanly; teamwork-style milestone gates for a multi-day migration.
  The fleet has all four shapes in practice but no explicit rule for
  choosing between them — the choice is currently made by whoever
  briefs the lane.
- **Quota is the cost nobody quotes.** Even with zero-token idle,
  Google warns in the Carbon blog that "parallel multi-agent systems
  consume quota much faster than a standard chat". Any fleet
  swarm-style fan-out needs a quota budget in the brief, not just a
  worker count.
- **No action taken by this update.** Same standing as §7: this
  records docs and claims. No mode file, prompt, lane launch, or
  model pin was changed.

## 9. Sources

- Interview: https://blog.google/innovation-and-ai/technology/developers-tools/google-antigravity-varun-mohan/
- `/swarm` docs: https://antigravity.google/docs/swarm
- Carbon + `/swarm` launch blog: https://antigravity.google/blog/gemini-4-carbon-in-google-antigravity
- Orchestrator docs, via: https://ahmetbalaman.com/en/blog/what-is-antigravity-orchestrator-carbon-hydrogen-en/ and https://www.eesel.ai/blog/google-antigravity-orchestrator
- Field report (Aviles, full-stack upgrade): https://luixaviles.com/posts/parallel-full-stack-upgrades-swarm-antigravity-cli/
- Companion note: `deepseek-superagent-parallel-coding-20261130.md`
- DeepSeek prototype (behind the companion note):
  https://github.com/deepseek-ai/dsh-superagent-prototype