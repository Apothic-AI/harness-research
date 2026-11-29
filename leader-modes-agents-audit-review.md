# YL review — leader modes + AGENTS.md audit (draft of 2026-11-26)

**Reviewer:** yellowstone-leader. **Scope:** R1–R24 verdicts only. **No edits applied** — no mode file, AGENTS.md, snapshot, exclude file, or timer was touched by this review.

**Method:** every recommendation was checked against the file it names, and the three claims the text depends on were verified against live state or source rather than taken from the draft:

| claim | verified how | result |
|---|---|---|
| global leader mode ¶36/¶65/¶107/¶122/¶148-151 are where the draft says | `json.load(...)['systemPrompt'].split('\n')`, 167 prompt lines | **all five exact** |
| `overlord-wake.timer` fires every 15 min | `systemctl --user list-timers --all` | **confirmed**: last 16:00:05, next 16:15:00 |
| `overlord-watchdog.timer` retired, `lane-supervise.timer` live | same | **confirmed**: no watchdog unit; lane-supervise last run 54 s ago |
| `_exclude.json` contents (R13) | `cat` | **exact**, 6 entries including `self-improvement-leader` and `yellowstone-leader` |
| **OQ-2**: unconfirmed project mode → native prompt? | `src/pi-extensions/pi-modes/src/prompt-composition.ts:131-140` | **FALSE.** See R10–R12. |

## The one finding that changes three recommendations

`prompt-composition.ts:134`:

```
project text dropped: <path|the project definition> is not confirmed;
continuing with the ${fallback.scope} definition alone
```

An unconfirmed project mode does **not** fall to the native prompt. It continues with the **fallback scope definition alone** — for a space mode that is the global/fleet definition. The "unconfirmed → native prompt with no role contract at all" branch that Assistant and overlord AGENTS.md assert is **wrong**, and Comms's "the fleet contract alone" is **right for both cases**.

Consequences:
- **R10 and R11** as drafted preserve the false branch (their first case still says "native prompt with no role contract at all"). They must be corrected, not just reworded.
- **R12 is actively harmful as drafted**: it would rewrite Comms, the one file that is correct, to include the false branch. That is the opposite of an alignment fix.
- The audit's own OQ-2 should be closed: the answer is in the source, and it contradicts the draft's premise.

## Verdicts

| # | Verdict | Reason |
|---|---|---|
| **R1** | **approve with wording change** | Right defect, right fix in spirit. Do not inline a paraphrase of the operator list — it will drift from the space role files. Point at the list instead: "…blocked on something only another agent or the operator can supply, from the operator list above". Keep the closing sentence; it is the operative half. |
| **R2** | **approve with wording change** | "Report what you decided" is the correct inversion. But "the exhaustive operator list in your space's role file" does not resolve for a leader whose space has no role file (three spaces have none). Name the list once in this file (from R1) and refer to it, so there is one list and one place. |
| **R3** | **DO-NOT-DO as written** | This edits the invariant core's safety rule to *manufacture* authority: "Standing authorization covers fleet infrastructure work the operator has already approved (install/deploy, reload, relaunch, re-approve)". Authority tonight came from explicit grants given in words ("installing pi and pushing to our fork is allowed"), not from a class of work declared pre-authorized in the core. As written, a lane can read any install/deploy/relaunch as covered and act — which is exactly what the rule exists to prevent. It also collides with the core's "Do not enable tools or change harness configuration without authorization". **Narrow counter-proposal:** keep "without authorization", say where authorization is recorded, and keep the report fallback: *"Without authorization — an explicit grant from the operator, or one already recorded in the space's authority notes — do not run infrastructure or act on a paid resource. When you do not hold it, say what you would have done and why it needs the grant."* |
| **R4** | **approve with wording change** | Two problems. (a) It duplicates the mandate that R5 states; two copies of one rule in one file is the L-7 defect the audit itself flags. Keep R4's *prohibition* (never spawn by tab-and-prompt; never from a shell) and have it point at `## Worktree lanes` for the method. (b) "every worker" is too broad: a worker doing research or doc work in a non-repo space needs no checkout, and mandating one blocks legitimate spawns. Scope it to "every worker that changes code or files in a repository". |
| **R5** | **approve** | This is the normative sentence and the right one. Apply the same "code-changing worker" scope so R4 and R5 agree. |
| **R6** | **approve with wording change** | Naming overlord as the reviewer for YL's own fleet-affecting change is right, and the diagnosis is right: the gate is vacuous for its own reviewer. Two additions: (i) the reviewer must be able to read the diff — for harness/release work say so; (ii) **ordering**: R6 must land before the global base is edited (R1/R2/R4/R5), or YL edits the base it loads with no independent review. See "Landing" below. |
| **R7** | **approve with wording change** | Heading change and the four qualifiers are right. Two specifics to make it operative: (a) "human modal" — say what clears it (`--confirm-project` / deferred re-approve) so the item cannot absorb harness artifacts; (b) "pushes or merges outside a lane's remit" — replace "remit" with the actual boundary: fork pushes to our own forks are allowed, upstream `earendil-works/pi` is never opened as a PR or issue, and a `bd` ownership refusal (assignee ≠ actor) is a *peer* boundary, not an operator ask. |
| **R8** | **approve with wording change** | Correct fix for a real blocker. Add the bound explicitly: "within your authority — the never-touch set, operator holds, and the paid/destructive list still bind". Otherwise "act on what the checks find" reads as authority over any lane. |
| **R9** | **approve with wording change** | Deleting bookkeeping the operator already marked closed is fine. Deleting *the operator's record* is not: copy the quoted record into the session record **before** deleting the section, and paste the `herdr` verification output rather than asserting it. |
| **R10** | **approve with wording change (substantive)** | Structure right, content wrong. Correct two-case text: *"If the project mode was never confirmed, the composition was refused and you are running on the global definition alone; if it was approved and later changed, only the space half dropped and you are also on the fleet contract alone. Both cases leave you without this space's role text — say so in your first turn and ask for a relaunch carrying `PI_MODE_CONFIRM_PROJECT=1`."* Cite `prompt-composition.ts:134`. |
| **R11** | **approve with wording change (substantive)** | Same as R10 — same false branch, same correction. |
| **R12** | **DO-NOT-DO as written** | Comms is already correct ("the fleet contract alone"), and the draft would rewrite it to include the false "native prompt" branch. The only edit Comms needs is optional: add the diagnostic sentence (`project text dropped … continuing with the <scope> definition alone`). If the operator wants identical wording across all three, R10/R11 take Comms's meaning, not the reverse. |
| **R13** | **approve** | `self-improvement-leader` is verifiably retired (lane retired, `w1K:p1` closed by overlord) — safe to remove, no decision needed. Keep `yellowstone-leader` pending OQ-1, and note the consequence plainly: while YL is excluded, a dead YL lane is not auto-resumed, which is the single riskiest exclusion in the fleet. OQ-1 should be decided in the same pass, not later. |
| **R14** | **approve as written** | "…only when the answer is a preference with no defensible default" is the correct qualifier and matches the leader mode's genuine-block list. |
| **R15** | **approve as written** | "Do not wait idle for the operator when the fleet is safe on the pin" is right and is the sentence that was missing. |
| **R16** | **approve with wording change** | The reordering is right, but the after-text drops the invariant. Keep it explicit: *"Never prompt a working lane. Use a deferred restart (`restart-fleet.py --only <pane> --include-self`); the maintenance-pause grant below is the narrow exception; waiting for a stop boundary is the fallback when neither applies."* The prohibition is the load-bearing half; do not trade it for the alternatives. |
| **R17** | **approve as written** | Verified live: 15-minute cadence. Keeping `hourly-wake.log` as a path is correct — a filename is not a claim. |
| **R18** | **approve as written** | Verified: no `overlord-watchdog.timer`; `lane-supervise.timer` live. The parenthetical ("the retired watchdog used to do this") is good — it stops the next reader re-introducing the old name. |
| **R19** | **approve with wording change** | Use the corrected two-case wording from R10/R11, not new prose — otherwise the audit adds a *third* variant of the very text it is fixing. Confirm the worker opening sentences first, as the draft itself notes. |
| **R20** | **approve with wording change** | Same as R19. |
| **R21** | **approve with wording change** | Right fix, incomplete. Removing the list from the leader file does not remove the phantom duty, because workers read `AGENTS.md` and will still see a list written in the operator's voice. Add one line to the AGENTS.md list: "A worker's ask goes to its leader, not to the operator." |
| **R22** | **approve with wording change** | Same as R21. |
| **R23** | **approve with wording change** | The qualifier is right, but this lane's job *is* returning decisions, so do not narrow it into "decide it yourself". Keep the operator list and add the exception that makes it safe: a decision the assistant can neither infer nor route to a leader is legitimately the operator's. |
| **R24** | **approve, conditional only** | Correct as a conditional. Do not apply while the file is a capture; OQ-4 is answerable cheaply (the path is under `~/.overlord/captures/`, not a lane cwd) and should be answered before the wording matters. |

**Tally: 24 recommendations — 2 do-not-do (R3, R12), 2 substantive rewrites that preserve a false premise (R10, R11), 13 approve with wording change (R1, R2, R4, R6, R7, R8, R9, R16, R19, R20, R21, R22, R23), 7 approve as written (R5, R13, R14, R15, R17, R18, R24).**

## Landing conditions (additions to the draft's Landing notes)

1. **Ordering.** R6 must land first. Editing ¶36 to name a reviewer for YL, then having YL edit ¶107/¶148/¶65/¶122 itself, means YL reviews its own change to the file that governs its own review. If R6 lands with the rest in one commit, the commit is still YL-authored — so **the global base should be applied by overlord or the operator**, and YL should supply the diff and the evidence only. My own operating rules forbid me editing `~/.pi/agent/modes/leader.json`; that constraint is independent of this audit and it happens to be the right division here.
2. **`home/` is an install source, not a mirror.** The audit reports 16/16 live-vs-mirror pairs identical, which is true, but the consequence deserves stating in the report: `home/` carries **copy** policy, so a mirror edit is written to `$HOME` on the next install. That makes R10–R12 and R19–R20 higher-stakes than "hygiene": a wrong degraded-start branch would be re-installed into every space rather than just sitting wrong in a file.
3. **A landed mode edit is not an adopted one.** 27 of 28 live lanes run generated instances; a mode edit reaches a lane only at re-approve/relaunch. The draft says this; add that the fleet's instance population is currently mid-cohort, so "landed" will read as "in effect" to anyone who does not check.
4. **Do not let this audit institutionalize gating.** The one-off gate is fine and correctly scoped. But R3, as written, converts a class of work into pre-authorized action and R9/R16 in their drafted forms trade a prohibition for an alternative — both push in the same direction as the problem being fixed, from the other side. The audit's own lens should be applied to its own recommendations: does this *reduce* the number of decisions that wait on a human, or merely rename who waits?

## What this review did not do

No file outside this review was written. No mode file, AGENTS.md, snapshot, `_exclude.json`, or timer was modified; nothing was relaunched or re-approved. The three findings that need a decision rather than a wording fix are flagged above (R3, R10/R11/R12) and should not be folded into the draft silently.
