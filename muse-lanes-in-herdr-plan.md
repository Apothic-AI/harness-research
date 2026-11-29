# Muse lanes in herdr — plan

**Date:** 2026-11-24
**Author:** `plan-muse-herdr` (assistant space worker), for `assistant-leader` and the operator
**Status:** plan for operator decision. Nothing in it is authorized to run. No BLE, pairing, install, build, test, `musegadget` run, or herdr state-changing command was performed in its making.
**Basis:** `research/muse-lanes-in-herdr.md` (findings) and `research/herdr-add-agent-harness.md` (herdr facts).
**Citation convention:** `herdr-add-agent-harness.md:NNN` cites the herdr report by its own line numbers; `muse-lanes-in-herdr.md §N` cites the findings by section; `src/...` is herdr source at the yellowstone subrepo HEAD `0058015e7` (herdr commit `501275a3`); `linux/src/musegadget/...` is Muse Linux SDK source read from upstream `main` on 2026-11-24 (source read, not executed). Inference is marked where it appears.

---

## 0. Executive summary, and two corrections to the findings

**Recommended shape: bridge-only** — a small per-lane bridge process holds a pane and self-reports to herdr with the honest label `muse-link`, driving Muse over the running `musegadget` service's Unix socket rather than opening a second Link session. No herdr change, no yellowstone change; runs on the installed `herdr 0.9.5` binary plus the installed SDK.

**First-class (a real `Agent` kind for the Link Muse) is not executable from this space**: it requires a herdr source change released by the herdr repository's owner, and nobody here can build or release it. It is a proposal (§3.3, §8), not a phase. Blocking fact: §2.

**Three checks must pass before any bridge code is written:** C1 (Bluetooth LE on vici), C2 (`herdr pane report-agent` accepts an arbitrary label on the installed 0.9.5 binary), C3 (the installed SDK's service surface matches what the bridge needs). The single shape-level **kill condition is C5** (two chats, overlapping turns). Details in §5.

**Two corrections to the findings**, offered with evidence rather than planned around:

1. **herdr already has a `muse` agent kind — but it is Muse Code, not the gadget/Link Muse.** At the yellowstone HEAD, `Agent::Muse` is a first-class kind (`src/detect/mod.rs:67`), in `ALL` (`:95`) and `SCREEN_MANIFEST_AGENTS` (`:120`), label `muse` (`:149`), executable `muse` (`:184`), process aliases `muse`/`muse-code`/`muse-cli` and `muse-bin-<digit>…` (`:224-239`), an embedded screen manifest `src/detect/manifests/muse.toml` (registered at `src/detect/manifest.rs:257`) whose comments record captures from "Muse Code 0.2.1", a sound field (`src/config/sound.rs:49,148,190`), and a docs row linking `dev.meta.ai/products/muse-code` (`docs/.../agents.mdx:54`). The findings' §4-2 and §6 read "until herdr adds 'Muse' as a real `Agent` kind": what is actually missing is a kind for the **Link** Muse; the string `muse` is already taken by a different product. This is load-bearing — a bridge reporting `--agent muse` is canonicalised to that kind (`herdr-add-agent-harness.md:180`; source `src/app/api_helpers.rs:191-201`) and inherits Muse Code's identity and screen rules (§3.2, B2).

2. **The Link exposes turn state, so "working is a guess" is narrower than findings §4-1 suggests.** The SDK's `MuseTurn` (`linux/src/musegadget/muse_turn.py`) consumes the chat event stream and yields typed `AgentStatus` (activity codes including working/responding/idle/online/…), `Reply` (streamed deltas with a `done` flag), and `TaskFinished` (terminal statuses completed/failed/errored/cancelled). Completion without a terminal status rests on explicit quiet-time heuristics (`REPLY_QUIET_S = 3.0`, follow-up `DETAIL_REPLY_QUIET_S = 30.0`, empty-answer grace `EMPTY_REPLY_GRACE_S = 1.0`). State is still inferred in those quiet cases and around acknowledgements — but it is not blind. Also, findings §1.1 lists the community muse-mcp primitives (`send`, `ask`, `history`, `events`, …); the official SDK's own surface is `LinkSession.send_chat` plus chat event subscription (`linux/src/musegadget/link_client.py`), and the installed service exposes send/subscribe over a Unix socket (`linux/src/musegadget/cli.py`, `terminal_chat.py`). The bridge should build on the official surface via the service socket, not on the community wrapper.

Both corrections are source-read facts pending live verification (C3–C5). The findings file is unchanged; this plan sits next to it.

---

## 1. Objective and non-goals

**Objective — what "Muse lanes in herdr" means concretely.** A herdr pane whose foreground process is a bridge; the bridge's agent is a Muse side chat reached over the Link; herdr's sidebar and `agent list` show the lane with a name and a state; the lane participates in waits and notifications and restores after a herdr restart; prompts typed into the pane (or sent to the bridge's own control surface) reach the chat; replies and state flow back into herdr. One lane = one chat UUID; lane names live in herdr.

**Non-goals.**

- Not building, patching, or releasing herdr or yellowstone (§2). First-class is a written proposal at most.
- Not Muse Code work — a different, already-supported product (§0 correction 1).
- Not the inverse use (pairing vici as a gadget so Muse runs `system.run`/`file.*` on it; findings §5). Noted, out of scope.
- No voice/TTS/tunnel/Home Link surface; no image or file payloads in v1.
- No chat lifecycle operations in the Link (no enumerate/create/rename/archive/delete; findings §4-3). Mint-and-forget unless the operator chooses a Muse-side lifecycle bridge chat.
- No check in this plan is executed now — §5 writes them.
- No unverified success: herdr-facing claims cite the report or source; Muse-facing claims cite the findings or the SDK source.

---

## 2. Source access and authority, per shape

A condition from overlord, and the load-bearing constraint on the whole plan.

**Verified layout (read-only):**
- `/home/bitnom/.local/bin/herdr` is the installed binary (`herdr 0.9.5`; 33,492,672-byte ELF).
- `/home/bitnom/Code/herdr` is **not** a source tree: it contains only `.pi/`, and `git -C /home/bitnom/Code/herdr remote -v` fails ("not a git repository").
- herdr's source is readable as a git subrepo at `/home/bitnom/Code/yellowstone/src/apps/herdr` (403 `.rs` files), remote `Apothic-AI/herdr`, branch `apothic-main`, commit `501275a38e7f59e1b4704d95d98fb386c6afddcb`.
- **Nothing here can build or release herdr.** That requires the repository owner's process and authority; a self-built binary would not be the installed 0.9.5. A herdr change and a yellowstone change are different authorities even though the source is nested inside the yellowstone working tree.

| Shape | Runs with | herdr change | Source needed | Release authority | Verdict |
|---|---|---|---|---|---|
| **Bridge-only** (recommended) | Installed 0.9.5 binary + installed `musegadget` service | None — self-report API only (`herdr-add-agent-harness.md:32, :507`) | None beyond the action binary | None | **Executable from here**, on operator go-ahead |
| **B2** (reuse `muse`, reserve) | Same | None, but rides existing Muse Code internals | None | None | Executable, conflation risk — sign-off only (§3.2) |
| **First-class** | Needs a new herdr binary | New `Agent` kind, built and released | `Apothic-AI/herdr`, readable in the subrepo | The herdr owner, via its release gates; not this space, not yellowstone | **Blocking fact — proposal only** |

**Blocking fact, stated plainly:** first-class support for the Link Muse cannot land without a change nobody here can make. It is specified (§3.3) and priced (§8) as a *proposal to the herdr owner*, routed through overlord via `assistant-leader`. It is not a phase of this plan. Implementation of anything in this plan likewise routes to overlord through `assistant-leader`; this document authorizes nothing.

---

## 3. The shapes, costed and contrasted

### 3.1 Bridge-only (no herdr change)

**What it buys:** sidebar name and state, waits, notifications, and session restore via self-reported `resume_argv` (`herdr-add-agent-harness.md:199-202, :640`) — the vendor-owned escape hatch, documented for agents not in herdr at all (`:32, :507`).

**What it costs:** the bridge software (§8 line items L1–L6), the pairing/ops burden (findings §4-4), and the discipline in §4 (label, chat identity, fail-safe states).

**What it cannot do:** `herdr agent prompt` will not drive it — an accepted arbitrary label leaves `effective_known_agent()` as `None`, and prompt delivery refuses that (`herdr-add-agent-harness.md:206, :210`). Prompts arrive via the pane TTY or the bridge's own control surface instead. It gets no `herdr agent start` kind and no full-lifecycle authority (`:192`); with no screen manifest for its label there is nothing to clobber, and the bridge renders no blocker phrases (§4.4).

**What would have to change in herdr:** nothing.

### 3.2 B2 — reuse the `muse` label (a bridge-only variant, in reserve)

Reporting `--agent muse` canonicalises to `Agent::Muse` (Muse Code). If the bridge also presents itself as the foreground Muse process — the `HERDR_AGENT` hint (`src/platform/mod.rs:723-729`, consumed by `live_runtime_agent`/`runtime_hosts_agent`, `src/app/agents.rs:431-451`) or a `muse-bin-<digit>` process name (`src/detect/mod.rs:224-239`) — then `herdr agent prompt` can pass validation and type text+Enter into the pane, which the bridge reads from its TTY (`herdr-add-agent-harness.md:297`). **Buys:** herdr-native programmatic prompting with no herdr change. **Costs:** the pane wears Muse Code's screen rules — a live `visible_blocker` from `muse.toml` can override the bridge's truthful reports (`herdr-add-agent-harness.md:§1.4` arbitration; source `src/terminal/state.rs:2215-2226`); `herdr agent start muse` launches the wrong program; sidebar, sound and identity read "Muse Code"; and the mechanism leans on validation internals that can change without notice. **Recommendation:** reserve only, gated by check C5b and explicit operator sign-off. Not the default.

### 3.3 First-class (specification for the herdr owner)

A new kind for the Link Muse (touchpoint map: `herdr-add-agent-harness.md:§4`):

- `src/detect/mod.rs`: new enum variant (proposed `MuseLink`), `ALL`, `agent_label` = `muse-link`, `interactive_agent_executable` = the bridge command, `lookup_agent` alias for the bridge binary; deliberately **not** in `SCREEN_MANIFEST_AGENTS` (hook-only, like Omp/Mastracode) so screen rules cannot fight self-reports.
- Authority: decide `full_lifecycle_hook_authority` membership (likely yes, so reports win arbitration); no `IntegrationTarget` (nothing to install into a vendor config); no native resume entry (self-reported `resume_argv` already covers restore).
- Data/docs: optional sound field; docs row plus `ja`/`zh-cn` parity; tests per the report's list; release gates unaffected if no manifest (`herdr-add-agent-harness.md:515` onward).

**Buys over bridge-only:** honest `agent prompt` (still text+Enter into the TTY), `herdr agent start`, first-class config/sound treatment. **Costs:** the estimate in §8 plus review/release overhead (`herdr-add-agent-harness.md:600`), and decisively the release authority in §2. **Cannot:** be executed from this space.

### 3.4 Recommendation and staging

**Recommend bridge-only, honest label `muse-link`.** Reasons: (a) everything in the objective except herdr-native prompting is reachable with zero herdr changes; (b) prompt delivery has a working substitute (type into the pane; a per-lane control socket; optionally a herdr plugin later — plugins can call `report-agent` themselves and consume `pane.agent_status_changed`, `herdr-add-agent-harness.md:222-227, :231`, but cannot declare a harness); (c) the hobbyist SDK risk stays contained in one local process; (d) first-class is blocked by release authority anyway, so ordering it first would be a wish.

**Staging:** bridge first. **Promotion criterion for first-class:** herdr-native prompt delivery becomes a hard requirement the bridge's own prompt surface cannot satisfy, **and** the herdr owner accepts the specification. If neither holds, bridge-only remains the shape. B2 is not on the promotion path; it is a fallback within bridge-only.

---

## 4. Bridge design (bridge-only, `muse-link`)

### 4.1 Process placement

One bridge process per lane, as its pane's foreground process. It is a **client of the running `musegadget` service's Unix socket** (`config.socket_path()`), not a second Link client: the service remains the single paired entity that owns the Link, its per-VM bearer, token rotation, and reconnect/backoff behaviour (`linux/src/musegadget/service.py`). Socket protocol as read from `cli.py` and `terminal_chat.py`: send `{"message", "session_id"[,"wait"]}`, and `{"op":"subscribe_chat"[,"session_id"]}` which answers `ready` and streams NDJSON chat events; the bridge filters events to its own chat UUID. `MuseTurn` is importable and event-driven, so the bridge reuses it for turn tracking. A herdr plugin is not needed for v1; it is a possible later surface (prompting, status) and never the harness (`herdr-add-agent-harness.md:231`). A per-host daemon is only warranted if C4 shows the service cannot serve multiple socket clients; decide after C4, not before.

### 4.2 Prompt intake and association

- **Human:** the bridge reads its pane's TTY (line input; the `terminal_chat.py` pattern).
- **Programmatic:** a per-lane Unix socket and/or a `muse-link send <lane> "text"` CLI.
- **No herdr polling.** The bridge does not poll `herdr agent list`, subscribe to socket events, or install plugin hooks to learn it has been prompted — with a `muse-link` label herdr never delivers prompts to it (that is the deal of bridge-only), so the prompt surface is the bridge's own. This answers findings §6's placement question directly: polling is unnecessary in the recommended shape.
- Every prompt is journaled before it is sent; a send is attempted once and never auto-resent (matching `terminal_chat.py`'s "may not have been sent; it will not be resent" discipline).

### 4.3 Reporting to herdr

Illustrative call (an interface example, not a patch):

```
herdr pane report-agent --pane "$HERDR_PANE_ID" --source herdr:muse-link \
  --agent muse-link --state working --seq "$N" --message "sent, awaiting acknowledgement" \
  --agent-session-id "$CHAT_UUID" -- muse-link --chat "$CHAT_UUID"
```

Gated on `HERDR_ENV=1` and the pane/socket environment (`herdr-add-agent-harness.md:§1.4`; parameter schema `src/api/schema/panes.rs:405-422`). `--seq` is monotonic per lane. `--agent-session-id` is the chat UUID; `resume_argv` rules apply (plain command name, no apostrophes/control characters, ≤64 args, ≤8 KiB; `herdr-add-agent-harness.md:199`). On graceful exit the bridge calls `herdr pane release-agent`.

### 4.4 State model

| herdr state | Bridge reports it when | Evidence |
|---|---|---|
| `working` | A prompt is accepted for sending until the turn completes; includes "awaiting acknowledgement" and queued follow-ups. | Send response binding the user message; `MuseTurn.busy` or non-terminal statuses |
| `idle` | The turn is complete: all replies done, not busy, and either a terminal task status or the quiet periods elapsed. | `MuseTurn.complete(now)` semantics; idle/online activity status |
| `blocked` | The lane needs the operator: service socket unreachable, unpaired/auth failure, or repeated send failures. | Socket/CLI error text; service `link.unpaired` handling |
| `unknown` | The truth is genuinely unknown: unconfirmed send, stream close mid-turn, the 15-minute tracking timeout, or reconnect in progress. | Unconfirmed/partial signals (`terminal_chat.py`); TURN_TIMEOUT pattern |

**Where `working` is a guess, not a fact:** (1) from send until the service confirms/binds the user message; (2) whenever completion rests on quiet-time heuristics rather than a terminal `task.status`; (3) while queued. **Where `idle` would be a guess:** after a reattach with no in-flight evidence — report `unknown` until a status or quiet sequence proves otherwise (C4 records whether subscribing to an idle chat yields any status at all). **Fail-safe rules:** never report `idle` without a completion signal or an idle status; never auto-approve anything (approvals happen in the Muse app and are invisible to the Link — findings §4-7); never omit `--session-id` (omitting it targets the operator's **main** chat — `cli.py` help; §4.5); unconfirmed send ⇒ `unknown`, never a retry loop. **Lane capacity is capped by check C6.**

### 4.5 Lane identity

One chat UUID per lane, minted by sending to a fresh UUID ("a new id starts one"; findings §1.1) and kept in a local registry with an allowlist; the bridge refuses any session id outside its registry (directory discipline; findings §4-6, §6). Persist lane name ↔ chat UUID ↔ pane id under `$XDG_STATE_HOME/muse-link/`. Names live in herdr (`herdr agent rename`), not in Muse; there is no chat rename in the Link (findings §4-3). Lanes never share a chat. Mint-and-forget is the default; a Muse-side lifecycle bridge chat (a member of the account executing queued rename/archive requests) is an operator option, not a Link capability.

### 4.6 Resume semantics

`resume_argv = muse-link --chat <uuid>`. After a herdr restart, the bridge reattaches to the same chat id, re-subscribes via the service, re-reports the session, and starts `unknown` (reconnecting), settling only on evidence. The subscription is live-only and history is bounded (findings §1.1: ≤50 events per call, no backlog), so replies produced while the pane was down are recovered best-effort from history if exposed, else visibly missed; that limitation is documented, not papered over. No prompt is ever auto-replayed on resume.

### 4.7 Error, stall, and concurrency behaviour

- **Link/service down:** the service reconnects with its own exponential backoff (`service.py`); the bridge reports `blocked` with a message ("musegadget service unreachable" / "Muse unpaired — re-pair required") and keeps retrying locally.
- **Unconfirmed send / partial answer:** `unknown`/`working` as in §4.4; the notice is surfaced in the pane.
- **Stall:** after the tracking timeout (the SDK's terminal chat uses 15 minutes) stop tracking and report `unknown` with a message; replies that arrive later still render.
- **Concurrency:** one in-flight turn per lane (serial queue; `expect_follow_up` for queued follow-ups). Across lanes, C5/C6 decide how many concurrent chats one pairing sustains. If the VM serializes turns, lanes still report truthfully (queued = `working`); throughput is simply lower.
- **Caller view when the bridge itself dies:** herdr keeps the last report until something refutes it; the bridge's exit path calls `release-agent` when possible. Not perfect — listed in §7.

## 5. Verification plan — the gaps as checks

Legend: **[R]** read-only; **[L]** local write (scratch pane or local socket, reversible, no BLE); **[G]** needs a paired gadget; **[O]** needs the operator present (pairing, unpairing, decisions). Ordered cheapest-first. Each check names the decision it unlocks and what result would change the plan.

> **Kill condition (single): C5.** If one pairing cannot carry two chats with overlapping turns without cross-talk or refusal — and no serialization workaround preserves per-lane identity — then bridge-only for Muse *lanes* is dead. Stop and re-scope with overlord; do not patch around it. (C2 is the prerequisite kill for the honest label only: its failure forces B2 or first-class, both with their own costs.)

**C1. Bluetooth LE on vici [R].** `rfkill list bluetooth`; `lsusb | grep -i blue`; `bluetoothctl list` (query only, no scan/pair). Unlocks: whether Phase 0 can pair on vici at all (findings §4-4, §6). Falsifier: no controller → dongle + authorization, or another host; changes cost, not shape.

**C2. Arbitrary-label acceptance on the installed binary [L].** In a scratch pane: `herdr pane report-agent --pane <id> --source herdr:muse-link --agent muse-link --state working --message test`; read back with `herdr pane get` / `herdr agent list`; repeat with `--agent muse` to observe canonicalisation to Muse Code; then `herdr agent prompt --pane <id> --text hi` (expect refusal for `muse-link`: `effective_known_agent()` gate, `herdr-add-agent-harness.md:206`); then `herdr pane release-agent`. Unlocks: bridge-only with an honest label exists on 0.9.5 (source predicts acceptance, `:180`; the binary is the authority). Falsifier: rejection or no sidebar identity → honest bridge-only is dead; only B2 or first-class remain.

**C3. Installed SDK surface and version pin [R].** Locate the installed package/service from the `install.sh` layout and read `service.py` (socket protocol, socket path, backoff, unpaired handling), `cli.py` (`send-user-msg` + `--session-id`/`--wait`, partial/unconfirmed semantics), `terminal_chat.py` (`subscribe_chat`, `MuseTurn`, TURN_TIMEOUT), `muse_turn.py` (typed events, quiet heuristics), `link_client.py` (Outcome, constants). Compare with the upstream `main` read in Appendix A. Unlocks: the bridge's protocol and state mapping match the installed version; if `subscribe_chat`/`wait` are absent (the code says "Service does not support terminal chat; update and restart it"), re-plan the client surface before coding.

**C4. Live single-chat round trip [G][O].** Pair per findings §1.1 (Developer mode, SDK token, 10-minute window), start the service, then from a second process: `subscribe_chat` on a fresh session id; send one message; observe acknowledgement, status events, deltas, completion; then a follow-up into the same chat. Also subscribe to an idle chat and record whether any status arrives (decides the reattach-to-idle question in §4.4). Unlocks: the state-mapping table becomes measured fact. Falsifier: no per-chat observability over the socket → bridge cannot derive state; re-plan (daemon reading Link directly) or stop.

**C5. Kill check — two chats, overlapping turns [G][O].** Drive chat A; while A is `working`, drive chat B; verify both complete with correctly correlated replies; follow up into each; repeat once with a queued second message on A. **Hard fail:** the pairing refuses a second concurrent chat, or replies cross chats/lanes, with no serialization workaround that keeps A and B distinct. On hard fail: stop, re-scope with overlord. On pass: multi-lane is viable; C6 sets the cap.

**C6. One pairing to many chats, rate behaviour [G][O].** N = 3–5 chats, paced sends; watch for refusals, `partial` (exit 3), unconfirmed sends, or service backoff. Unlocks: maximum lanes and queue policy. Result changes plan: cap N and set pacing; if refusals begin at N=2, revert to C5's serialization workaround.

**C7. Lane identity and blast-radius discipline [L][G for the live half].** Verify a fresh UUID starts a side chat and that omitting `--session-id` targets the main chat (must never happen from the bridge); verify the registry/allowlist refuses unknown ids (`_SESSION_ID_RE`; findings §4-6). Unlocks: identity model and the identity loop's blast radius (findings §4-7). Result changes plan: if side chats cannot be created freely, fall back to scoped chats with a standing brief (§9.2).

**C5b (reserve, only if B2 is considered).** Report `--agent muse` from a bridge that sets `HERDR_AGENT=muse`; check whether `herdr agent prompt` accepts and whether the bytes arrive on the pane's stdin. Mechanically source-derived (§3.2); operator sign-off required regardless.

**C8 (deferred, first-class only).** `herdr agent prompt` against a `muse-link` kind and `herdr agent start muse-link`: requires a herdr binary the owner builds and releases; not runnable here.

---

## 6. Phases with acceptance criteria and stop conditions

**Phase 0 — Gates and decisions.** Goal: run C1–C4 and C7's read-only half; operator answers §9. Acceptance: C2 verifies the honest label; C3 pins the SDK surface; C4 completes one live round trip; BLE present or a dongle authorized; decisions recorded in a dated note. Stop: C2 fails → re-plan (B2/first-class); C4 fails → stop; no BLE/token/operator → park with the reason recorded.

**Phase 1 — Spike (one lane, one chat, state visible).** Goal: bridge in a pane; a prompt typed into the pane reaches Muse; the reply renders; herdr shows `muse-link` and `working → idle` around the turn; `blocked` shows when the service is stopped. Acceptance: an observer who is not the implementer creates the lane, prompts it, sees the reply, and sees correct state in `herdr agent list` at each step; stopping the service shows `blocked` within the retry window; restarting it recovers. Stop: state transitions unreliable or replies not correlated by simple inspection → stop; the lane's value is truthful state plus prompting, and without it the spike has no thesis.

**Phase 2 — Bench (restart and resume).** Goal: the pane survives a herdr restart via `resume_argv`; the bridge reattaches to the same chat; no prompt replay; missed replies documented. Acceptance: restart the herdr session (or server) with the lane present; observe reattach; prompt again; same chat id in the registry and in `--agent-session-id`. Stop: resume duplicates prompts, loses chat identity, or reports `idle` without evidence → stop and re-plan §4.6 before adding lanes.

**Phase 3 — Multi-lane.** Goal: 2–3 lanes from C5/C6; per-lane waits/notifications. Acceptance: concurrent prompts without cross-talk; `agent wait` per lane resolves with the right state; per-lane journals independent. Stop: C5 hard fail (kill condition) or rate refusals serialization cannot absorb → cap lanes and document, or stop.

**Phase 4 — Documentation and handoff.** Goal: an operator runbook — pair/unpair, token rotation, starting lanes, reading state, recovery from `blocked`, registry/allowlist, known limits (live-only events, ≤50-event history, quiet heuristics, mint-and-forget), rollback. Plus, only if §9.4 says pursue: the first-class proposal package (spec + rationale + judgement cost) routed to overlord → herdr owner; no patch is produced here. Acceptance: a second operator pairs, runs, resumes, and rolls back using only the runbook.

## 7. Risks and rollback

| Risk | Mitigation | Rollback / exit |
|---|---|---|
| Hobbyist SDK: "built by hackers… proceed at your own risk"; Meta can change it (findings §1.1, §4-5) | Pin the installed SDK version; bridge depends only on the local socket; no herdr coupling | Stop lanes; unpair; herdr untouched — nothing to roll back there |
| Identity loop: the lane's agent is the same personal Muse that manages herdr; approvals flow through the user's runtime (findings §4-7) | Operator-scoped side chats + standing brief (§9.2); never auto-approve; one chat per lane; journal every prompt | Disable lanes; chats remain in the account (mint-and-forget); document quieting/archiving in the app |
| Rate-limit opacity (findings §4-6) | Conservative pacing; per-lane queue; C6 cap; watch `partial`/refusals | Lower N to 1; if refusals persist, stop and re-plan |
| Pairing/ops cost: BLE + app + 10-minute window + token (findings §4-4) | Runbook; one-time setup; the token stays in the service config — the bridge never reads credentials (mirroring `terminal_chat.py`) | Unpair; lanes show `blocked`; re-pair per runbook |
| Muse Code conflation (B2) | Default is the honest label; B2 only by explicit sign-off after C5b | Change the reported label back; `release-agent` |
| Unconfirmed sends / stream loss | Send-once; unconfirmed ⇒ `unknown`; journal; no auto-resend | Operator decides to resend manually |
| Live-only subscription, bounded history (findings §1.1) | Document the gap; reattach reports `unknown` until evidence | If unacceptable, re-scope (e.g. history via the account API — new work) |
| Bridge pane death leaves a stale state | `release-agent` on exit; optional supervisor | Restart the pane; correct state on the next report |

## 8. Effort

All figures are **engineering-judgement estimates, not measured from commit history** (matching `herdr-add-agent-harness.md:604`). They are not a bid.

Herdr-side rungs from the report's ladder (`herdr-add-agent-harness.md:596-600`), as they apply here:

| Work | Effort | Notes |
|---|---|---|
| Vendor-owned self-report interaction (the herdr side of the bridge) | 0.5–2 days | Report calls + env gating + validation with `pane get`/`agent list` (`:596`). No herdr code. |
| First-class kind (proposal only) | 2–4 days + 1–3 release overhead | Smaller than the screen-only rung (`:597`) because no manifest/catalog is needed — but it is blocked by release authority (§2). Not executable here. |

Bridge line items (this plan's own work, separate from the rung above):

| # | Item | Effort |
|---|---|---|
| L1 | Service-socket client: connect, send, `subscribe_chat`, reconnect/backoff, partial/unconfirmed handling | 1–2 d |
| L2 | Turn tracking + state mapping (reuse `muse_turn` if importable; else implement) | 0.5–1 d |
| L3 | herdr integration: `report-agent` with seq/session/resume, `release-agent`, env gating | 0.5–1 d |
| L4 | Pane presence: status rendering (avoiding manifest blocker phrases), TTY input, per-lane socket, queue | 1–2 d |
| L5 | Lane registry/allowlist, minting, journals, operator CLI | 0.5–1 d |
| L6 | Tests (synthetic event streams), bench scripts, runbook | 1–2 d |
| — | **Bridge subtotal** | **4.5–9 d** |
| — | Verification C1–C7 including one operator pairing session | 1–2 d |

## 9. Decisions wanted from the operator

1. **Shape:** bridge-only with the honest label `muse-link` (recommended); or B2 (sign-off + C5b); or stop and pursue only first-class via overlord (the blocking fact applies).
2. **Scope of a Muse lane:** the same powers as the main chat, or a scoped side chat with a standing brief (recommended: scoped, written brief, no auto-approvals — this bounds the identity loop).
3. **Chat lifecycle:** mint-and-forget chats with herdr-held names (recommended for v1), or a Muse-side lifecycle bridge chat for rename/archive.
4. **First-class:** pursue at all? If yes, it becomes a proposal package to overlord → the herdr owner; no implementation work in this space.

## Appendix A — Sources read, and what was not done

**Read (all read-only):** the two research files in full. herdr source at yellowstone HEAD `0058015e7` (subrepo commit `501275a3`): `src/detect/mod.rs`, `src/detect/manifests/muse.toml`, `src/detect/manifest.rs`, `src/config/sound.rs`, `src/api/schema/panes.rs`, `src/app/api/panes.rs`, `src/app/api/agents.rs`, `src/app/agents.rs`, `src/app/api_helpers.rs`, `src/terminal/state.rs`, `src/platform/mod.rs`, plus `docs/.../agents.mdx`. Muse Linux SDK upstream `main` (2026-11-24): `linux/src/musegadget/{link_client,muse_turn,service,cli,terminal_chat,server_hosts}.py` and the repo tree (paths only). `/home/bitnom/Code/herdr` verified empty/non-repo; `musegadget` is not installed locally at planning time (so all SDK statements are source reads, not local execution).

**Not done:** no installs, builds, test runs, BLE commands, pairing, `musegadget` runs, herdr state-changing commands, or `git fetch`/`gc`/`worktree`; no writes outside this space except this plan and the research directory.

**Inference marks:** the effects of label choice on state arbitration and screen rules for the bridge pane; B2's mechanical promptability (source-derived, pending C5b); every effort number.
