# FT-45: Lane hibernation — design

## Status

Design direction decided Nov 29, 2026 (Tom + Muse). Implementation remains deferred
(FT-45 bead swarm-c0l.9.32, P0, deferred by the operator — the deferral is about WHEN,
not whether). This document is the FT-45 deliverable: a written design and plan naming
the chosen mechanism, justifying it against the alternatives, and stating the rejected
ones and why. No integration work is authorized by this document.

## Problem

Every lane keeps its `pi` process resident for the lane's whole life, whether or not it
is doing anything. Measured 2026-11-09 (`~/.sysops/performance-analysis-2026-11-09.md`):
43 live `pi` processes held 7.3 GB RSS, each with a ~53 MB `node pi-profile` wrapper
alongside it (2.2 GB more), and 41 of those 43 lanes had not written a session byte in
over an hour — 6 of them for more than six hours, the oldest about 152 h. That idle
residency is a large part of the machine's ~21 GB anonymous working set and the reason
it swaps continuously, which in turn costs the few genuinely active lanes their page
cache.

Reaping idle lanes is off the table as a manual practice, and it is a poor fit anyway:
it throws away the ability to wake the lane where the work is. What we want is the
memory back without losing the lane.

Applies to leaders and workers alike. A lane can need to stick around for a long time
and still be idle for days.

## Chosen mechanism: stop the process, keep the session, resume on trigger

Hibernate a lane by stopping its `pi` (or Droid) process entirely, keeping the persisted
session on disk, and relaunching it from that session when a wake trigger fires. No
checkpointing of process state. The session file is the checkpoint — Pi already maintains
it, and the fleet already trusts the resume path.

Resume is `pil --session <id>` (the path lane-supervise already uses to resume leader
lanes, and restart-fleet uses to restart lanes). For Droid, the equivalent is resuming
the persisted Droid session. Starting a fresh process that loads the persisted
conversation gives a fresh pty, fresh sockets, and a fresh provider connection, with the
conversation state exactly as Pi itself wrote it.

This frees all of the lane's memory — the pi RSS and the wrapper — which is the whole
point. It is the one thing a stop-CPU mechanism cannot do.

### Why this, and not checkpoint/restore

CRIU and DMTCP would free the memory, but only by reimplementing a checkpoint that Pi
already maintains for free. They would be checkpointing the worst possible thing: a
Node/V8 process holding a herdr pty, unix sockets, live provider connections, and open
files. CRIU has a poor record with V8 and ptys and needs privileges to restore; DMTCP
relies on LD_PRELOAD and has its own launcher. On restore the provider sockets would be
stale and the pty would need reattaching, and the frozen state might be mid-turn (a
half-written tool call, a socket mid-message) — the race conditions the original FT-45
note warned about. The session-file approach only ever suspends an idle lane, so the
session file is in a clean, quiescent state, and there is no mid-turn state to corrupt.

### Why this, and not SIGSTOP / cgroup freezer

SIGSTOP/SIGCONT and the cgroup v2 freezer stop CPU but leave the pages resident. The
process is still in RAM. They do not free the memory that motivates the item. They are
not a substitute.

### Why this, and not manual reaping

Manual lane reaping is explicitly not the answer — it throws away the lane. Hibernation
keeps the lane (its session, its pane, its registration) and only reclaims the memory.

## The pane keeper (dummy harness, narrow form)

A second, rejected form of a "dummy harness" is recorded below. The accepted form is a
pane keeper: a genuinely tiny stub process that holds the lane's place in herdr while the
real harness is down. It does not load Pi extensions and does not intercept extension
events. It:

- Occupies the herdr pane, so the pane is not dead and herdr still sees the lane as
  registered.
- Maintains herdr status signals, reporting the lane as sleeping — not working, not
  gone.
- Runs a stripped-down simple TUI that accepts prompts into the pane (via
  `herdr agent prompt`, which types into the pane's pty) and appends them to a durable
  queue file.
- Watches for wake signals (a new file in the pi-rooms inbox, a cron timer, a manual
  resume request) and, on a wake, execs the real harness (`pil --session <id>`) in the
  pane, replaying the queued prompts into it.

It is a sleep proxy, not a second harness. It notices and queues; it does not consume or
process. The distinction matters: prompts and status signals are just text and are easy
to replay; extension events are consumed and have side effects (see the rejected form
below).

Without a pane keeper, a sleeping lane looks dead to herdr (`herdr agent get` breaks,
the roster breaks) and `herdr agent prompt` has nowhere to go. The pane keeper is what
makes "stop the process, keep the session" workable inside herdr.

Requirements on the pane keeper:

- Genuinely tiny: no Pi extensions loaded. A minimal stub that keeps the pty alive,
  appends input to a queue file, answers herdr status, and execs the real harness on a
  wake signal.
- The prompt queue must be durable (a file, not only the stub's memory), so a reboot
  does not lose queued prompts.
- The suspend decision does not live in the pane keeper. It lives outside the lane (see
  below). The pane keeper notices wake signals and wakes; it does not decide when the
  lane is idle.

## Resume triggers (all three required)

1. One of the lane's agent crons fires. The cron timer lives outside the lane; it wakes
   the lane before its slot (a cron fire must not miss its slot), then the cron's prompt
   is delivered. The prompt is replayable text.
2. A pi-rooms message is queued to the lane — a DM, or a room post to a room it is a
   member of. The message sits in the pi-rooms inbox file store until the lane wakes;
   the real lane drains the inbox on start (the same queued-DM design as FT-97). The
   pi-rooms delivery hooks are not run by the pane keeper; it only notices a new inbox
   file. A queued DM must not sit unread for minutes, and a room post must not be
   treated as delivered while the lane is asleep.
3. Another agent, or the operator, resumes it manually — via a CLI tool to wake a lane.
   The CLI is the manual-resume form of this trigger.

## Where the suspend decision lives

Outside the lane. The component that decides to suspend cannot ask the lane, because the
lane is what it is about to stop, so liveness has to be observable from outside the
process (session write time, turn state, queued work, armed monitors, active goals).
The decision is made by a supervisor/watcher (or by the pane keeper watching the inbox
and timers for wake signals — but the idle decision itself is external). This is the
FT-45 inversion, and it stands.

## What counts as idle

No turn running, no queued work, no armed monitor that needs the process alive, no
active goal needing a wake — and a configurable threshold. Define "idle" precisely; it
is the whole policy. The threshold is configurable per lane or per space.

## How a suspended lane looks to everything else

A suspended lane must not report `working`, must not wedge a deferred self-reload, and
must not be mistaken for a live session by anything that reads pane state. The pane
keeper reports it as sleeping: the pane exists, the lane is registered, its session ID
is recorded, and its status is sleeping. Herdr pane state, the `herdr:pi` reporter's hook
authority, `herdr agent get`, bdi/beads naming, and `pil`/reload logic must all treat
"sleeping" as a distinct, understood state — not working, not gone.

## Extensions to worry about

- **pi-rooms.** The DM/room-post wake trigger and the inbox as the durable queue. The
  pane keeper does not run pi-rooms hooks; it notices a new inbox file and wakes the
  lane, which drains the inbox on start. Delivery is exactly once, by the real lane,
  from the queue.
- **bizzy.** The monitor tool (monitor-on-delegate). A lane with an armed monitor is not
  idle — or the monitor moves outside the lane to the supervisor, which wakes the leader
  when the worker settles. This is the least settled design point; the investigation
  must decide it.
- **Agent crons.** A cron fire is a wake trigger. The cron's prompt is replayable text.
- **Herdr.** The pane, the agent registration, the status signals, and `herdr agent
  prompt`. The pane keeper holds the pane/pty and the registration and provides the
  input surface for prompts.

## Interaction with existing lifecycles

- The context-threshold continuation procedure: a lane that is due a continuation must
  not be suspended past it, or the continuation itself must be a wake trigger.
- `pi-goals`: a lane waiting on a blocked goal must not be suspended indefinitely.
- Armed monitors: see bizzy above.
- Cron tasks that expect the lane's process to be the thing that fires: the cron (or its
  timer) wakes the lane first.

## Resume latency and delivery guarantees

- A cron fire must not miss its slot.
- A queued DM must not sit unread for minutes.
- A room post must not be treated as delivered while the lane is asleep.
- Messages that arrive during the suspend/resume transition must be queued, not lost
  and not double-delivered. See also FT-26 on deliverability.

## Crash safety

On reboot, supervisor death, or a failed restore while lanes are suspended, nothing may
be lost that a session file would not have kept. The session file, the inbox, and the
prompt queue are all on disk; a sleeping lane after a reboot is in the same position as
a lane whose process was stopped. The pane keeper and the supervisor must be restartable
and must re-derive the sleeping-lane set from disk, not from memory.

## Rejected approaches

- **CRIU / DMTCP checkpoint and restore.** Reimplements the session file; poor fit for
  Node/V8 + pty + live sockets; needs privileges (CRIU) or LD_PRELOAD and its own
  launcher (DMTCP); risks freezing mid-turn state and introducing race conditions.
  Rejected.
- **SIGSTOP/SIGCONT and the cgroup v2 freezer, on their own.** Stop CPU but leave pages
  resident; do not free the memory that motivates the item. Not a substitute. Rejected
  as the mechanism (they may still be useful as a brief pre-stop quiesce, but that is
  not decided here).
- **Manual lane reaping.** Throws away the lane. Explicitly not the answer. Rejected.
- **Event-intercepting dummy harness.** A lightweight dummy that loads Pi extensions (or
  Droid equivalents) and catches the same hooks the original harness would, carrying
  the session ID. Rejected: the dummy consumes the event, so the event must then be
  forwarded to the real harness after it wakes — requiring a forwarding/replay mechanism
  with delivery guarantees, ordering, and deduplication, and some hooks are not
  idempotent (marking a DM read, updating a bead, firing a cron cannot be cleanly
  replayed), risking double-processing or lost messages. It also would not be
  lightweight: loading the extensions is much of what makes the process heavy. The
  dummy relocates the delivery problem and makes it harder. Rejected. (The accepted
  pane keeper is a different, narrower thing — see above. It holds the pane, status,
  and prompts; it does not consume events.)

## Open design points (for the investigation to settle)

- Bizzy monitor placement: do not hibernate a lane with an armed monitor, or move the
  monitor to the supervisor.
- The exact wake-signal path: does the pane keeper watch the inbox directory and cron
  timers itself, or does a separate supervisor signal it.
- The pane keeper's implementation (language, how it answers herdr status, how it execs
  the real harness in the pane).
- The CLI wake tool's interface.
- Observable verification: proof that suspend actually frees the memory, and that each
  of the three triggers wakes the lane and delivers its message/prompt exactly once.

## References

- FT-45 in `/home/bitnom/Documents/Assistant/Fleet TODOs.md`.
- Bead swarm-c0l.9.32 (P0, DEFERRED by the operator). Follow-up bead swarm-c0l.63 does
  not exist.
- Measured problem: `~/.sysops/performance-analysis-2026-11-09.md` (43 pi processes,
  7.3 GB RSS + 2.2 GB wrappers; 41 of 43 idle >1h, oldest ~152h; ~21 GB anon working
  set).
- FT-49 (MemoryHigh / earlyoom) closed 2026-11-22: earlyoom attempted and reverted; the
  fleet relies on the deferred FT-45 idle-agent extension instead.
- FT-26 on deliverability.
- FT-97 queued-DM design (DMs queue in the pi-rooms inbox file store; hooks drain the
  inbox at turn start and after each tool call).
