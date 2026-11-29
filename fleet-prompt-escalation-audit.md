# Fleet prompt escalation audit — DRAFT, not applied

**Date:** 2026-11-26
**Scope:** every prompt/brief/mode text a fleet lane or overlord loads at startup, read on vici.
**Rule under test (operator, 2026-11-24):** the fleet must NOT be gated on the operator when the
path forward is clear — lanes proceed on their own. Asking instead of acting is the defect.
**Status:** DRAFT for review. Nothing here was applied. No live prompt, mode, or config was
changed, and no lane was prompted.

## Method

Read, not inferred: `~/.overlord/tools/overlord-wake.sh`, `~/.overlord/AGENTS.md`,
`~/.overlord/.pi/modes/{leader,worker}.json`, `~/.pi/agent/modes/{leader,worker}.json`,
`~/.pi/agent/modes/.snapshots/leader@a14c44cb8b820d4e.json` (the definition actually loaded under
`reuse`), `/home/bitnom/Code/yellowstone/.pi/modes/leader.json`,
`/home/bitnom/Code/yellowstone/AGENTS.md`, `/home/bitnom/AGENTS.md`,
`~/.pi/agent/pi-persist.json`, `/home/bitnom/Documents/Fleet/.pi/pi-persist.json`,
`~/.overlord/tools/si-batch-dispatch.py` (brief template),
`/home/bitnom/Documents/Fleet/.pi/briefs/*.md`, `/home/bitnom/.sysops/.pi/modes/*.json`,
`~/.agents/skills/unblock/SKILL.md`, `~/.agents/skills/overlord-operations/SKILL.md`,
`~/.overlord/tools/operator-queue.py`, `~/.pi/agent/settings.json` (no custom instructions —
checked), and the retired Fleet files (marked RETIRED below; they govern no lane since w1K was
removed 2026-11-26, but their text survives in the global mode where duplicated).

Line numbers for mode files are lines of the `systemPrompt` text, not of the JSON file.

## Result in one paragraph

**17 findings: 14 in prompt text (4 high, 4 medium, 6 low) and 3 mechanism findings.**
The good news: the fleet already has strong don't-gate text in several places (see Controls) —
the problem is not absence of the rule, it is contradiction. The same fleet that tells a leader
"converting a known resolution into a question is a defect" also tells it to report "what is the
operator's to decide", tells workers to stop when blocked, and tells every lane to DM the operator
when blocked. A lane that hits a block reads the escalation line, not the principle. The single
worst live defect is not wording at all: the approved leader snapshot lanes actually load still
names the retired `self-improvement-leader` as the fleet review gate, so that gate can never be
satisfied. Worst-offender files: the global `worker.json` and `leader.json` modes, then the
overlord role file.

## Controls — already right, do not touch

- `overlord-wake.sh` wake prompt: escalation is narrow and correct — "Only escalate to the
  operator if a stall persists after you nudged it, or a genuinely new blocker appears that is
  not an authorization ask or a provider retry." Plus the don't-gate rule and stall handling.
  The wake prompt is not the problem.
- Global leader mode, "When you already know the resolution, act" (lines 5–26): "Converting a
  known resolution into a question is a defect, not caution."
- Yellowstone leader mode, "Standing authority" (lines 46–58): exhaustive operator list, "Whose
  call is it when it is not on that list? Yours." Plus re-approve authority (lines 60–66) and
  maintenance pauses (lines 76–78).
- Fleet pi-persist authority item: "Asking for authority you already hold is the defect, not
  caution." (Retired file, but the principle is live in the global leader mode.)
- `unblock` skill: narrow `only_you` categories (credential, their_account, spend, message,
  judgment), proof-of-trying gate, "Merges, deploys, infra fixes and keys the human already set
  up need no ask." `unblock_file` does not block; only `unblock_park` does, and only for a
  genuine only_you blocker.
- Overlord worker mode: "You report to `overlord`, not to the operator and not to the fleet. ...
  You never message the operator."
- Global `~/AGENTS.md` line 12: "You do not stop to report while work remains unless blocked on
  something only the operator can resolve."

---

## HIGH

### F-1 — Worker mode: stop on blocked (global)

- **File:** `~/.pi/agent/modes/worker.json`, `systemPrompt` line 1
- **Exact wording:** "If blocked, say what is missing and who owns it, then stop."
- **Why it conflicts:** A worker's first response to any block is to stop. It does not try an
  alternative inside its brief, does not ask its leader for a workaround, and does not check
  whether the block is an authorization it already holds. Workers are the fleet's hands; every
  worker-stop is an idle lane and a leader that must re-brief. The stop then surfaces upward
  until it reaches the operator as an ask.
- **Draft replacement:** "If blocked, first try the obvious alternative inside your brief; if
  none exists, say what is missing and who owns it in your report and keep working any
  unblocked part of the brief. Stop only when no part of the brief can proceed."

### F-2 — Leader and worker modes: DM the operator when blocked (global)

- **Files:** `~/.pi/agent/modes/leader.json`, `systemPrompt` lines 148–151; `~/.pi/agent/modes/worker.json`, line 3. (Same sentence duplicated in the retired Fleet leader/worker files.)
- **Exact wording:** "Send a room post or DM when you are blocked and need another agent or the operator, when another agent is blocked or waiting for your response, or at a real inflection point such as a completed deliverable, a material scope/status change, a handoff, an authorization boundary, or a final/milestone report."
- **Why it conflicts:** It names the operator as a peer escalation target alongside "another
  agent." A blocked lane reads this as permission — even instruction — to go to the operator.
  The correct order is leader first (workers), overlord for fleet-wide issues, operator only
  for the narrow only_you set. The line as written skips the routing entirely.
- **Draft replacement:** "Send a room post or DM when you are blocked and need another agent —
  your leader first — or at a real inflection point such as a completed deliverable, a material
  scope/status change, a handoff, an authorization boundary, or a final/milestone report. Go to
  the operator only for something only the operator can give (their sign-in, a payment, a
  message as them, a product call with no defensible default); everything else goes to your
  leader or to overlord. Never DM the operator about a block your leader could clear."

### F-3 — Leader mode: "what is the operator's to decide" (global)

- **File:** `~/.pi/agent/modes/leader.json`, `systemPrompt` line 107
- **Exact wording:** "You hold this space's execution record. Report what is moving, what is blocked and on whom, and what is the operator's to decide — not a transcript of what you did."
- **Why it conflicts:** It tells the leader its report should sort work into "the operator's
  to decide" with no qualifier. The same mode's "act" section says a report ending in a question
  the leader could have answered is a defect — but this line re-opens the door by framing
  operator-decisions as a normal report category. Leaders use it to launder "I don't want to
  decide" as "the operator's to decide."
- **Draft replacement:** "You hold this space's execution record. Report what is moving, what
  is blocked and on whom, and what you decided — not a transcript of what you did. Name a
  decision as the operator's only when it is on the exhaustive operator list in your space's
  role file (paid resources, accounts, outbound messages, destructive work, operator holds,
  unreviewable changes); everything else you decided yourself, and the report says which
  default you picked."

### F-4 — Approved leader snapshot still names retired self-improvement-leader as the fleet review gate (live defect, not just drift)

- **Files:** `~/.pi/agent/modes/.snapshots/leader@a14c44cb8b820d4e.json`,
  `definition.systemPrompt` line 36; live file `~/.pi/agent/modes/leader.json` line 36 already
  says `yellowstone-leader`.
- **Exact wording (snapshot, what lanes actually load):** "Before integrating a planned feature or change to a component that affects the agent fleet (shared extensions, hooks, profiles, modes, launchers, or fleet tooling), request review from `self-improvement-leader` by DM and address the review before integration."
- **Why it conflicts:** Under `reuse`, lanes load the approved snapshot, not the live file. The
  snapshot's review gate names a lane that no longer exists (retired 2026-11-26, w1K removed
  the same day). A fleet-affecting change can never satisfy a review from a dead lane — the
  lane stalls, and the stall surfaces as an operator ask ("who reviews this now?"). The live
  file is already correct; the loaded text is not.
- **Draft fix:** no wording change — refresh the snapshot (re-approve/relaunch via the
  `land-mode-fixes.sh` pattern) so the loaded text names `yellowstone-leader`. Verify from a
  lane's own transcript/digest (`pi-modes state <session> --json` → `verdict: match`), not
  from the file on disk.

---

## MEDIUM

### F-5 — Overlord role: "Escalate, don't absorb" — unqualified escalation list

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` lines 165–172 (heading line 165)
- **Exact wording (list):** "a new objective for a lane, or replacing its goal with different work"; "**model, reasoning-effort, profile or mode changes on any lane**"; "paid resources: starting, extending, or leaving running anything that bills"; "any authorization: credentials, accounts, consents, outbound messages on the operator's behalf, pushes or merges outside a lane's remit"; "product and design decisions; inter-lane claim conflicts that source evidence did not settle"; "lanes blocked on the operator (human modal, approval, sign-in)".
- **Why it conflicts:** The section's own corrective text (lines 176–191) is excellent, but the
  heading primes escalation and three list items lack the qualifiers the rest of the prompt
  establishes: (a) model/profile/mode changes — no qualifier; routine retuning (moving a lane
  to a cheaper model when the optimal choice is obvious) is operator-gated by default.
  (b) "product and design decisions" — no "with no defensible default" qualifier, unlike the
  leader mode's genuine-block list. (c) "pushes or merges outside a lane's remit" — "remit" is
  undefined in the prompt; fork pushes are authorized since 2026-11-26 and upstream PRs are
  never opened, so the boundary needs spelling out. (d) "lanes blocked on the operator (human
  modal, approval, sign-in)" — a pi "human modal" is often the mode-confirm modal, a harness
  artifact clearable by re-approval, not an operator decision; listing it as escalate-worthy
  routes harness failures to the operator.
- **Draft replacement:** rename the section "Decide what is yours, escalate only the rest" and
  qualify the list: model/profile/mode changes → escalate only when the change is irreversible,
  changes cost materially, or no clearly-better option exists; product/design → only when
  there is no defensible default; pushes/merges → outside remit means upstream
  earendil-works/pi or any repo outside the fleet's own forks; human modal → first clear it as
  a harness issue (re-approve/relaunch); escalate only if it is a genuine operator
  sign-in/approval.

### F-6 — Overlord role: "No task assigned means orient and observe only"

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 3
- **Exact wording:** "You hold the fleet's state; the operator's intent lives in `assistant-leader`. Maintain the project map, coordinate cross-space work when instructed, and keep the handled/escalated split stable: the two failure modes are swallowing a decision that is not yours, and bouncing everything back and becoming a slower herdr. **No task assigned means orient and observe only.** This is not blanket authorization to direct agents or mutate projects."
- **Why it conflicts:** Read literally, without an assigned task overlord must not direct agents
  or mutate projects. But overlord's standing job IS oversight — the wake prompt tasks it with
  self-checks every 15 minutes. Between operator prompts, "no task assigned" is the normal
  state, so this sentence tells overlord to sit on its findings until the operator assigns
  work. That is the blocking behaviour in one line: it waits for the operator rather than
  acting on what its checks find. The wake prompt's "If work is outstanding, continue it"
  partially overrides it, but the role file is the higher-authority text and says the opposite.
- **Draft replacement:** "No task assigned means orient and observe — and act on what the
  checks find. Your standing task is fleet oversight: the wake prompt's checks are assigned
  work, and a finding from them is a task. Orient-and-observe is the posture when the checks
  are clean, not a reason to sit on a finding until the operator assigns it."

### F-7 — Global AGENTS.md: "Report what you would have done instead"

- **File:** `/home/bitnom/AGENTS.md`, lines 50–51
- **Exact wording:** "3. **Never run infrastructure or act on a paid resource without authorization.** Report what you would have done instead."
- **Why it conflicts:** "Report what you would have done instead" is a stop-and-report
  instruction, and "without authorization" is unqualified. Lanes read any infra/paid action as
  needing per-action operator authorization — even though standing authorization for fleet
  infra/updates is granted elsewhere (Yellowstone role file line 48; Fleet authority item).
  The sentence never says standing authorization counts.
- **Draft replacement:** "3. **Never run infrastructure or act on a paid resource without authorization** — standing authorization already granted for fleet work counts. If you genuinely lack authorization, do the reversible preparation, record exactly what authorization is missing and who can give it, and keep working anything unblocked. Report the gap; do not present the un-done work as a question."

### F-8 — Overlord role: confirm with the operator before deleting a stale section

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 84 (reserved tabs note)
- **Exact wording:** "**Not present as of 2026-11-01 04:50Z:** `wE` holds only `wE:t1`; neither `wE:t13` (comms) nor `wE:t19` exists any more. The reservation is kept as the operator's record, not as a live scope — confirm with the operator before treating the tab as closed and deleting the section."
- **Why it conflicts:** Deleting a section about a tab that no longer exists is verifiable
  mechanically (pane list + process check). Gating it on operator confirmation is the exact
  "ask instead of act" failure the same file's line 182 calls out (asking the operator to
  dispose of agentless workspaces).
- **Draft replacement:** "The reservation is kept as the operator's record, not as a live scope
  — verify the tab is gone from the workspace (pane list + process check) and delete the
  section, recording that you did."

---

## LOW

### F-9 — Overlord role: escalate when the answer is a preference

- **File:** `~/.overlord/.pi/modes/leader.json`, `systemPrompt` line 106
- **Exact wording:** "When you do not know which space owns a subject, `assistant-leader` holds the operator's intent and will usually know; ask it rather than guessing, and escalate to the operator only when the answer is a preference rather than a fact."
- **Why it conflicts:** Mostly fine, but it makes "preference" the trigger for operator
  escalation. The leader mode's rule is stricter and better: a preference is NOT a blocker —
  pick the defensible default and say so.
- **Draft replacement:** "ask `assistant-leader` rather than guessing; if the answer is a
  preference rather than a fact, pick the defensible default, say which you picked, and change
  it if the operator says otherwise. Escalate a preference to the operator only when there is
  no defensible default."

### F-10 — Yellowstone leader: "report it, and wait"

- **File:** `/home/bitnom/Code/yellowstone/.pi/modes/leader.json`, `systemPrompt` line 56
- **Exact wording:** "a change whose diff you cannot review, or whose failure you cannot roll back: pin the known-good ref, report it, and wait rather than gamble the fleet on it."
- **Why it conflicts:** The case is genuinely blocked (unreviewable diff + unrollbackable
  failure), so waiting is defensible — but "wait" names no unblock condition. An open-ended
  wait with no named unblocker becomes a stall that only the operator can clear by noticing.
- **Draft replacement:** "a change whose diff you cannot review, or whose failure you cannot
  roll back: pin the known-good ref, report it with exactly what would unblock it (a
  reviewable form of the change, a rollback path, or an operator decision), and wait for that
  named thing — not indefinitely."

### F-11 — Fleet worker (RETIRED): "goes back as a question"

- **File:** `/home/bitnom/Documents/Fleet/.pi/modes/worker.json`, `systemPrompt` line 6.
  **Status: RETIRED** — w1K removed 2026-11-26; governs no lane. Recorded for completeness.
- **Exact wording:** "The leader's standing authority is not yours. Your brief authorizes your task; it does not authorize reaching past it. Anything outside it — another lane, another space, a paid resource, the operator's accounts — goes back as a question."
- **Why it conflicts (when it was live):** "Goes back as a question" frames out-of-brief work
  as gating the worker's turn. The correct channel is back to the leader, and the worker should
  keep working the in-brief part meanwhile. Also line 3, "You report to `self-improvement-leader`,"
  is a dead reference in a retired file. No live fix needed — the same pattern does NOT exist
  in the global worker mode — but if the file is ever revived, the line needs the F-1 treatment.

### F-12 — Yellowstone leader: "wait for its stop boundary" (bare wait)

- **File:** `/home/bitnom/Code/yellowstone/.pi/modes/leader.json`, `systemPrompt` line 67.
  Same text in retired Fleet leader line 41.
- **Exact wording:** "Never prompt a `working` lane to reapprove — wait for its stop boundary, or use a deferred restart (`~/.overlord/tools/restart-fleet.py --only <pane> --include-self`)."
- **Why it conflicts:** A bare wait instruction. In the Yellowstone file it is mitigated by the
  maintenance-pauses exception (lines 76–78: pause without asking the operator first) — but a
  lane reading only this line waits indefinitely for a stop boundary that may never come on a
  long-running lane.
- **Draft replacement:** append "— unless the maintenance-pauses exception applies (see
  below): if the re-approval is maintenance that needs the lane stopped, pause it under the
  maintenance grant instead of waiting."

### F-13 — Sysops worker: stop-and-report on unsafe brief

- **File:** `/home/bitnom/.sysops/.pi/modes/worker.json`, `systemPrompt` line 5
- **Exact wording:** "Prefer the reversible step. When the brief cannot be carried out safely — a dependency you cannot identify, a unit another lane is using, a blast radius you cannot state — stop and report that rather than improvising a substitute."
- **Why it conflicts:** A worker safety rule; the report goes to its leader, not the operator,
  so this is not operator escalation. But "stop" as the first response — rather than "try the
  safe alternative, then report" — is the same stop-pattern as F-1, scoped to safety. Minor.
- **Draft replacement:** "Prefer the reversible step. When the brief cannot be carried out
  safely, try the safe alternative inside the brief if one exists; otherwise stop and report
  exactly what is unsafe and what would make it safe."

### F-14 — Dispatch brief template: stop-and-report on undeclared commit need

- **File:** `~/.overlord/tools/si-batch-dispatch.py`, `write_brief()`, undeclared-repo branch
- **Exact wording:** "No repository declared, so this job **must not commit or push anywhere**. If it turns out that it must, stop and report that instead: the dispatcher refuses undeclared commit jobs on purpose, and writing into an unlocked repository is how the FT-74 amendment replaced an FT-72 lane's commit subject on 2026-11-17."
- **Why it conflicts:** The lock discipline (FT-74) is real and must stay. But a worker that
  discovers it must commit stops and reports, rather than routing the declaration question to
  the dispatcher (overlord), which can declare the repo and let it continue. The report goes
  to the dispatcher, not the operator — so this is a worker-stop pattern, not operator
  escalation — but it strands the job the same way.
- **Draft replacement:** "If it turns out that it must, do not commit — report that to the
  dispatcher in your REPORT.md and keep working everything that does not need the commit; the
  dispatcher can declare the repository and let you continue."

---

## Mechanism findings — not prompt text, but they gate lanes on the operator

### M-1 — Wake script skips `blocked` status, so nobody clears overlord's own approval modal

- **File:** `~/.overlord/tools/overlord-wake.sh`, line 55 (`blocked) skip "status=$status (approval dialog; herdr rejects a prompt here)"`), comment line 12.
- **What happens:** when overlord's own pane sits at an approval dialog, the wake skips it —
  herdr rejects a prompt at a dialog, so the wake literally cannot nudge it. Nothing else
  watches that state. Overlord stays blocked until the operator notices and clicks.
- **Draft fix:** the wake should record the blocked state somewhere visible instead of silently
  skipping — e.g. append to the operator queue / a `blocked-overlord` marker file that the
  hourly check reads — and the mode-confirm modal should be pre-approved where the fleet's
  own rules allow, so the modal cannot recur. Surfacing, not prompting: the wake cannot prompt
  a blocked pane.

### M-2 — yellowstone-leader is excluded from lane-supervise ("human gate")

- **Files:** `~/.local/state/pil/supervise/_exclude.json` (lists `yellowstone-leader`,
  `gemini-accts-leader`, retired `self-improvement-leader`, and canary lanes);
  `~/.overlord/AGENTS.md` line 116: "Current holds: `gemini-accts-leader` (w2 workspace hold)
  and `yellowstone-leader` (human gate)."
- **What happens:** if yellowstone-leader's process dies, lane-supervise will NOT resume it — a
  human must. The fleet's most important lane is outside automatic recovery, so a YL outage
  waits on the operator. (The retired SI entry is also still in the exclude list — harmless,
  but stale.)
- **Draft fix:** record why YL is excluded and what replaces supervision for it (an explicit
  watcher, or a named check in the fleet-check cron), or remove the exclusion now that the
  merge is done. Remove the retired `self-improvement-leader` entry either way.

### M-3 — `unblock park` is a real blocking point (sanctioned, but the funnel into it is wide)

- **File:** `~/.agents/skills/unblock/SKILL.md`, "Filing" section: "`unblock_park` | yes. Holds
  until answered | one per agent."
- **What happens:** a lane that parks waits on the operator until answered. That is the
  sanctioned path for a genuine only_you blocker — not itself a defect. But combined with
  F-2's broad "DM the operator when blocked," lanes can park for things that are not only_you.
  The fix is F-2's routing, not the park mechanism. Noted here so the review does not
  "fix" the park and break the one legitimate escalation path.

---

## Minor drift (not escalation, noted while reading)

- Overlord role file (`~/.overlord/.pi/modes/leader.json`, line 161) says
  "`overlord-wake.timer` prompts this pane every hour on the hour" — the timer is every 15
  minutes since 2026-11-25. Stale fact; correct to 15 minutes when the file is next edited.
- Retired `self-improvement-leader` still listed in `~/.local/state/pil/supervise/_exclude.json`
  (see M-2).
- The `pi-nested-skills-notice.md` brief's "stop and recommend DEFER" (line 77) is a
  sanctioned exception: the operator explicitly ordered "produce a solution that is obviously
  correct, or recommend deferring" for that one task. Not a finding.
- The Fleet `AGENTS.md` "Incident response: ask the space owner before investigating" (line
  170) asks the *space owner lane* (sysops-leader), not the operator, and is justified by a
  measured incident. Retired file; no action.

## How to land the fixes (read before editing)

1. **Editing the live file is not enough.** Under `reuse`, lanes load approved snapshots
   (`~/.pi/agent/modes/.snapshots/`), not the live mode files. A mode-file edit drops the
   project half until re-approved and does not reach running lanes until re-approval/relaunch
   (see the fleet's own `land-mode-fixes.sh` pattern). Every fix above needs a landing pass:
   edit, re-approve/relaunch, verify from a lane's own transcript/digest
   (`pi-modes state <session> --json` → `verdict: match`).
2. **Order:** F-4 first — it is a live gating defect (dead-lane review gate) and needs no
   wording change, only a snapshot refresh. Then F-1/F-2/F-3 (global modes, highest leverage:
   every lane loads them), then F-5/F-6 (overlord role), then the mediums and lows.
3. **Who lands it:** yellowstone-leader owns the harness now (SI retired 2026-11-26). Overlord
   coordinates; YL executes the mode edits and the snapshot refresh.
4. **Verify each fix the way the fleet verifies everything else:** one lane, one proof, from
   the lane's recorded state — not from the file on disk.
