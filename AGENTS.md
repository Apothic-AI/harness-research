# Harness Research space

`~/AGENTS.md` is the invariant core and applies here in full. What is in this file is true for
**every** lane in this directory — the space leader and every worker that leader spawns. Anything
that belongs to one role is not here: it lives in `.pi/modes/`, which is cwd-scoped, and a lane
receives only the definition it was launched with.

| Lane | Launch | Gets |
|---|---|---|
| leader | `PI_MODE=leader PI_PROFILE=leader PI_MODE_CONFIRM_PROJECT=1 pil` | the fleet `leader` contract **composed with** `.pi/modes/leader.json` |
| worker | `PI_MODE=worker PI_PROFILE=worker PI_MODE_CONFIRM_PROJECT=1 pil` | the fleet `worker` contract **composed with** `.pi/modes/worker.json` |

A file in `.pi/modes/` whose key matches a fleet mode and whose `promptStrategy` is `append`
**composes** with it: the fleet text first, then the space text, resolved as one definition. A
`replace` shadows deliberately, which is the wrong tool here — it drops the fleet contract the lane
is supposed to keep. The project half is used only once confirmed, so the confirmation flag is part
of the launch, not an option.

## The corpus

This space holds the harness and agent-architecture research corpus: **30 items** moved here from
Yellowstone's `research/`, unchanged. It includes
`meta-evolution-stack-seshat-harness-zero-mce.md`, `recursive-collective-intelligence-hubs.md`,
`transharness-transferable-harness-evolution.md`, `transharness-fleet-adoption-plan.md`,
`unblock-page-ask-design.md`, `ft97-factory-droid-fleet-port-plan.md`, and the evidence
directories `fate86-evidence`, `model-cards`, `relayfast-evidence`,
`subrouter-usage-48h-evidence`, `herdr-workspace-grouping` and `model-switch-reasoning-traces`.
The corpus is the point of this repository: it stays committable, and it is not reorganised or
pruned without the operator.

**Destination change, operator-directed:** future harness research notes are written **here**, not in
Yellowstone `research/`. The two corpora are now separate, and this is the harness one.

## Research, not shipped changes

This space produces research and evidence; it never ships harness changes. A finding that implies a
fleet change leaves as a bead or a note to the owning space. Research lanes that edit the harness are
the failure this space exists to avoid.

## What a research artefact carries

What a research artefact must carry: the measurement, the date it was taken, and the instrument that
produced it. A claim without all three is a hypothesis and must be labelled one.

## One corpus, one home

A note aimed at this space is not also written into Yellowstone `research/`. The corpora are
separate now; duplicating a note is how they drift apart and how a reader trusts a stale copy.

## No reader UI here

This space does not build a viewer, a site or a browser, and does not coordinate with that space. The
Muse space of the same name is the reading hub for these documents.

## Degraded start

The space half of a lane's prompt comes from `.pi/modes/`, and it opens with one of these two
sentences:

> You are the harness-research leader of this space — the lane that owns the corpus, routes research
> rather than doing it, and answers for the space's beads.

> You are a worker in the harness research space — spawned by `harness-research-leader` for one
> research job.

If your prompt lacks the sentence for your role, the space half was dropped and you are running on
the **native** prompt with no role contract at all — read this file and the relevant
`.pi/modes/<role>.json` directly before doing anything, and tell the lane that spawned you the
composition is missing. The footer is not evidence: it still reads `profile: leader` when the
composition was dropped.
