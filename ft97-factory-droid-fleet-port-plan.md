# FT-97 — Factory Droid as a fleet runtime: port plan

Checked 2026-11-28. **Planning only — no development has started.** Runtime version note: the plan was
written against droid 1.21.1; the installed binary is now **1.23.0** (measured 2026-11-28 during the
wake verification), so re-check any version-specific claim against 1.23.0 before relying on it. Development is gated on the
operator's approval.

Sources actually consulted: the installed Droid (1.21.1 at `~/.local/bin/droid`, `~/.factory/`),
Factory's published reference (`docs/reference/hooks-reference.mdx`,
`docs/cli/configuration/plugins.mdx`, `docs/guides/building/building-plugins.mdx` in
`Factory-AI/factory`), and a read-only survey of all twelve `src/pi-extensions` packages
(`~/.local/state/yellowstone/ft97/survey.md`, 28.5 KB, source LOC with tests excluded). Not
consulted: a live `droid exec` model call — no spend was granted for the survey, which leaves
exactly one item open (see Blockers, U-1).

## Verdict

**Possible with caveats.** Droid is a legitimate fleet runtime for most of what the fleet needs, and
three of the four "identity" extensions port as wrappers rather than rewrites. It is **not** a
drop-in: delivery into a running turn is a *poll* on Droid, not a *push*, and no Droid seam can start
a turn in an idle session.

**Correction, 2026-11-28, verified against Factory's hooks reference.** An earlier draft of this plan
said Droid's only context seam was UserPromptSubmit and that mid-turn delivery had "no Droid seam at
all". That is wrong. `PostToolUse` fires after each tool call and its JSON output accepts
`hookSpecificOutput.additionalContext` (context for Droid to consider) and `decision: "block"`, which
automatically prompts Droid with a reason — so a hook can drain the pi-rooms inbox at every tool-call
boundary and append pending DMs as context. That is a genuine mid-turn seam and a working
approximation of delivery. `PreToolUse` cannot do it: its fields are `permissionDecision`,
`permissionDecisionReason` and `updatedInput` only, so it can block or rewrite a call but never inject
a message's content.

The distinction that matters for planning: **five of the Tier-1 ports are limited by effort, and the
one capability question — pi-rooms — is bridgeable without waiting on Factory.** Delivery inside a turn
is a hook problem (`UserPromptSubmit`, `PostToolUse`, optionally `Stop`); waking an idle lane is a
Herdr problem (`herdr agent prompt` into the pane). Neither needs a Factory release, and neither
requires changing fleet conventions to turn-boundary-only steering: a working lane receives DMs at its
next tool call or turn start, and an idle lane is woken by the component that already owns the pane.
The only unverified link was whether that nudge submits into a Droid TUI; it does — measured on droid
1.23.0, one prompt produced a turn and a reply (see the design subsection under Tier 1 and B-1).

## What Droid requires and how it runs agents

- **Runtime:** a single closed CLI binary (1.21.1, ~350 MB), installed per user; `droid` interactive,
  `droid exec` non-interactive with `text|json|stream-json|stream-jsonrpc|acp` output, `droid daemon`,
  `droid loop` (recurring prompts), `droid resume/fork`, `--worktree`, `--cwd`, `--auto <level>`.
  Sessions are resumable and forkable; state lives under `~/.factory/` (sessions, sessions-index,
  history, specs, state, crons, logs).
- **Account:** the operator's existing Factory subscription, via `~/.factory/auth.v2.keyring`. Fleet
  use adds volume against that plan, not a new account.
- **herdr already supports Droid.** `~/.factory/hooks/herdr-agent-state.sh` is installed by herdr
  (`HERDR_INTEGRATION_ID=droid`, source `herdr:droid`) and reports the session facts on SessionStart.
  So a Droid lane is visible to herdr today without any porting work.
- **Models:** selectable per run (`-m`, `-r/--reasoning-effort`, `--spec-model`); defaults to a
  Factory model. This is the fleet's model-identity lever, and it is launch-time only.

## What kinds of plugins Droid supports

Measured on this machine and confirmed against Factory's reference:

| Surface | What it is | Fleet relevance |
| --- | --- | --- |
| **Hooks** | `hooks.json` at user/project/enterprise scope. Events: SessionStart, SessionEnd, UserPromptSubmit, PreToolUse, PostToolUse, Stop, SubagentStop, Notification, PreCompact, PermissionRequest. Exit 2 blocks; JSON output adds `continue`, `permissionDecision`, `updatedInput`, `additionalContext`. `matcher` + `commandRegex` (Execute) select calls. **PreToolUse can block or rewrite (`updatedInput`) but cannot inject**; **PostToolUse fires mid-turn and CAN inject** — `hookSpecificOutput.additionalContext` plus `decision: "block"`. | **The main porting target.** Blocking + `updatedInput` covers our nonblock hooks; **PostToolUse `additionalContext` is the mid-turn delivery seam**, a poll at tool-call boundaries. |
| **Plugins** | A declarative bundle: `.factory-plugin/plugin.json` plus `skills/`, `commands/`, `droids/`, `hooks/hooks.json`, `mcp.json`. Installed from a marketplace (GitHub/GitLab or a local path). | A clean distribution vehicle for a ported fleet bundle. **There is no in-process JS/TS extension API** — no analogue of `pi.extensions` code that runs inside the agent loop. |
| **MCP** | First-class: `droid mcp add/list/auth/permissions`, servers appear as tools, `--only-tools/--add-tools/--remove-tools` filter them. | The way to port **tools** (rooms, todo, goal, beads) as out-of-process servers. |
| **Skills / commands / droids** | Markdown `SKILL.md`, slash commands, custom subagent definitions (`~/.factory/droids/*.md`); `--disable-builtin-skills` exists. | Cheap porting for *instructions*; no state of their own. |
| **Settings** | `~/.factory/settings.json`, `--settings <path>` (merged for one process), `--append-system-prompt[-file]`. | `--settings` + `--append-system-prompt-file` is the profile/mode launch contract. |

`~/.claude/commands/` exists here with three commands, and Droid's hook input schema carries
`CLAUDE_ENV_FILE`; compatibility with Claude Code conventions is real but **unverified** for commands
(see U-3).

## Ranked ports (all twelve extensions, ranked by fleet indispensability)

LOC = source lines, tests excluded. Difficulty from the survey.

### Tier 1 — a Droid lane cannot join the fleet without these

| # | Extension | LOC | What blocks it |
| --- | --- | --- | --- |
| 1 | **pi-rooms** (0.1.0) | 3,144 | Store port is MEDIUM (an MCP server over `~/.pi/agent/rooms` works). **Delivery and wake are separate, and both are achievable:** hooks drain the inbox once a turn is running (`UserPromptSubmit` at turn start, `PostToolUse` after each tool call, optionally `Stop` to refuse ending a turn with unread DMs), and a **Herdr plugin nudges an idle lane** with `herdr agent prompt` so a turn starts. No Factory release and no change to fleet conventions. See the design subsection below and B-1. |
| 2 | **pi-profile-switch** (0.16.0) | 7,718 | Effort only. A launcher wrapper that renders `--settings`, `--model`, `--only-tools/--add-tools`, `--append-system-prompt-file`, per-lane. The largest Tier-1 piece, and the least blocked. |
| 3 | **pi-modes** (0.6.0) | 5,499 | Append-only survives (`--append-system-prompt-file`); `replace_final`, the section registry and fingerprint-reapprove do not. A degraded port is a **correctness/authority** risk: a lane could run un-audited under a mode that claims approval. |
| 4 | **pi-persist** (0.3.0) | 2,143 | Static section → `--append-system-prompt-file` (easy). The **trailing per-request** channel has no seam: Droid has no `before_provider_request`. |
| 5 | **pi-fleet-hooks** (0.1.0) | 2,273 | Split: nonblock → PreToolUse (LOW). The five output-repair modules (reasoning recovery, harmony duplicates, tool-markup inert, transient retry, verified-pass) have **no analogue** — they repair provider-specific output shapes Droid does not expose. |

### pi-rooms on Droid: wake and delivery are separable, and each has an owner

Verified against Factory's hooks reference and the operator's design (2026-11-28). The mistake to avoid
is treating "delivery" and "wake" as one capability.

**Delivery inside a turn — hooks.** DMs queue in the pi-rooms inbox (file store) whether the lane is
idle or working; once a turn runs, hooks deliver them:

- `UserPromptSubmit` drains the inbox at turn start. Exit-0 stdout **and** JSON
  `hookSpecificOutput.additionalContext` both add to context for that event.
- `PostToolUse` drains the inbox after each tool call, via `hookSpecificOutput.additionalContext`.
- `decision: "block"` with a reason is the **stronger** form: where `additionalContext` only adds
  context, a block automatically prompts Droid with the reason, so the message is acted on rather than
  read as background.
- Optionally a `Stop` hook blocks the stop while DMs are unread (`decision: "block"` + reason), so a
  turn cannot end with unread DMs. It is also the only cover for a **tool-less turn**, where
  `PostToolUse` never fires.

**The wake — Herdr, not Droid.** No Droid hook can start a turn. A Herdr plugin component nudges the
lane instead: a generic prompt ("You have new messages") sent with `herdr agent prompt` into the Droid
lane's pane starts a turn, and the hooks above deliver the queued content as context. That is why the
gap is engineering rather than a product decision — Herdr already owns the surface that types into a
pane.

**Two implementation details that decide whether it works.**

1. The hook must mark DMs delivered (the receipts mechanism). Without it, every tool call re-injects
   the same DMs — context burn plus a lane re-reading one message dozens of times.
2. Format the injected text as an instruction ("New message from <lane>: …") and prefer the block
   form when the message needs action. `additionalContext` is context, not a first-class message: it
   does not trigger a turn the way `sendMessage({triggerTurn})` does, so whether it is *acted on*
   depends on the lane treating it as a task rather than as background.

**VERIFIED, 2026-11-28: `herdr agent prompt` submits into a Droid TUI on its own.** Measured on droid
1.23.0 in a throwaway pane: `herdr agent prompt <pane> "Reply with exactly FT97A-OK…"` produced a
user message in the TUI, a running turn, and the model's reply `FT97A-OK`, with no `send-keys return`.
Droid differs from pi here — `herdr agent prompt` does not auto-submit for pi without a return
keystroke, so the nudge plugin must not carry that pi-specific assumption. The wake is therefore a
single call: prompt → turn starts → the hooks deliver the queued DMs. (SessionStart hooks were
also observed running, so Droid's hook path is live on this machine.)

### Tier 2 — important, port after Tier 1 proves the shape

| # | Extension | LOC | Difficulty / note |
| --- | --- | --- | --- |
| 6 | pi-goal (1.5.0) | 8,697 | MEDIUM–HIGH. Goal queue semantics are writable state; MCP server + on-disk state can carry it, but nothing can complete a goal *from inside* a turn the way `goal_complete` does. |
| 7 | bizzy (2.5.0) | 5,267 | MEDIUM–HIGH. Background tasks/monitors are process supervision — portable as an out-of-process service, not as a hook. |
| 8 | apothic-todo (1.0.14) | 1,897 | MEDIUM. Smallest stateful port; MCP tools over a store file. A good first stateful pilot. |
| 9 | pi-parameter-tools (1.0.0) | 2,721 | **HIGH — refuse as a port.** Its distinguishing capability is steering another *live* session over a per-session unix socket. Droid has no session-control surface; a port collapses to launch-time `droid exec -m/-r`. That is a different tool and should be proposed as new work. |

### Tier 3 — presentation and convenience; refuse in this form

| # | Extension | LOC | Why |
| --- | --- | --- | --- |
| 10 | pi-cache-optimizer (2.10.4) | 17,394 | **Refuse.** 17k LOC of provider request/header rewriting; Droid exposes no request seam, so the only implementation is a proxy in front of Factory's endpoints — the account/ToS risk this whole item exists to avoid. |
| 11 | pi-pretty-tui (0.3.0) | see survey | **Refuse.** No render/component surface in a closed binary; a port means writing a new TUI. Its patch history is Pi-specific conflict repair with no meaning on Droid. |

### Not needed

**behold** — the Python CLI is runtime-independent and already prints Droid lanes (herdr's own Droid
hook reports the session facts). Zero porting work.

## Effort estimate

Planning-grade, one worker-lane unit ≈ one competent agent with review, and **LOC is a poor but
honest proxy**: these ports are mostly wiring against a new event model, so small packages with deep
Pi coupling (pi-modes) cost more than their size suggests.

- **Tier 1 total ≈ 17.8k LOC of Pi source to replace or wrap.** Realistic shape:
  - profile-switch wrapper: 1–2 weeks (largest, least blocked)
  - fleet-hooks nonblock: 1–2 days (small, verified seam)
  - pi-persist static section: 2–4 days
  - pi-modes append-only: 1–1.5 weeks, **and it ships a known authority gap** unless drift/reapprove
    is redesigned for Droid
  - pi-rooms store as MCP: ~1 week; the hook set (UserPromptSubmit + PostToolUse, optional Stop):
    ~2–4 days; the Herdr nudge plugin: ~1–2 days. Delivery and wake are separate pieces and can land
    separately.
- **Tier 2 ≈ 18.6k LOC**, dominated by pi-goal and bizzy; 3–5 weeks together, with the goal-state
  semantics being the real cost rather than the transport.
- **Not worth estimating:** cache-optimizer (refused on risk, not effort), pretty-tui (refused),
  parameter-tools (different tool).
- **A reasonable first milestone:** a Droid lane that launches under a profile, sees a mode delta,
  runs one nonblocking PreToolUse hook, and can *file*, *read* and **receive** messages — delivery
  through the hook set, wake through a Herdr nudge. That is Tier 1 in full, with the nudge's
  submit-into-a-Droid-TUI behaviour as the only open verification.

## Blockers

**B-1 (bridgeable, split across two owners).** Delivery and wake are different problems, and each has
a mechanism that exists today:

1. **Delivery, inside a turn — hooks.** `UserPromptSubmit` at turn start and `PostToolUse` after each
   tool call both drain the inbox; `decision: "block"` is the strong form because it prompts rather
   than merely adding context; an optional `Stop` hook stops a turn ending with unread DMs and is the
   only cover for a tool-less turn.
2. **Wake, when there is no turn — Herdr.** DMs queue in the inbox while a lane is idle, and no Droid
   hook can start a turn. A Herdr plugin nudges the pane with `herdr agent prompt`, which starts a
   turn; the hooks then deliver.

So this is engineering, not a product decision, and it does not need a Factory release or a fleet-wide
move to turn-boundary steering. **Verified (2026-11-28):** `herdr agent prompt` does submit into a Droid TUI — one call produced a
user message, a turn, and the model's reply on droid 1.23.0 — so the nudge needs no extra return
keystroke. Note the pi difference: `herdr agent prompt` does *not* auto-submit for pi without a
`send-keys return`, so any shared helper must not generalise pi's behaviour to Droid.

**B-2 (authority). Append-only prompt composition.** One `--append-system-prompt-file`, fixed at
launch; no `systemPrompt` setting, no `replace_final`. A ported pi-modes can only append, so mode
replacement degrades silently and drift/reapprove has nothing to measure. Risk is a lane running
un-audited under a mode that claims approval.

**B-3 (state). Session-file state has no home.** `pi.appendEntry` + `getBranch()` is why goals, todos
and modes survive `--resume`, `--fork` and compaction. MCP tools and one-shot hook scripts cannot write
session entries; re-keying to `session_id` on disk makes fork branches share state and resume
re-derive it. Every stateful port inherits this.

**B-4 (constraint, absolute). No proxying the Factory subscription into Pi.** The only way to give Pi
Droid's models or request seam is a proxy in front of Factory's endpoints. That is forbidden and no
part of this plan uses it. cache-optimizer is refused precisely because its Droid implementation would
require it.

**B-5 (surface). No in-process extension API.** Ports are declarative bundles + hook processes + MCP
servers + launchers. Anything needing the agent loop itself (TUI components, provider request
rewriting, session control) has nowhere to live.

### Unverified, with the cheapest experiment for each

- **U-1 (needs spend, now optional).** Whether `droid exec -s <session-id>` against a session a TUI
  process owns is safe. It is **no longer the only candidate for mid-turn delivery** — `PostToolUse`
  covers a working lane — so this now matters only as a possible way to *start* a turn in an idle
  session (the half of B-1 that hooks cannot reach). One reversible experiment with a throwaway
  session on a cheap model, and worth running only if the fleet decides idle-lane wake is required.
- **U-2 (resolved by reference, recorded here because the survey could not see it in the binary).**
  PreToolUse exists in 1.21.1 and is the documented place to block a tool call (`exit 2`) or rewrite
  input (`updatedInput`); `matcher` is a case-sensitive tool-name pattern with regex and `*`. The
  survey's binary-strings pass missed the literal token, which is why it flagged the contradiction.
- **U-3 (no spend).** Whether Droid loads commands/skills from `~/.claude/commands` (the directory
  exists here with three commands). One `droid exec` with a trivial prompt would also settle it, but a
  docs read of the commands page is free and should come first.
- **U-4 (resolved).** UserPromptSubmit's exit-0 stdout **is** added to model context (Factory's hooks
  reference states it explicitly for UserPromptSubmit and SessionStart), and `PostToolUse` carries the
  mid-turn equivalent through `additionalContext`. So the per-request context seam exists at both
  boundaries: once per turn, and after every tool call. Neither one *starts* a turn.
  does exist — turn-boundary, not mid-turn. This is what makes a degraded pi-rooms/persist story
  possible at all.

## Recommendation

1. **Greenlight now (pure effort, no gap):** pi-profile-switch wrapper, and pi-fleet-hooks *nonblock
   only*. Together they answer "does a Droid lane feel like a lane" without touching a blocked seam.
2. **Build pi-rooms as two pieces, not one:** the hook set (delivery) and the Herdr nudge (wake). No
   Factory release is needed and no fleet convention changes. Verify the nudge's submit behaviour on a
   Droid TUI first — one queued DM, one `herdr agent prompt`, confirm a turn starts and the message
   arrives — because every handoff to an idle Droid lane rests on that one behaviour.
3. **Design decision needed before pi-modes ships:** either accept append-only modes with an explicit
   "no drift guarantee on Droid" statement, or redesign reapprove to hash the *rendered* composed
   prompt from `--settings` + the append file.
4. **Refuse now, revisit only if Factory adds a seam:** cache-optimizer, pretty-tui, parameter-tools,
   and the five output-repair hooks.

Nothing in this plan uses, proxies, or routes around the Factory subscription. Droid would run as
Droid, on its own account, in its own panes.