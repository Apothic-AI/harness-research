# OpenRig vs Yellowstone: a productised control plane vs a bespoke fleet OS

Both are the same idea at different layers: a persistent population of
coding agents, coordinated by named roles, surviving restarts, with a
human who only decides what matters. OpenRig is further ahead as
reusable infrastructure. Yellowstone is further ahead as operations —
cost routing, true hibernation, oversight discipline, and a
reproducible fleet config. This note records the Dec 2, 2026
comparison and the borrow candidates it produced. No feature below
has been selected or approved for Yellowstone implementation yet; all
borrow ideas are candidates, not decisions.

- Comparison: run Dec 2, 2026, by two comparison agents in the "Find
  YouTube video about agentic system" chat, at Tom's direction.
  Tom's question: "determine what features we can copy from these
  projects for Yellowstone."
- OpenRig repo: https://github.com/mvschwarz/openrig — "A harness
  wraps a model. A rig wraps your harnesses." Apache-2.0.
- OpenRig site: https://openrig.dev/
- Yellowstone: internal monorepo `Apothic-AI/yellowstone` on vici
  (herdr + pi git-subrepo monorepo); not a public product.
- Retrieved / re-checked: 2026-12-03. Repo figures below are the
  Dec 3 re-check; comparison judgements are the Dec 2 agents', from
  memory + goal files alone — the Yellowstone repo lives on vici, not
  in this workspace, so absences are marked as absence-of-evidence,
  not proven absences.

## 1. At a glance

|  | OpenRig | Yellowstone |
|---|---|---|
| What it is | Harness-for-harnesses: daemon, `rig` CLI, TUI, MCP server. Turns ordinary Claude Code / Codex / Pi sessions in tmux into named, addressable teams | Internal fleet OS: herdr + pi, `home/` is a literal `$HOME` mirror, `src/` are git subrepos, `skills/skills.tsv` is the skills source of truth |
| Agent runtimes | Claude Code, Codex, Pi per seat, each with its own model/effort | Pi is primary; Factory Droid lane also in fleet; models centrally pinned/routed |
| Scale claimed | "A few hundred coding agents"; Sep 30 roster: 109 defined, 41 running, 13 working on one Mac mini | At least 25 lanes sleeping under the old keeper on Dec 1, plus active lanes across Yellowstone, Groovelip, Pleroma, Popper, etc. No verified total — don't quote one |
| Unit of organisation | Seat → pod → rig → fleet, plus project → mission → slice → proof | Lane (leader / worker / droid) in a Herdr space; work tracked as beads; code work defaults to herdr worktrees |
| Licence / maturity | Apache-2.0, public. Dec 3 re-check: 9,032 stars, 787 forks, 77 releases, 6,238 commits, created 2026-04-01; README pins v0.7.27 (comparison said v0.7.26) | Internal to Tom, no public release |
| Install | Node 22/24, tmux, macOS or Linux (WSL2 on Windows), Claude Code or Codex signed in; `rig setup` may install Herdr unless `--no-herdr` | Herdr 0.9.5 on vici, pi agents across workspaces |

## 2. Where OpenRig is ahead

**Persistence / memory — its strongest area.** A seat is not a
session — the seat keeps its name, role, and what it learned, and the
next session sits down in it. Managed compaction with a restore map,
`rig handover` with a recap from the outgoing agent, snapshots /
restore, and a `LEARNED.md` per seat.

Yellowstone's persistence is via pi session files plus prompt / mode /
skill files in the repo — no managed-compaction / restore-map /
handover protocol evidenced. That is a genuine gap, and a known cost
driver (termination lag: median 35–60% extra tokens burned after a
task is done).

**Context distribution.** OpenRig has explicit context packs,
token-counted context profiles, skills loadouts, and refocus —
bringing a running agent back to its current goal after compaction
or ~300k tokens. Yellowstone distributes context via delegation
briefs, skills, and beads, with no token accounting per pack or
automatic refocus threshold evidenced.

**Coordination.** OpenRig has a daemon-backed, SQLite-canonical
queue — one owner per item, states pending / in-progress / done /
blocked / failed, and hot-potato closure: you can't mark an item done
without saying why. Handoff closes yours and opens the next seat's
in one step.

Yellowstone's delegation is leader → worker via lanes + beads, with
bizzy monitors to wake the leader when a lane settles — but that is
the fleet's weakest documented link: leaders were observed Nov 29
not setting monitors, and the instruction was missing from leader
mode entirely.

**Monitoring.** OpenRig has an orchestration pod watching for
idle / blocked agents, and an oversight-team pod with detectors for
premature-park, process-drift, off-task, and token-burn, plus an
intervention ladder: ping → refocus → human escalation.

Yellowstone's Overlord is operational oversight only, plus an hourly
check — with a known flaw admitted Dec 1: idle leader + idle workers
+ open beads reads as "resting", Check 7 misses it and Check 6
presumes idle means finished. Fix #182.d is in progress (and bead
swarm-bh5z, Dec 3, now tracks the stall-detection flaw itself).

## 3. Where Yellowstone is ahead

1. **True hibernation (rez).** Stop the process entirely and rebuild
   the lane from its persisted session file, ~13.5 MB per sleeping
   lane, prompts queued, wake on cron / message / manual. OpenRig
   has no equivalent — idle seats stay resident in tmux and restore
   from snapshots.
2. **Cost-engineered model routing.** Fleet default DeepSeek V4.1
   Flash 1017 via Subrouter, Gemini 4 Neon escalation-only, Haiku
   5.5 pinned for Droid, `pi-model-fallback` extension, orbelis
   pinned Dec 2, never redqueen, no smart tokens. Measured −89% $/h
   after the GPT-6.2 Sol → DeepSeek switch. OpenRig delegates cost
   entirely to the underlying subscriptions.
3. **Reproducible fleet-as-code.** Git-subrepo monorepo, literal
   `$HOME` mirror, `.gitrepo` pins, `skills.tsv` as source of truth,
   worktree-by-default — the entire fleet config is versioned and
   restorable. OpenRig's RigBundles share teams; Yellowstone versions
   the whole operating environment.
4. **Oversight separation and operator discipline.** Overlord as
   oversight-only, hourly check that verifies blockers against
   evidence, "tell the agent it already has full authority", leader-
   does-not-implement rule — stronger human-factors doctrine than
   OpenRig's, even though Yellowstone's stall *detection* is
   currently weaker.
5. **Multi-harness, multi-purpose fleet.** Pi + Droid lanes, project
   fleets under one operator, plus cron / hook automation — OpenRig
   is optimised for coding rigs, and its Pi support is explicitly
   unverified (the v0.7.27 skill includes OMP attachment guidance,
   but "complete setup from OMP has not been verified").

## 4. Ideas Yellowstone could borrow

In cheapest-first order, as the comparison put it:

1. **Seats with `LEARNED.md` + restore maps / managed
   compaction.** Cheapest version is a `LEARNED.md` per lane + a
   handover recap on session replacement, before any daemon work.
2. **A canonical queue with hot-potato closure.** No "done" without
   a reason and a next owner. Direct fix for the idle-leader +
   open-bead blind spot.
3. **Oversight detectors as a skill.** Premature-park,
   process-drift, off-task, token-burn, plus ping → refocus → human
   escalation. Concrete form of fix #182.d.
4. **Work tree: project → mission → slice → proof.** With proof
   judgements (a passing test alone doesn't accept a requirement; a
   judgement records who accepted it, on what evidence, at what
   commit).
5. **Context packs + token-counted profiles + refocus threshold.**
   Pairs naturally with the deterministic prompt watcher.

Bottom line from the comparison: don't adopt OpenRig wholesale —
Yellowstone's cost routing and rez are genuinely ahead, and its stack
is pi-first. The highest-value borrows are the cheap, file-level
ones: per-seat `LEARNED.md` + handover recaps, a queue with enforced
closure reasons, the oversight detectors as a skill, and the
project → mission → slice → proof layout.

## 5. What this does and does not support

- **Comparison, not a measurement.** No side-by-side benchmark was
  run; judgements are from repo / docs reading and from Yellowstone
  memory + goal files. OpenRig's scale figures (109 defined, 41
  running) are its own roster snapshot, not an independent count.
- **Yellowstone gaps are absence-of-evidence.** The comparison agent
  could not verify Yellowstone's total lane count, current provider
  pin, or whether any daemon-backed queue exists, because the repo
  lives on vici. Those are marked as not evidenced, not proven
  absences.
- **Permissions are broad by default in OpenRig.** Its own kernel
  gets broader permissions than a project team by default (Codex:
  full access, no approval prompts; Claude Code: file tools, web
  fetches, and operational commands including reads under `$HOME`
  run without asking). Any borrow should carry Yellowstone's
  operator-discipline with it, not OpenRig's defaults.
- **No action taken.** This note records the comparison and its
  candidates. No mode file, prompt, lane launch, or model pin was
  changed; §4 is analysis for a future decision, not a proposal.

## 6. Sources

- OpenRig repo: https://github.com/mvschwarz/openrig
- OpenRig site: https://openrig.dev/
- Comparison agents, Dec 2, 2026, in the "Find YouTube video about
  agentic system" chat (chat_id 7d5759a1-0597-4ad1-a962-27cb3ba7e66a)
- Companion note: `bot-hq-vs-nod-20261202.md`
