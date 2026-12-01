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

## 8. Sources

- Interview: https://blog.google/innovation-and-ai/technology/developers-tools/google-antigravity-varun-mohan/
- Companion note: `deepseek-superagent-parallel-coding-20261130.md`
- DeepSeek prototype (behind the companion note):
  https://github.com/deepseek-ai/dsh-superagent-prototype