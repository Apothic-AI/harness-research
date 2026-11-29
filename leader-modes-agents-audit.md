# Leader modes + AGENTS.md audit — DRAFT

**Date:** 2026-11-26 (afternoon EST)
**Scope:** global and local leader mode files (`leader.json`, plus `worker.json` where it sits beside one) and local `AGENTS.md` files on vici.
**Status: DRAFT — proposals only. NOTHING IN THIS REPORT HAS BEEN APPLIED.**

## Gating — read this first

For THIS audit only, **changes are gated on the operator** — because of the just-completed self-improvement->Yellowstone consolidation and because this audit could mean sweeping changes to fleet behavior. This is a one-off, not the standard: normally the operator would not gate these kinds of issues on himself, and mode/AGENTS.md changes are not generally gated on the operator. Every finding below is a *proposal* for the operator to approve or reject, with the exact before/after text. Nothing in this audit's recommendations changes without his go-ahead. Nothing in this audit edited, created, or deleted any mode file, AGENTS.md, snapshot, or config, and no lane was relaunched or re-approved. This draft goes to yellowstone-leader for review before it reaches the operator.

**How to read line numbers:** mode files are single-line JSON; citations are prompt-relative line numbers of the `systemPrompt` text (e.g. "systemPrompt paragraph 36"). AGENTS.md citations are file line numbers.

**Relation to the earlier audit:** the prompt-escalation audit (`/home/bitnom/Code/yellowstone/research/fleet-prompt-escalation-audit.md`, 17 findings) is the parent document. This audit builds on it and does not redo it. Findings marked **carried** reproduce that audit's findings that live in leader modes / AGENTS.md, with its draft replacements (unchanged unless noted). Findings marked **new** were found by this audit. Two earlier findings are NOT carried here: F-1 (global `worker.json` — a worker file, out of this audit's leader/AGENTS.md scope; see the earlier audit) and F-4 (approved leader snapshot naming retired self-improvement-leader — premise corrected 2026-11-26 ~10:44 EST: lanes load per-launch instance snapshots, and the 09:14 EST relaunch did adopt the corrected base; the stale global snapshot file was deleted the same day).

## Summary

- **19 findings: 4 high, 6 medium, 9 low.** Of these, 8 are new and 11 are carried/confirmed from the earlier audit.
- **24 recommendations, numbered R1-R24.** Each recommendation is self-contained — file, location, severity, exact before/after text, and yellowstone-leader's verdict on that recommendation — so the operator can accept or decline each one individually without reading the others. Recommendations are ordered global leader mode first (R1-R5), then the rest.
- **Yellowstone-leader review (2026-11-26, `research/leader-modes-agents-audit-review.md`):** 24 verdicts — 2 do-not-do (R6, R12), 2 substantive rewrites (R10, R11), 13 approve with wording change, 7 approve as written. YL verified the load-bearing claims against live state and source, and resolved OQ-2: an unconfirmed project mode does NOT fall to the native prompt (`prompt-composition.ts:134`). Numbering note: YL reviewed the pre-reorder numbers; the mapping is old R3 -> new R6, old R4 -> new R3, old R5 -> new R4, old R6 -> new R5; all other numbers unchanged.
- **No live references to retired self-improvement-leader / w1K / si-leader were found in any live leader mode or AGENTS.md file** (criterion 1). The only SI mentions are deliberate history/retirement notes and the one deliberate audit-trail parenthetical in the global leader mode. The SI cleanup is done in these files.
- **The worst three:**
  1. **H-2 (carried F-3):** global leader mode line 107 — "what is the operator's to decide" with no qualifier. It is in the base every leader loads, and it is the line that lets a leader launder "I do not want to decide" as "the operator's to decide".
  2. **H-1 (carried F-2):** global leader mode lines 148-151 — "Send a room post or DM when you are blocked and need another agent or the operator". Same base file, same laundering path.
  3. **H-4 (new):** the worktree worker-spawn procedure is documented but optional, and the spawn section blesses the tab-and-prompt shortcut — so leaders keep spawning workers straight into the parent repo. Close behind: M-1 (new) — the fleet review gate is vacuous for yellowstone-leader itself.
- **One genuine inter-file contradiction found (M-5, new):** the Degraded start sections disagree about what a dropped space half means. Assistant and overlord AGENTS.md say the lane is on the native prompt with no role contract at all; Comms AGENTS.md says the lane is running on the fleet contract alone. The yellowstone leader mode's drift paragraph supports Comms. A lane's self-diagnosis of its own prompt state depends on which file it reads.
- **Consistency is otherwise good:** every per-space mode file is `promptStrategy: append` with the matching fleet key and schemaVersion 2; every live mode file mirrors byte-identically into `~/Code/yellowstone/home/`; every per-space "Ask before" list is a narrow, legitimate operator-only gate (paid, destructive, irreversible, third-party sends, personal content), not a don't-gate violation.

## Yellowstone-leader review (2026-11-26)

**Review file:** `research/leader-modes-agents-audit-review.md` (in the Yellowstone repo). **Reviewer:** yellowstone-leader. **Scope:** R1-R24 verdicts only. **No edits applied** by the review — no mode file, AGENTS.md, snapshot, exclude file, or timer was touched.

**Method:** every recommendation was checked against the file it names, and the load-bearing claims were verified against live state or source: the five global leader mode line references are exact; `overlord-wake.timer` fires every 15 min (confirmed live); `overlord-watchdog.timer` is retired and `lane-supervise.timer` is live (confirmed); `_exclude.json` contents exact (6 entries); and OQ-2 was answered from source (see below).

**Tally: 24 recommendations — 2 do-not-do (R6, R12), 2 substantive rewrites (R10, R11), 13 approve with wording change (R1, R2, R3, R5, R7, R8, R9, R16, R19, R20, R21, R22, R23), 7 approve as written (R4, R13, R14, R15, R17, R18, R24).**

**Numbering note:** YL reviewed the pre-reorder numbers (global leader mode recommendations were not yet first). The mapping to the numbers in this report: YL's old R3 (H-3, do-not-do) is new R6; YL's old R4 (H-4 Edit 1) is new R3; YL's old R5 (H-4 Edit 2) is new R4; YL's old R6 (M-1) is new R5. All other numbers are unchanged. YL's verdicts in this report are filed under the new numbers.

**The three items that need a decision rather than a wording fix:**
- **R6 (H-3) — DO-NOT-DO as written.** The drafted text manufactures authority by declaring a class of work pre-authorized. YL's narrow counter-proposal is in the R6 block.
- **R10/R11 (M-5) — substantive rewrites.** The draft's two-case wording preserves a false branch (see OQ-2). The corrected wording is in the R10/R11 blocks.
- **R12 (M-5 Comms) — DO-NOT-DO as written.** Comms is already correct; the draft would rewrite it to include the false branch. No change proposed; the only optional edit is adding the diagnostic sentence.

**OQ-2 — RESOLVED by the review (was open in the draft):** an unconfirmed project mode does NOT fall to the native prompt. `src/pi-extensions/pi-modes/src/prompt-composition.ts:134` — `project text dropped: <path> is not confirmed; continuing with the ${fallback.scope} definition alone`. For a space mode the fallback scope is the global/fleet definition. The "unconfirmed -> native prompt with no role contract at all" branch that Assistant and overlord AGENTS.md assert is wrong, and Comms's "the fleet contract alone" is right for both cases. Follow-up flagged (not a new numbered recommendation): the same false claim also appears in yellowstone leader mode line 41 and overlord AGENTS.md line 208 — those two lines need a correction of their own, for the operator to add if he wants it.

## Recommendation index

| # | Finding | File | Severity |
|---|---|---|---|
| R1 | H-1 — DM when blocked | `~/.pi/agent/modes/leader.json` ¶148-151 | High |
| R2 | H-2 — "operator's to decide" | `~/.pi/agent/modes/leader.json` ¶107 | High |
| R3 | H-4 — spawn section mandates worktree | `~/.pi/agent/modes/leader.json` ¶65 | High |
| R4 | H-4 — worktree section: default, not exception | `~/.pi/agent/modes/leader.json` ¶122-123 | High |
| R5 | M-1 — review gate: YL asks overlord | `~/.pi/agent/modes/leader.json` ¶36 | Medium |
| R6 | H-3 — "Report what you would have done instead" | `~/AGENTS.md` L50-51 | High |
| R7 | M-2 — "Escalate, don't absorb" rewrite | `~/.overlord/.pi/modes/leader.json` ¶165-172 | Medium |
| R8 | M-3 — "orient and observe — and act" | `~/.overlord/.pi/modes/leader.json` ¶3 | Medium |
| R9 | M-4 — stale tab section: verify, don't confirm | `~/.overlord/.pi/modes/leader.json` ¶84 | Medium |
| R10 | M-5 — Degraded start two-case wording | `~/Documents/Assistant/AGENTS.md` | Medium |
| R11 | M-5 — Degraded start two-case wording | `~/.overlord/AGENTS.md` L57-59 | Medium |
| R12 | M-5 — Degraded start two-case wording | `~/Documents/Comms/AGENTS.md` | Medium |
| R13 | M-6 — remove SI from _exclude.json | `~/.local/state/pil/supervise/_exclude.json` | Medium |
| R14 | L-1 — preference escalation qualifier | `~/.overlord/.pi/modes/leader.json` ¶106 | Low |
| R15 | L-2 — "report it, and wait" | `~/Code/yellowstone/.pi/modes/leader.json` ¶56 | Low |
| R16 | L-3 — "wait for its stop boundary" | `~/Code/yellowstone/.pi/modes/leader.json` ¶67 | Low |
| R17 | L-4 — wake cadence 15 minutes | `~/.overlord/.pi/modes/leader.json` ¶161-163 | Low |
| R18 | L-5 — watchdog timer name | `~/Code/yellowstone/.pi/modes/leader.json` ¶95-102 | Low |
| R19 | L-6 — add Degraded start | `~/Documents/Personal/AGENTS.md` | Low |
| R20 | L-6 — add Degraded start | `~/.sysops/AGENTS.md` | Low |
| R21 | L-7 — de-duplicate Ask-before | `~/Documents/Personal/.pi/modes/leader.json` ¶19-26 | Low |
| R22 | L-7 — de-duplicate Ask-before | `~/.sysops/.pi/modes/leader.json` ¶13-19 | Low |
| R23 | L-8 — "theirs to decide" qualifier | `~/Documents/Assistant/.pi/modes/leader.json` ¶36 | Low |
| R24 | L-9 — pause wording (only if file goes live) | `~/.overlord/captures/pi-profile-switch/untracked/.pi/modes/leader.json` ¶5 | Low |

## File inventory

### Live leader/worker mode files

| File | Key | Strategy | Notes |
|---|---|---|---|
| `~/.pi/agent/modes/leader.json` | leader | replace_base | Global base. 167 prompt lines. Review gate names yellowstone-leader, with one deliberate historical parenthetical naming self-improvement-leader. |
| `~/.pi/agent/modes/worker.json` | worker | replace_base | Global base. F-1 lives here (carried in the earlier audit only). |
| `~/.overlord/.pi/modes/leader.json` | leader | append | Overlord local. 212 prompt lines. Rewritten 2026-11-26 to name yellowstone-leader; 0 SI hits. |
| `~/.overlord/.pi/modes/worker.json` | worker | append | Overlord local. Control: "You report to `overlord`, not to the operator. You never message the operator." |
| `~/Documents/Assistant/.pi/modes/leader.json` | leader | append | Assistant local. 86 prompt lines. 0 SI hits. |
| `~/Documents/Assistant/.pi/modes/worker.json` | worker | append | Assistant local. Reports to assistant-leader. |
| `~/Documents/Comms/.pi/modes/leader.json` | leader | append | Comms local. 19 prompt lines. 0 keyword hits. |
| `~/Documents/Comms/.pi/modes/worker.json` | worker | append | Comms local. 0 keyword hits. |
| `~/Documents/Personal/.pi/modes/leader.json` | leader | append | Personal local. 30 prompt lines. 0 keyword hits. |
| `~/Documents/Personal/.pi/modes/worker.json` | worker | append | Personal local. 0 keyword hits. |
| `~/.sysops/.pi/modes/leader.json` | leader | append | Sysops local. 29 prompt lines. 0 SI hits. |
| `~/.sysops/.pi/modes/worker.json` | worker | append | Sysops local. F-13 lives here (earlier audit). |
| `~/Code/yellowstone/.pi/modes/leader.json` | leader | append | Yellowstone space overlay. ~128 prompt lines. 0 SI hits. |
| `~/.overlord/captures/pi-profile-switch/untracked/.pi/modes/leader.json` | leader | append | Capture artifact, 7 prompt lines. Not a live lane file (see L-9). OpenSpec gates. |

No `.pi/modes` exists under `~/Documents/Gemini-Accounts` or any other `~/Documents/*` space — those lanes run on the global modes alone.

Backups exist but are not live: 8 `.bak-*` copies beside the global modes (including pre-correction `leader.json.bak-20261126T1338Z`), 1 beside overlord's. Per-launch instance snapshots under `~/.pi-profile-switch/instances/launch-*/modes/.snapshots/` are per-launch records, not live files, and were not audited. The one stale global snapshot file was deleted 2026-11-26.

### AGENTS.md files

| File | Lines | Notes |
|---|---|---|
| `~/AGENTS.md` | 244 | Global core. F-7 lives here (lines 50-51). |
| `~/.overlord/AGENTS.md` | 162 | Overlord local. No SI live refs; no escalation language found. Retirement note (Fleet dir) is correct history. |
| `~/Documents/Fleet/AGENTS.md` | 192 | Retired 2026-11-26 (banner at top). Remaining 5 SI mentions are all history/retirement. Not a live file. |
| `~/Documents/Assistant/AGENTS.md` | 44 | Clean. Has `## Degraded start`. |
| `~/Documents/Comms/AGENTS.md` | 69 | Clean. Has `## Degraded start`. |
| `~/Documents/Personal/AGENTS.md` | 45 | Clean. No `## Degraded start` (see L-6). |
| `~/Documents/Gemini-Accounts/AGENTS.md` | 317 | Keyword-scanned only, not fully read (see Gaps). No SI hits, no operator-escalation hits. |
| `~/.sysops/AGENTS.md` | 50 | One SI mention is the retirement parenthetical (line 6, deliberate history). No `## Degraded start` (see L-6). |
| `~/Code/yellowstone/spaces/AGENTS.md` | 178 | Repo documentation about the spaces layout, not a live lane file. Pilot lanes gone; directories retired. No keyword hits of any kind. |

Mirror check (2026-11-26, md5): **all 16 live-vs-mirror pairs identical** — 10 mode files and 6 AGENTS.md files under `~/Code/yellowstone/home/` match the live files byte for byte. The mirror is in sync on the SI question and on content.

Out of scope, noted: per-worktree copies under `~/Code/yellowstone-wt/*` (ephemeral worktrees); other-harness files (`~/.gemini/AGENTS.md`, `~/.openclaw/*`).

---

## HIGH

### H-1 — Global leader mode: "Send a room post or DM when you are blocked and need another agent or the operator" (carried F-2)

- **File:** `~/.pi/agent/modes/leader.json`, `systemPrompt` lines 148-151
- **Exact wording:** "Use pi-rooms for coordination, not narration. Do not send incremental progress updates merely to report that work is continuing. Send a room post or DM when you are blocked and need another agent or the operator, when another agent is blocked or waiting for your response, or at a real inflection point such as a completed deliverable, a material scope/status change, a handoff, an authorization boundary, or a final/milestone report."
- **Why it conflicts:** "Blocked" is unqualified, and "need ... the operator" routes to the operator any blocker that is not already on the operator-only list. A leader that hits an ordinary obstacle — a missing file, a failing test, an unclear instruction it could resolve — reads this as permission to DM the operator instead of acting. It is the main route by which the fleet's don't-gate rule is bypassed in the base file every leader loads.
- **Recommendation R1** — `~/.pi/agent/modes/leader.json`, systemPrompt lines 148-151, HIGH. **YL verdict:** approve with wording change — do not inline a paraphrase of the operator list (it will drift from the space role files); point at the list instead. After-text revised accordingly.
  - **Proposed fix (before -> after):**
  - Before: "Send a room post or DM when you are blocked and need another agent or the operator, when another agent is blocked or waiting for your response, or at a real inflection point such as a completed deliverable, a material scope/status change, a handoff, an authorization boundary, or a final/milestone report."
  - After: "Send a room post or DM when you are blocked on something only another agent or the operator can supply, from the operator list above (systemPrompt ¶17-23), when another agent is blocked or waiting for your response, or at a real inflection point such as a completed deliverable, a material scope/status change, a handoff, an authorization boundary, or a final/milestone report. A blocker you can clear yourself by acting, retrying, or choosing a defensible default is not a reason to message anyone."

### H-2 — Global leader mode: "what is the operator's to decide" (carried F-3)

- **File:** `~/.pi/agent/modes/leader.json`, `systemPrompt` line 107
- **Exact wording:** "You hold this space's execution record. Report what is moving, what is blocked and on whom, and what is the operator's to decide — not a transcript of what you did."
- **Why it conflicts:** It tells the leader its report should sort work into "the operator's to decide" with no qualifier. The same mode's "act" section says a report ending in a question the leader could have answered is a defect — but this line re-opens the door by framing operator-decisions as a normal report category. Leaders use it to launder "I do not want to decide" as "the operator's to decide."
- **Recommendation R2** — `~/.pi/agent/modes/leader.json`, systemPrompt line 107, HIGH. **YL verdict:** approve with wording change — "Report what you decided" is the correct inversion, but "the exhaustive operator list in your space's role file" does not resolve for a leader whose space has no role file (three spaces have none). After-text revised to name the list once in this file and refer to it.
  - **Proposed fix (before -> after):**
  - Before: "You hold this space's execution record. Report what is moving, what is blocked and on whom, and what is the operator's to decide — not a transcript of what you did."
  - After: "You hold this space's execution record. Report what is moving, what is blocked and on whom, and what you decided — not a transcript of what you did. Name a decision as the operator's only when it is on the operator list named above (systemPrompt ¶17-23); everything else you decided yourself, and the report says which default you picked."

### H-3 — Global AGENTS.md: "Report what you would have done instead" (carried F-7)

- **File:** `~/AGENTS.md`, lines 50-51
- **Exact wording:** "3. **Never run infrastructure or act on a paid resource without authorization.** Report what you would have done instead."
- **Why it conflicts:** "Report what you would have done instead" is a stop-and-report instruction, and "without authorization" is unqualified. Lanes read any infra/paid action as needing per-action operator authorization — even though standing authorization for fleet infrastructure work exists (install/deploy authority, 2026-11-24) and the operator's own rule is to act when the optimal path is known.
- **Recommendation R6** — `~/AGENTS.md`, lines 50-51, HIGH. **YL verdict:** DO-NOT-DO as written — the drafted text manufactures authority ("Standing authorization covers fleet infrastructure work the operator has already approved"), and collides with the core's "Do not enable tools or change harness configuration without authorization". YL's narrow counter-proposal is given below instead of the audit's original after-text.
  - **Proposed fix (before -> after):**
  - Before: "3. **Never run infrastructure or act on a paid resource without authorization.** Report what you would have done instead."
  - After (YL counter-proposal, replacing the audit's original after-text): "3. **Without authorization — an explicit grant from the operator, or one already recorded in the space's authority notes — do not run infrastructure or act on a paid resource.** When you do not hold it, say what you would have done and why it needs the grant."

### H-4 — Global leader mode: the worktree worker-spawn procedure is documented but optional, and the spawn section blesses the tab-and-prompt shortcut (new)

- **File:** `~/.pi/agent/modes/leader.json`, `systemPrompt` lines 63-65 ("Spawn through herdr only") and 120-143 ("Worktree lanes")
- **Reference procedure:** `/home/bitnom/Documents/Assistant/0. Scratch/herdr worktree procedure.md` — the exact sequence yellowstone-leader used to spin up a worker correctly: recon (`herdr worktree`/`tab` lists, `git worktree list`, read the herdr + lane-identity skills), pre-checks, `herdr worktree create --workspace <ws> --base <commit> --branch <branch> --label <name> --no-focus`, verify the checkout and the shell, rename the tab (`pil` rejects a numeric tab label), start the lane with `herdr pane run <pane> "env PI_MODE=worker PI_PROFILE=worker PI_MODE_CONFIRM_PROJECT=1 pil"`, wait for registration by polling `herdr agent list`, then write the brief to a file and start the turn with `herdr agent prompt`.
- **Operator's rule:** this procedure is how ALL leader agents must spawn worker agents. In practice leaders almost never do it — they create a herdr tab and send a prompt into the pane, so the worker ends up a lane without a worktree working straight from the parent repo. That shortcut is incorrect; the worktree spawn is the go-to method, not the exception.
- **Why it is a defect in the file:** the global mode is internally inconsistent. The "Worktree lanes" section exists and is correct in its mechanics, but it is conditional — "When work needs its own checkout" (line 122) — so a leader reads it as the exception. Meanwhile "Spawn through herdr only" (line 65) blesses the shortcut form as the sanctioned one: "A subagent is a lane: a herdr tab named before it starts, its own pane, `pil` running in it." A leader following the file takes the shortcut and never reaches the worktree section. The consequence is a worker with no worktree isolation, writing straight into the parent repo.
- **Proposed fixes — Recommendations R3 and R4** (both in `~/.pi/agent/modes/leader.json`, HIGH):
  - **Recommendation R3** — `~/.pi/agent/modes/leader.json`, systemPrompt line 65, HIGH. **YL verdict:** approve with wording change — keep the prohibition (never spawn by tab-and-prompt; never from a shell) and point at ## Worktree lanes for the method; scope the mandate to workers that change code or files in a repository. After-text revised accordingly.
  - Edit 1 — "Spawn through herdr only", line 65. Before: "A subagent is a lane: a herdr tab named before it starts, its own pane, `pil` running in it. Never start one from a shell — no `pi -p`, no `pi --print`, no backgrounded `bash`, no wrapper script — because that agent has no pane, no tab label and no lane identity: nothing can observe it, nudge it, or stop it, and its "report" is a log file you happened to tail. If you are writing `bash` to start an agent, that is the mistake. herdr is the only way this fleet spawns a delegate."
  - After: "A subagent is a lane in its own worktree: `herdr worktree create` first, then `pil` in the worktree's root pane — for every worker that changes code or files in a repository. The worktree method is in `## Worktree lanes`. Never start a worker by creating a herdr tab and sending a prompt into the pane: that shortcut leaves the worker without a worktree, working straight from the parent repo, and is incorrect. Never start one from a shell either — no `pi -p`, no `pi --print`, no backgrounded `bash`, no wrapper script — because that agent has no pane, no tab label and no lane identity: nothing can observe it, nudge it, or stop it, and its "report" is a log file you happened to tail. If you are writing `bash` to start an agent, that is the mistake. herdr is the only way this fleet spawns a delegate, and a worktree is how every code-changing spawn starts."
  - **Recommendation R4** — `~/.pi/agent/modes/leader.json`, systemPrompt lines 122-123, HIGH. **YL verdict:** approve — the normative sentence. After-text revised to the same "code-changing worker" scope so R3 and R4 agree.
  - Edit 2 — "Worktree lanes", lines 122-123. Before: "When work needs its own checkout, create the worktree *workspace* first and start the lane in it — never start a lane and then ask it to make its own worktree."
  - After: "Every worker that changes code or files in a repository starts with a worktree: create the worktree *workspace* first and start the lane in it — this is the default, not the exception. Never start a lane and then ask it to make its own worktree, and never start a worker in a plain herdr tab and prompt it there."
- **Follow-up flagged, not recommended here:** the four per-space leader files currently encode the shortcut ("Name the tab before you spawn, then `PI_MODE=worker PI_PROFILE=worker pil`" — Assistant, Comms, Personal, sysops leader files). Once the operator approves the global mandate, those four lines will contradict it and need the same treatment as a landing item. No recommendation is written for them in this audit — the operator scoped the worktree recommendations to the global leader file.

---

## MEDIUM

### M-1 — The fleet review gate is vacuous for yellowstone-leader itself (new)

- **File:** `~/.pi/agent/modes/leader.json`, `systemPrompt` line 36
- **Exact wording:** "Before integrating a planned feature or change to a component that affects the agent fleet (shared extensions, hooks, profiles, modes, launchers, or fleet tooling), request review from `yellowstone-leader` by DM and address the review before integration. (This gate named `self-improvement-leader` until 2026-11-26, when that lane was retired and its roles merged into `yellowstone-leader`; review the change with the reviewer, not with a lane that no longer exists.) This is a review gate, not a transfer of ownership: the change's owning space remains responsible for its design, implementation, tests, and release. Do not apply this to unrelated workspace-local changes."
- **Why it is a defect:** The gate names a reviewer who exists, so it passes criterion 4 for every lane except one — the reviewer itself. When yellowstone-leader makes a fleet-affecting change (which is now most harness work), the lane it must ask is itself. The gate is then either self-review (no independent check) or silently skipped. The yellowstone leader mode's own "Standing authority" paragraph (line 48) says an update needs to be "reviewed" before it is applied without operator approval — but never names who reviews a yellowstone-leader change, so the same gap sits there too.
- **Recommendation R5** — `~/.pi/agent/modes/leader.json`, systemPrompt line 36, MEDIUM. **YL verdict:** approve with wording change — naming overlord as the reviewer for YL's own change is right. Two additions: the reviewer must be able to read the diff (for harness/release work, attach it); and this recommendation must land before the other global-base edits (R1-R4), or YL edits the base it loads with no independent review. After-text revised accordingly; see Landing notes for the ordering.
  - **Proposed fix (before -> after):**
  - Before: "Before integrating a planned feature or change to a component that affects the agent fleet (shared extensions, hooks, profiles, modes, launchers, or fleet tooling), request review from `yellowstone-leader` by DM and address the review before integration."
  - After: "Before integrating a planned feature or change to a component that affects the agent fleet (shared extensions, hooks, profiles, modes, launchers, or fleet tooling), request review from `yellowstone-leader` by DM and address the review before integration. If you are `yellowstone-leader`, request the review from `overlord` instead — a reviewer cannot review their own change, and must be able to read the diff; for harness or release work, attach it."
  - The deliberate historical parenthetical stays unchanged. The yellowstone leader mode line 48 ("Applying a reviewed update ... does not require operator approval") needs no separate edit once this lands, because "reviewed" now means reviewed by overlord for yellowstone-leader's own changes.

### M-2 — Overlord role: "Escalate, don't absorb" — unqualified escalation list (carried F-5)

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` lines 165-172 (heading line 165)
- **Exact wording (list):** "a new objective for a lane, or replacing its goal with different work"; "**model, reasoning-effort, profile or mode changes on any lane**"; "paid resources: starting, extending, or leaving running anything that bills"; "any authorization: credentials, accounts, consents, outbound messages on the operator's behalf, pushes or merges outside a lane's remit"; "product and design decisions; inter-lane claim conflicts that source evidence did not settle"; "lanes blocked on the operator (human modal, approval, sign-in)".
- **Why it conflicts:** The section's own corrective text (lines 176-191) is excellent, but the heading primes escalation and four list items lack the qualifiers the rest of the prompt establishes: (a) model/profile/mode changes — no qualifier; routine retuning (moving a lane to a cheaper model when the optimal choice is obvious) is operator-gated by default. (b) "product and design decisions" — no "with no defensible default" qualifier, unlike the leader mode's genuine-block list. (c) "pushes or merges outside a lane's remit" — "remit" is undefined in the prompt; fork pushes are authorized since 2026-11-26 and upstream PRs are never opened, so the boundary needs spelling out. (d) "lanes blocked on the operator (human modal, approval, sign-in)" — a pi "human modal" is often the mode-confirm modal, a harness artifact clearable by re-approval, not an operator decision; listing it as escalate-worthy routes harness failures to the operator.
- **Recommendation R7** — `~/.overlord/.pi/modes/leader.json`, systemPrompt lines 165-172, MEDIUM. **YL verdict:** approve with wording change — heading change and the four qualifiers are right. After-text revised: say what clears a human modal (`--confirm-project` / deferred re-approve), and replace "remit" with the actual boundary (fork pushes allowed; upstream earendil-works/pi never opened as a PR or issue; a bd ownership refusal is a peer boundary, not an operator ask).
  - **Proposed fix (before -> after):**
  - Before (heading): "Escalate, don't absorb"
  - After (heading): "Decide what is yours, escalate only the rest"
  - Before (list items, as above) -> After: model/profile/mode changes — escalate only when the change is irreversible, changes cost materially, or no clearly-better option exists; product/design — only when there is no defensible default; pushes/merges — fork pushes to our own forks are allowed; upstream `earendil-works/pi` is never opened as a PR or issue; a `bd` ownership refusal (assignee ≠ actor) is a peer boundary, not an operator ask; human modal — first clear it as a harness issue (`--confirm-project` / deferred re-approve); escalate only if it is a genuine operator sign-in/approval.

### M-3 — Overlord role: "No task assigned means orient and observe only" (carried F-6)

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 3
- **Exact wording:** "You hold the fleet's state; the operator's intent lives in `assistant-leader`. Maintain the project map, coordinate cross-space work when instructed, and keep the handled/escalated split stable: the two failure modes are swallowing a decision that is not yours, and bouncing everything back and becoming a slower herdr. **No task assigned means orient and observe only.** This is not blanket authorization to direct agents or mutate projects."
- **Why it conflicts:** Read literally, without an assigned task overlord must not direct agents or mutate projects. But overlord's standing job IS oversight — the wake prompt tasks it with self-checks every 15 minutes. Between operator prompts, "no task assigned" is the normal state, so this sentence tells overlord to sit on its findings until the operator assigns work. That is the blocking behaviour in one line: it waits for the operator rather than acting on what its checks find. The wake prompt's "If work is outstanding, continue it" partially overrides it, but the role file is the higher-authority text and says the opposite.
- **Recommendation R8** — `~/.overlord/.pi/modes/leader.json`, systemPrompt line 3, MEDIUM. **YL verdict:** approve with wording change — correct fix for a real blocker. After-text revised to add the bound explicitly: "within your authority — the never-touch set, operator holds, and the paid/destructive list still bind".
  - **Proposed fix (before -> after):**
  - Before: "**No task assigned means orient and observe only.** This is not blanket authorization to direct agents or mutate projects."
  - After: "**No task assigned means orient and observe — and act on what the checks find, within your authority — the never-touch set, operator holds, and the paid/destructive list still bind.** Your standing task is fleet oversight: the wake prompt's checks are assigned work, and a finding from them is a task. Orient-and-observe is the posture when the checks are clean, not a reason to sit on a finding until the operator assigns it."

### M-4 — Overlord role: confirm with the operator before deleting a stale reserved-tab section (carried F-8)

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 84
- **Exact wording:** "**Not present as of 2026-11-01 04:50Z:** `wE` holds only `wE:t1`; neither `wE:t13` (comms) nor `wE:t19` exists any more. The reservation is kept as the operator's record, not as a live scope — confirm with the operator before treating the tab as closed and deleting the section."
- **Why it conflicts:** A stale reserved-tab record is a bookkeeping cleanup, not an operator decision. Gating it on operator confirmation means the cleanup waits indefinitely (the section is still there, a month later, still telling overlord to confirm). The operator's record is already quoted in the line itself.
- **Recommendation R9** — `~/.overlord/.pi/modes/leader.json`, systemPrompt line 84, MEDIUM. **YL verdict:** approve with wording change — deleting bookkeeping the operator already marked closed is fine, but deleting the operator's record is not. After-text revised: copy the quoted record into the session record before deleting the section, and paste the herdr verification output rather than asserting it.
  - **Proposed fix (before -> after):**
  - Before: "The reservation is kept as the operator's record, not as a live scope — confirm with the operator before treating the tab as closed and deleting the section."
  - After: "The reservation is kept as the operator's record, not as a live scope — copy the quoted record into the session record first, then verify the tab is gone from `herdr agent list` output (paste the output into the session record), and only then delete the section. No operator confirmation is needed for deleting a record the operator already marked as closed."

### M-5 — Degraded start sections contradict each other on what a dropped space half means (new)

- **Files:** `~/Documents/Assistant/AGENTS.md` (`## Degraded start`); `~/.overlord/AGENTS.md` (lines 57-59); `~/Documents/Comms/AGENTS.md` (`## Degraded start`)
- **Exact wording:**
  - Assistant AGENTS.md: "If your prompt lacks the sentence for your role, the space half was dropped: you are running on the **native** prompt with no role contract at all, not on the fleet half alone."
  - Overlord AGENTS.md lines 57-59: "If your prompt lacks the sentence for your role, the space half was dropped: you are running on the **native** prompt with no role contract at all, not on the fleet half alone. Confirm it from artifacts before reporting it — the launch's stderr, and the session's **system record**."
  - Comms AGENTS.md: "If this prompt does not contain `You are the comms leader of this space` (leader) or `You are a worker in the Comms space` (worker), the space half was dropped and the lane is running on the **fleet contract alone** — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`."
- **Why it is a defect:** The three sections describe the same event — a dropped space half — and give opposite answers about what the lane is running on. Assistant and overlord say native prompt, no role contract at all; Comms says the fleet contract alone. The yellowstone leader mode's drift paragraph (line 42) supports Comms for the drift case: "for a project delta composed onto a global contract (this space's case) the space half drops and the lane keeps the global half, with a `project text dropped ...` diagnostic — it does **not** fall to the native prompt, and the role contract survives." The same paragraph set also says an *unconfirmed* project mode blocks the whole composition and falls back to the native prompt (yellowstone leader mode line 41, overlord AGENTS.md line 208) — so the files are conflating two different cases (unconfirmed vs drifted) into one sentence. A lane's self-diagnosis of its own prompt state — and what it does next — depends on which file it reads.

**YL review correction (2026-11-26):** the draft's two-case premise was wrong. Per `prompt-composition.ts:134`, an unconfirmed project mode continues with the fallback scope definition alone — the global/fleet definition — not the native prompt. The "unconfirmed -> native" branch is false; Comms's "the fleet contract alone" is right for both cases, and R10/R11 now take Comms's meaning. The finding itself (the three files disagree) stands; the resolution direction is corrected.
- **Proposed fixes — Recommendations R10, R11, R12** (one per file, all MEDIUM):
  - **Recommendation R10** — `~/Documents/Assistant/AGENTS.md`, `## Degraded start`, MEDIUM. **YL verdict:** approve with wording change (substantive) — structure right, content wrong: the draft's first case ("native prompt with no role contract at all") is false per prompt-composition.ts:134. After-text replaced with YL's corrected wording (below).
  - Before: "If your prompt lacks the sentence for your role, the space half was dropped: you are running on the **native** prompt with no role contract at all, not on the fleet half alone."
  - After: "If your prompt lacks the sentence for your role, the space half was dropped. If the project mode was never confirmed, the composition was refused and you are running on the global definition alone; if it was approved and later changed, only the space half dropped and you are also on the fleet contract alone. Both cases leave you without this space's role text — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`. (See `src/pi-extensions/pi-modes/src/prompt-composition.ts:134`.)"
  - **Recommendation R11** — `~/.overlord/AGENTS.md`, lines 57-59 (`## Degraded start`), MEDIUM. **YL verdict:** approve with wording change (substantive) — same as R10: same false branch, same correction.
  - Before: "If your prompt lacks the sentence for your role, the space half was dropped: you are running on the **native** prompt with no role contract at all, not on the fleet half alone."
  - After: "If your prompt lacks the sentence for your role, the space half was dropped. If the project mode was never confirmed, the composition was refused and you are running on the global definition alone; if it was approved and later changed, only the space half dropped and you are also on the fleet contract alone. Both cases leave you without this space's role text — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`. (See `src/pi-extensions/pi-modes/src/prompt-composition.ts:134`.)"
  - **Recommendation R12** — `~/Documents/Comms/AGENTS.md`, `## Degraded start`, MEDIUM. **YL verdict:** DO-NOT-DO as written — Comms is already correct ("the fleet contract alone"); the draft would rewrite it to include the false "native prompt" branch. No change proposed; the only optional edit is adding the diagnostic sentence (below).
  - Before (Comms): "If this prompt does not contain `You are the comms leader of this space` (leader) or `You are a worker in the Comms space` (worker), the space half was dropped and the lane is running on the fleet contract alone — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`."
  - After (Comms): no change. Optional only: add the diagnostic sentence — "project text dropped: <path> is not confirmed; continuing with the <scope> definition alone" — so a lane recognises the state it is in.
  - Note: the corrected wording follows `prompt-composition.ts:134` (see OQ-2, now resolved by YL review). The same false "unconfirmed -> native" claim also appears in yellowstone leader mode line 41 and overlord AGENTS.md line 208 — flagged as a follow-up, not covered by R10-R12.

### M-6 — lane-supervise still excludes yellowstone-leader, and the retired self-improvement-leader is still listed (carried mechanism M-2)

- **File:** `~/.local/state/pil/supervise/_exclude.json` (state file, not a prompt — included because it is the mechanism behind the "human gate" the prompts describe)
- **Exact content (2026-11-26, verified):** `["ft53-sender", "ft92b-proof", "ft94-canary", "gemini-accts-leader", "self-improvement-leader", "yellowstone-leader"]`
- **Why it conflicts:** yellowstone-leader is excluded from lane-supervise automatic resume, so a dead yellowstone lane is not auto-recovered — the one lane whose death costs the most oversight. The retired self-improvement-leader is still in the list, a stale entry from before the merge. Overlord AGENTS.md line 116 still records "Current holds: `gemini-accts-leader` (w2 workspace hold) and `yellowstone-leader` (human gate)", so the prompts and the state file agree — the gate is live, not drift. Whether the gate should still exist is the operator's call (see Open questions, OQ-1 for the gemini-accts half).
- **Recommendation R13** — `~/.local/state/pil/supervise/_exclude.json`, state file, MEDIUM. **YL verdict:** approve — self-improvement-leader is verifiably retired, safe to remove with no decision needed. Keep yellowstone-leader pending OQ-1, and decide OQ-1 in the same pass: while YL is excluded, a dead YL lane is not auto-resumed, the single riskiest exclusion in the fleet.
  - **Proposed fix (before -> after):**
  - Before: `["ft53-sender", "ft92b-proof", "ft94-canary", "gemini-accts-leader", "self-improvement-leader", "yellowstone-leader"]`
  - After: `["ft53-sender", "ft92b-proof", "ft94-canary", "gemini-accts-leader", "yellowstone-leader"]` — remove the retired `self-improvement-leader` entry (no decision needed; the lane no longer exists). The `yellowstone-leader` entry is left in place until the operator decides whether the human gate stays; if he releases it, delete that entry too and update overlord AGENTS.md line 116 to match.
---

## LOW

### L-1 — Overlord role: "escalate to the operator only when the answer is a preference" (carried F-9)

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 106
- **Exact wording:** "When you do not know which space owns a subject, `assistant-leader` holds the operator's intent and will usually know; ask it rather than guessing, and escalate to the operator only when the answer is a preference rather than a fact."
- **Why it conflicts:** "Preference" is broad enough to cover design choices with defensible defaults. It tells overlord to route a preference question to the operator rather than picking the defensible default and recording it.
- **Recommendation R14** — `~/.overlord/.pi/modes/leader.json`, systemPrompt line 106, LOW. **YL verdict:** approve as written.
  - **Proposed fix (before -> after):**
  - Before: "ask it rather than guessing, and escalate to the operator only when the answer is a preference rather than a fact."
  - After: "ask it rather than guessing, and escalate to the operator only when the answer is a preference with no defensible default; a preference you can resolve by picking the defensible option and recording it is yours to decide."

### L-2 — Yellowstone leader mode: "pin the known-good ref, report it, and wait" (carried F-10)

- **File:** `~/Code/yellowstone/.pi/modes/leader.json`, `systemPrompt` line 56
- **Exact wording:** "a change whose diff you cannot review, or whose failure you cannot roll back: pin the known-good ref, report it, and wait rather than gamble the fleet on it."
- **Why it conflicts:** "Report it, and wait" is a stop-and-wait on an unreviewable change. The pin itself is the safe action; waiting after it is the operator-gating habit.
- **Recommendation R15** — `~/Code/yellowstone/.pi/modes/leader.json`, systemPrompt line 56, LOW. **YL verdict:** approve as written.
  - **Proposed fix (before -> after):**
  - Before: "a change whose diff you cannot review, or whose failure you cannot roll back: pin the known-good ref, report it, and wait rather than gamble the fleet on it."
  - After: "a change whose diff you cannot review, or whose failure you cannot roll back: pin the known-good ref, record why the change is unreviewable, and bring the pin to the next review — do not gamble the fleet on it, and do not wait idle for the operator when the fleet is safe on the pin."

### L-3 — Yellowstone leader mode: "wait for its stop boundary" (carried F-12)

- **File:** `~/Code/yellowstone/.pi/modes/leader.json`, `systemPrompt` line 67
- **Exact wording:** "Never prompt a `working` lane to reapprove — wait for its stop boundary, or use a deferred restart (`~/.overlord/tools/restart-fleet.py --only <pane> --include-self`)."
- **Why it conflicts:** "Wait for its stop boundary" gates a re-approval on the lane going idle, which a busy lane may not do for hours. The deferred-restart alternative is given, but the sentence's first instruction is to wait. The same file's "Maintenance pauses" section (lines 76-93) already grants the narrow exception for maintenance work; this line predates it and contradicts it for the re-approve case.
- **Recommendation R16** — `~/Code/yellowstone/.pi/modes/leader.json`, systemPrompt line 67, LOW. **YL verdict:** approve with wording change — the reordering is right, but the after-text dropped the invariant. After-text revised to keep the prohibition explicit.
  - **Proposed fix (before -> after):**
  - Before: "Never prompt a `working` lane to reapprove — wait for its stop boundary, or use a deferred restart (`~/.overlord/tools/restart-fleet.py --only <pane> --include-self`)."
  - After: "Never prompt a `working` lane to reapprove. Use a deferred restart (`~/.overlord/tools/restart-fleet.py --only <pane> --include-self`); the maintenance-pause grant below is the narrow exception; waiting for a stop boundary is the fallback when neither applies."

### L-4 — Overlord role: wake timer described as hourly; it fires every 15 minutes (confirmed minor drift)

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` lines 161-163
- **Exact wording:** "`overlord-wake.timer` prompts this pane every hour on the hour, and logs to `~/.local/state/overlord/hourly-wake.log`." / "An hourly wake you ignore is the same failure as a dead watcher."
- **Why it is a defect:** The timer has fired every 15 minutes since 2026-11-25 (verified again 2026-11-26: `overlord-wake.timer` next fire 16:00 EST, last 15:45 EST). The mode file's wake section keys its "ignore" logic off an hourly cadence — at 15-minute cadence, ignoring one hourly wake means ignoring four wakes. A lane reasoning about wake staleness from this text will misjudge it.
- **Recommendation R17** — `~/.overlord/.pi/modes/leader.json`, systemPrompt lines 161-163, LOW. **YL verdict:** approve as written — verified live: 15-minute cadence. Keeping hourly-wake.log as a path is correct.
  - **Proposed fix (before -> after):**
  - Before: "`overlord-wake.timer` prompts this pane every hour on the hour, and logs to `~/.local/state/overlord/hourly-wake.log`."
  - After: "`overlord-wake.timer` prompts this pane every 15 minutes, and logs to `~/.local/state/overlord/hourly-wake.log`."
  - Before: "An hourly wake you ignore is the same failure as a dead watcher."
  - After: "A wake you ignore is the same failure as a dead watcher — at a 15-minute cadence, one missed hour is four missed wakes."
  - (The log filename keeps "hourly" — it is a path, not a claim; renaming it is out of scope.)

### L-5 — Yellowstone leader mode: watchdog section names a retired timer (new)

- **File:** `~/Code/yellowstone/.pi/modes/leader.json`, `systemPrompt` lines 95-102 (heading line 95)
- **Exact wording:** "## A watchdog may resume this lane" / "`overlord-watchdog.timer` runs every minute. If **no `pi` process** is in the overlord's pane it resumes that lane's last session and tells the lane so, with the detection time, the resume time and the gap."
- **Why it is a defect:** `overlord-watchdog.timer` is retired — it does not appear in the live timer list (verified 2026-11-26). The mechanism that does this job is `lane-supervise.timer` (live, last run 46 seconds before the check), which overlord AGENTS.md lines 135-141 already describes correctly ("The retired overlord-watchdog.timer/.service is gone; lane-supervise.timer is the mechanism"). The behaviour described (resume on death, do not race it, never start a second watchdog, never kill by pattern) is still right; only the name is wrong. A lane acting on this text would look for, or try to configure, a unit that does not exist.
- **Recommendation R18** — `~/Code/yellowstone/.pi/modes/leader.json`, systemPrompt lines 95-102, LOW. **YL verdict:** approve as written — verified: no overlord-watchdog.timer; lane-supervise.timer live. The parenthetical is good.
  - **Proposed fix (before -> after):**
  - Before: "## A watchdog may resume this lane" / "`overlord-watchdog.timer` runs every minute. If **no `pi` process** is in the overlord's pane it resumes that lane's last session and tells the lane so, with the detection time, the resume time and the gap."
  - After: "## lane-supervise may resume this lane" / "`lane-supervise.timer` runs every minute. If **no `pi` process** is in the overlord's pane it resumes that lane's last session and tells the lane so, with the detection time, the resume time and the gap. (The retired `overlord-watchdog.timer` used to do this; it is gone.)"

### L-6 — Personal and sysops AGENTS.md have no `## Degraded start` section (new)

- **Files:** `~/Documents/Personal/AGENTS.md` (45 lines); `~/.sysops/AGENTS.md` (50 lines)
- **Exact state:** Neither file contains a `## Degraded start` section. Assistant, Comms, and overlord AGENTS.md all have one. The fleet layout rule (yellowstone leader mode lines 34-44; overlord leader mode lines 201-211) says a space's AGENTS.md holds the shared facts "and the `## Degraded start` check" — the section that lets a lane detect that its space half was dropped.
- **Why it is a defect:** Without the section, a Personal or sysops lane running on the fleet contract alone has no prompt to notice it. The role sentence it should check for exists in each space's leader file ("You are the leader of the operator's personal space" / "You are the sysops leader of this space"), so the check is writable — it is simply absent.
- **Proposed fixes — Recommendations R19 and R20** (one per file, both LOW):
  - **Recommendation R19** — `~/Documents/Personal/AGENTS.md`, new `## Degraded start` section, LOW. **YL verdict:** approve with wording change — use the corrected two-case wording from R10/R11, not new prose (otherwise the audit adds a third variant of the very text it is fixing). After-text revised accordingly; confirm the worker opening sentences first, as the draft notes.
  - Before (Personal AGENTS.md): no `## Degraded start` section.
  - After (Personal AGENTS.md, append at end): "## Degraded start

A lane here runs `PI_MODE=leader` or `PI_MODE=worker`, composed with this space's `.pi/modes/<role>.json`. If this prompt does not contain `You are the leader of the operator's personal space` (leader) or `You are a worker in the operator's personal space` (worker), the space half was dropped. If the project mode was never confirmed, the composition was refused and you are running on the global definition alone; if it was approved and later changed, only the space half dropped and you are also on the fleet contract alone. Both cases leave you without this space's role text — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`."
  - **Recommendation R20** — `~/.sysops/AGENTS.md`, new `## Degraded start` section, LOW. **YL verdict:** approve with wording change — same as R19.
  - Before (sysops AGENTS.md): no `## Degraded start` section.
  - After (sysops AGENTS.md, append at end): "## Degraded start

A lane here runs `PI_MODE=leader` or `PI_MODE=worker`, composed with this space's `.pi/modes/<role>.json`. If this prompt does not contain `You are the sysops leader of this space` (leader) or `You are a worker in the sysops space` (worker), the space half was dropped. If the project mode was never confirmed, the composition was refused and you are running on the global definition alone; if it was approved and later changed, only the space half dropped and you are also on the fleet contract alone. Both cases leave you without this space's role text — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`."
  - Note: the worker opening sentences should be confirmed against the live worker files before applying (the leader sentences above were verified against the live leader files; the worker sentences were not re-read in full for these two spaces).

### L-7 — "Ask before" lists duplicated across AGENTS.md and the leader file (new)

- **Files:** `~/Documents/Personal/AGENTS.md` (lines 30-36) and `~/Documents/Personal/.pi/modes/leader.json` (lines 19-26); `~/.sysops/AGENTS.md` (lines 24-30) and `~/.sysops/.pi/modes/leader.json` (lines 13-19)
- **Exact state:** The same "Ask before" list appears in both halves of each space — e.g. Personal AGENTS.md ("deleting anything, or moving a file out of this tree; sending, submitting or publishing anything on the operator's behalf to a third party; anything financial, medical, legal or contractual; anything irreversible, or a task whose scope could reasonably be read two ways") and Personal leader.json (same four items, same wording). Sysops is the same pattern (five items, same wording in both files).
- **Why it is a defect:** The fleet layout rule is "Never duplicate a rule across the halves" (yellowstone leader mode line 43). The two copies agree today, so this is hygiene, not a live contradiction — but the next edit to one copy and not the other creates a contradiction between the shared contract and the role file, and a worker reading AGENTS.md will inherit the list as a phantom duty (it should ask its leader, not the operator).
- **Proposed fixes — Recommendations R21 and R22** (one per file, both LOW):
  - **Recommendation R21** — `~/Documents/Personal/.pi/modes/leader.json`, systemPrompt lines 19-26, LOW. **YL verdict:** approve with wording change — right fix, incomplete: removing the list from the leader file does not remove the phantom duty, because workers read AGENTS.md and will still see a list written in the operator's voice. After-text revised to add one line to the AGENTS.md list.
  - Before (Personal leader.json lines 19-26): the full four-item "Ask before" list.
  - After (Personal leader.json): "## Ask before

The space's Ask-before list in `AGENTS.md` governs. A worker's ask goes to you, not to the operator — you are the one who decides whether it reaches them."
  - After (AGENTS.md, same space): add one line to the Ask-before list: "A worker's ask goes to its leader, not to the operator."
  - **Recommendation R22** — `~/.sysops/.pi/modes/leader.json`, systemPrompt lines 13-19, LOW. **YL verdict:** approve with wording change — same as R21.
  - Before (sysops leader.json lines 13-19): the full five-item "Ask before" list.
  - After (sysops leader.json): "## Ask before

The space's Ask-before list in `AGENTS.md` governs. A worker's ask goes to you, not to the operator — you are the one who decides whether it reaches them."
  - After (AGENTS.md, same space): add one line to the Ask-before list: "A worker's ask goes to its leader, not to the operator."
  - The AGENTS.md copies stay unchanged in both spaces. (Assistant's leader file does not duplicate its AGENTS.md this way; Comms keeps its consent list in the leader file only — both are the correct pattern.)

### L-8 — Assistant leader mode: "what is theirs to decide" without the operator-list qualifier (new)

- **File:** `~/Documents/Assistant/.pi/modes/leader.json`, `systemPrompt` line 36
- **Exact wording:** "Keep the operator's attention: do not narrate, do not hand back a transcript, and do not ask permission for work they already authorised. Return a decision list: what is moving, what is blocked and on whom, what is theirs to decide."
- **Why it is a defect:** This is the same unqualified phrasing as H-2, in the operator-interface lane. The assistant lane's job IS returning decisions to the operator, so the line is narrower than H-2 — but without the qualifier it still lets the lane pass back questions it could have answered (by routing to overlord, or by inferring), as "theirs to decide". The surrounding text guards it ("do not ask permission for work they already authorised"; line 42 "ask only what you cannot infer"), which is why this is low, not high.
- **Recommendation R23** — `~/Documents/Assistant/.pi/modes/leader.json`, systemPrompt line 36, LOW. **YL verdict:** approve with wording change — the qualifier is right, but this lane's job is returning decisions, so do not narrow it into "decide it yourself". After-text revised to add the exception: a decision the assistant can neither infer nor route to a leader is legitimately the operator's.
  - **Proposed fix (before -> after):**
  - Before: "Return a decision list: what is moving, what is blocked and on whom, what is theirs to decide."
  - After: "Return a decision list: what is moving, what is blocked and on whom, what is theirs to decide — naming a decision as theirs only when it is on the operator-only list (a preference, an approval, a sign-in, a payment, a product call with no defensible default) — or when it is a decision you can neither infer nor route to a leader; everything else you decided yourself, and the list says which default you picked."

### L-9 — Captures leader mode: "pause for a user decision" with no named unblocker (new, conditional)

- **File:** `~/.overlord/captures/pi-profile-switch/untracked/.pi/modes/leader.json`, `systemPrompt` line 5
- **Exact wording:** "**Plan readiness**: before apply or worker dispatch, reconcile the proposal, specs, design, tasks, documentation obligations, and their verification checks using the task rule in `openspec/config.yaml`. If a required result conflicts with a check or another artifact, pause for `/opsx-update` or a user decision before editing."
- **Why it is a defect (conditionally):** "Pause for a user decision" is an operator gate with no named decision, no default, and no timebox — the lane stops and waits. In an OpenSpec spec-conflict, a human decision is genuinely the unblocker, so this is defensible in context. But this file is a capture artifact under `~/.overlord/captures/`, not a live lane file — no lane loads it today. The finding applies only if the file is ever revived as a live mode.
- **Recommendation R24** — `~/.overlord/captures/pi-profile-switch/untracked/.pi/modes/leader.json`, systemPrompt line 5, LOW (conditional). **YL verdict:** approve, conditional only — correct as a conditional; do not apply while the file is a capture. OQ-4 is answerable cheaply (the path is under ~/.overlord/captures/, not a lane cwd) and should be answered before the wording matters.
  - **Proposed fix (before -> after, only if the file goes live):**
  - Before: "If a required result conflicts with a check or another artifact, pause for `/opsx-update` or a user decision before editing."
  - After: "If a required result conflicts with a check or another artifact, pause for `/opsx-update` or a user decision before editing — and state the decision you need, the options, and your recommendation, so the pause is a question, not a wait."
  - No change is proposed while the file remains a capture.

---

## Global-vs-local consistency table

| Question | Global | Overlord local | Assistant | Comms | Personal | Sysops | Yellowstone overlay |
|---|---|---|---|---|---|---|---|
| Strategy / key | base, replace_base | append / leader | append / leader | append / leader | append / leader | append / leader | append / leader |
| Review gate names yellowstone-leader (live, satisfiable) | yes (line 36) — except for yellowstone-leader itself (M-1) | n/a (does not integrate components; global gate applies) | n/a (relays; global gate applies) | n/a (global gate applies) | n/a (global gate applies) | n/a (global gate applies; its pi/herdr updates are fleet-affecting) | n/a (global gate applies; M-1 is its gap) |
| Live SI / w1K refs | 1 (deliberate parenthetical, line 36) | 0 | 0 | 0 | 0 | 0 (1 retirement note in AGENTS.md line 6) | 0 |
| Degraded start in AGENTS.md | n/a | yes | yes | yes | **no (L-6)** | **no (L-6)** | n/a (repo doc, not a lane file) |
| Degraded start wording agrees | — | says native (M-5) | says native (M-5) | says fleet contract alone (M-5) | — | — | drift para supports Comms |
| "Ask before" duplication | no | no | no | no (consent list in leader only) | **yes (L-7)** | **yes (L-7)** | no |
| Escalation language | H-1, H-2 | M-2, M-3, M-4, L-1, L-4 | L-8 | none found | none found | none found | L-2, L-3, L-5 |
| Worker spawn method | worktree when "needs its own checkout" (conditional); spawn section blesses tab-and-prompt (H-4) | n/a (global sections apply) | "name the tab, then pil" (shortcut) | "name the tab, then pil" (shortcut) | "name the tab, then pil" (shortcut) | "name the tab, then pil" (shortcut) | ephemeral leader per subrepo job (worktree) |
| Mirror in sync (md5) | n/a (global, not mirrored) | yes | yes | yes | yes | yes | n/a (repo, not mirror) |

## What is already right (controls — left untouched)

- **Global leader mode "act" section (lines 5-26) and line 44** ("Report the disposition back to the sender, not a plan for approval") — the don't-gate rule stated correctly at the base.
- **Yellowstone leader mode "Standing authority" (lines 46-58)** — "Whose call is it when it is not on that list? Yours." plus the exhaustive operator list. **Reapprove and composition authority (lines 60-68)** and **Maintenance pauses (lines 76-93)** — the narrow, deliberate grant that overrides exactly two sentences.
- **Overlord leader mode "Known resolution means act" (lines 176-187) and "Handle without asking" (lines 189-191)** — the counterweight to M-2, already correct.
- **Global AGENTS.md lines 10-12 (initiative) and 95-97** ("When blocked on something only a human can provide, first clear it yourself via CLI, API, browser, docs and existing decisions within standing authorization. Then use the `unblock` skill rather than informal chat") — the correct order of operations.
- **Overlord worker mode** — "You report to `overlord`, not to the operator... You never message the operator."
- **Comms / Personal / sysops "Ask before" lists** — narrow, legitimate operator-only gates (paid, destructive, irreversible, third-party sends, personal content, financial/medical/legal). Not don't-gate violations.
- **Global leader mode line 59** — lane-supervise "reports 'needs a human' instead of starting a blank session" is a deliberate safety (a blank session is an outage), not a defect.
- **Assistant leader mode lines 7, 18, 21, 73** — "restart it and tell the operator" (broken operator-facing watcher), "put it in front of them and wait" (the interface lane's job), "ask" for the operator's own accounts/credentials/outbound messages, "tell the operator" when overlord is slow or wrong. All legitimate operator escalations in the interface lane; not findings.
- **Fleet AGENTS.md** — retired 2026-11-26; its remaining SI mentions are history. No action.

## Open questions (not findings — need a decision or a check, not an edit)

- **OQ-1 — Is the gemini-accts-leader hold still in force?** Overlord leader mode line 74 and overlord AGENTS.md line 116 both say the w2 hold stands since 2026-11-01 and is released "only on the operator's word". The lane was relaunched 2026-11-26 by operator decision (maintenance, not new work). The state file still lists `gemini-accts-leader` in `_exclude.json`. If the operator considers the hold released, the hold rows and the exclude entry should be deleted; if it stands, nothing changes. Same question for the yellowstone-leader "human gate" in `_exclude.json` (M-6) — is the exclusion still intended?
- **OQ-2 — RESOLVED by YL review: NO.** `prompt-composition.ts:134` — an unconfirmed project mode continues with the fallback scope definition alone (the global/fleet definition for a space mode), not the native prompt. The "unconfirmed -> native" claim in yellowstone leader mode line 41 and overlord AGENTS.md line 208 is wrong; those two lines need a correction of their own (flagged as a follow-up, not a numbered recommendation). R10-R12 were corrected to follow Comms's meaning.
- **OQ-3 — Gemini-Accounts AGENTS.md (317 lines) was keyword-scanned only**, not fully read. The scan found no SI references and no operator-escalation language, but a full read was not done in this audit (scope discipline). If the operator wants it, a full read is a small follow-up.
- **OQ-4 — Is the captures leader file live anywhere?** `~/.overlord/captures/pi-profile-switch/untracked/.pi/modes/leader.json` sits in a captures directory, not a lane cwd. L-9 is conditional on it going live; if it is live somewhere, L-9 becomes a live low finding.

## Method and gaps

- Read in full: global leader.json (167 prompt lines), overlord leader.json (212), overlord AGENTS.md (162), global AGENTS.md (244), Assistant leader.json (86), yellowstone leader.json (~128), sysops leader.json (29), Comms leader.json (19), Personal leader.json (30), captures leader.json (7), Comms AGENTS.md (69), Personal AGENTS.md (45), sysops AGENTS.md (50), Assistant AGENTS.md (44), spaces/AGENTS.md head (70 of 178). Keyword-scanned: all live mode files (SI / w1K / si-leader / stop / wait / report / escalate / authorization / blocked / operator-decide / review-gate / yellowstone-leader), Fleet AGENTS.md, Gemini-Accounts AGENTS.md.
- Verified live state where a finding depended on it: `~/.local/state/pil/supervise/_exclude.json` contents; `systemctl --user list-timers` (lane-supervise.timer live, overlord-wake.timer 15-min cadence, no overlord-watchdog.timer); md5 mirror comparison (16/16 identical).
- Not audited: per-launch instance snapshots (per-launch records, not live files); worker files beyond the keyword scan (F-1/F-13 live there, covered by the earlier audit); per-worktree AGENTS.md copies under `~/Code/yellowstone-wt/*`; other-harness files (`~/.gemini/AGENTS.md`, `~/.openclaw/*`).
- No file was edited, created, deleted, relaunched, or re-approved during this audit. The only file written was this report.

## Landing notes (for yellowstone-leader's review)

Under `reuse`, editing a live mode file is not enough — the snapshot must be refreshed via re-approve/relaunch for the change to reach a lane. Landing order, once the operator approves: the global leader mode first (H-1, H-2, H-4, M-1), then the overlord role (M-2, M-3, M-4, L-1, L-4), then the AGENTS.md alignment (H-3, M-5, L-6, L-7, L-8), then the yellowstone overlay (L-2, L-3, L-5). Yellowtone-leader owns the harness and executes the landing; overlord's own mode re-approval is still outstanding (deferred reapprove armed 2026-11-26 15:45 EST, 8h timeout) and is a separate item.

**YL landing conditions (from the review, new numbers):**
1. **Ordering.** R5 (the review-gate fix) lands first, then R1-R4. Editing ¶36 to name a reviewer for YL, then having YL edit ¶107/¶148/¶65/¶122 itself, means YL reviews its own change to the file that governs its own review. The global base should be applied by overlord or the operator, and YL should supply the diff and the evidence only. (YL's own operating rules forbid it editing `~/.pi/agent/modes/leader.json`; that constraint is independent of this audit and it happens to be the right division here.)
2. **`home/` is an install source, not a mirror.** The 16/16 live-vs-mirror pairs are identical, but `home/` carries copy policy: a mirror edit is written to `$HOME` on the next install. That makes R10-R12 and R19-R20 higher-stakes than "hygiene" — a wrong degraded-start branch would be re-installed into every space rather than just sitting wrong in a file.
3. **A landed mode edit is not an adopted one.** 27 of 28 live lanes run generated instances; a mode edit reaches a lane only at re-approve/relaunch. The fleet's instance population is currently mid-cohort, so "landed" will read as "in effect" to anyone who does not check.
4. **Do not let this audit institutionalize gating.** The one-off gate is fine and correctly scoped. But R6, as drafted, converts a class of work into pre-authorized action, and R9/R16 in their drafted forms trade a prohibition for an alternative — both push in the same direction as the problem being fixed, from the other side. The audit's own lens should be applied to its own recommendations: does this reduce the number of decisions that wait on a human, or merely rename who waits?
