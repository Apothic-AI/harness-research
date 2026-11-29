# Using the Muse gadget SDK (Link API) to support Muse lanes in herdr

**Date:** 2026-11-24
**Question:** Can the Muse gadget SDK support Muse lanes in herdr — lanes whose agent is a Muse instance, rather than a pi/Claude/etc. CLI running in a terminal pane?
**Short answer:** Yes, in principle. The raw material exists on both sides. Directionality is a non-issue: the SDK supports both directions (Muse drives the machine via gadget commands; the machine drives Muse via the Link chat primitives). What remains is a bridge design plus, for first-class lanes, a herdr change.

## 1. The two sides

### 1.1 Muse gadget SDK / Link API

- Launched October 2, 2026 at gadgets.muse.ai. Apache 2.0, repo `facebookincubator/muse-gadget-sdk`. Two SDKs: ESP32 Device SDK and Linux Device SDK.
- Linux SDK: turns any Linux computer with Bluetooth LE into a gadget (Raspberry Pi 3B+/4/5/Zero 2 W, or any other Linux box). Install with `bash install.sh --sdk-token mgst_…`; runs as the `musegadget` service. Pairing happens in the Muse phone app (Developer mode on, Settings > Devices > Add Device, 10-minute pairing window, device shows as `MuseGadgetXXXXXX`). Every gadget needs an SDK token from gadgets.muse.ai (Account > SDK tokens).
- Muse → machine commands on a paired Linux gadget: `system.run` (shell command, returns output and exit code), `file.read` (64 KB at a time), `file.write` (64 KB at a time, replaces only when complete), `device.health` (uptime, load, memory, disk, temperature). At most four commands run at once.
- Device-side CLI (`musegadget`): `pair`, `run`, `send-user-msg`, `chat`, `voice-call`, `info`, `unpair`, `doctor`.
- Link chat primitives (as documented by the community muse-mcp project, which is built on the official SDK's exposed primitives): `send`, `ask`, `exists`, `history`, `events`, `voice`, `TTS`, `tunnel`, `link status`. These run synchronously against the paired SDK client on the host.
- `ask` returns the chat agent's actual reply, correlated over the chat's live event stream.
- Sending to a fresh UUID creates a new side chat (documented SDK behaviour). So a chat ID works as a session identity: minting a chat is spawning a lane, sending to the same ID is resuming it.
- The Link cannot enumerate, create, rename, archive, or delete chats. Those lifecycle operations need a Muse-side bridge chat executing queued requests, or the deployment lives with mint-and-forget chats.
- History returns at most the newest 50 events per call; event subscription is live-only, with no backlog. There is no unread/read state and no mark-as-read endpoint.
- The SDK is explicitly "built by hackers, for hackers, just for fun. Proceed at your own risk!" Muse gets the same access to the machine as the account it is installed for. It is not a supported production API; Meta can change it.
- Muse Home Link (context, not needed for this): Meta's own gadget, a USB-C dongle (ESP32-C5) that joins home Wi-Fi so Muse can reach TVs, speakers, lights, printers, and anything with a local HTTP API. 5,000 units made, free to US Muse subscribers while supplies last.

### 1.2 herdr harness model (from the harness research report)

- Harness support is five layers, not one adapter: detection manifest (TOML screen rules), agent identity (`Agent` enum in the Rust binary), integration (hook assets + installers into the agent's own config), self-report API, plugins (consume events/state only; they cannot declare a new harness).
- Self-report contract — the only path that needs no herdr change: every pane process inherits `HERDR_ENV=1`, `HERDR_PANE_ID`, `HERDR_BIN_PATH`, `HERDR_SOCKET_PATH`. The agent calls `herdr pane report-agent` / `report-agent-session` / `release-agent` with state `idle | working | blocked | unknown`, optional `--message` and `--seq`, `--agent-session-id` or `--agent-session-path`, and `resume_argv` after `--`. The reported label is normalised through `normalize_reported_agent_label`, which accepts an arbitrary non-empty label and only canonicalises labels it recognises.
- Full-lifecycle authority is an allow-list: `herdr:pi`, `herdr:omp`, `herdr:mastracode`, `herdr:opencode`, `herdr:kilo`, `herdr:kimi`. A new integration's reports are accepted, but a live visible blocker on screen still overrides them, and its reports do not suppress screen detection the way those six do.
- Promptability gap: `herdr agent prompt` refuses a pane whose `effective_known_agent()` is `None`. An unknown self-reported label can show state, receive waits and notifications, and restore a session, but cannot be driven by `agent prompt` until herdr knows its kind.
- A plugin cannot add a harness (no agent/manifest field in the plugin manifest). A plugin can only simulate a vendor by calling `pane.report-agent` itself, or react to state.
- Effort estimates from the report: vendor-owned self-report 0.5–2 days; screen-only harness 1.5–3 days; integration-backed 3–5 days; full-lifecycle 5–8 days; review/release overhead +1–3 days.
- Worked examples in the report: Cline (screen-only), Claude (integration), Pi (self-report plus full lifecycle), vendor-owned harness (no host change).

## 2. Directionality is a non-issue

- Muse → machine: gadget commands (`system.run`, `file.read`, `file.write`, `device.health`).
- Machine → Muse: Link chat primitives (`send`, `ask`, `history`, `events`).
- Both directions exist in the same pairing, held by one encrypted Noise session from the paired host to the Muse VM. A bridge can use both at once: prompt Muse over Link, and let Muse run commands on the lane host over gadget commands if desired.

## 3. Plausible shape (no herdr change)

- A bridge process on vici holds a herdr pane and relays: prompt goes out over Link (`send`/`ask` into the lane's Muse side chat), the reply comes back over `history`/`events`, and the bridge reports state into herdr with `herdr pane report-agent` (working on ask, done on reply, blocked on error).
- Lane identity: one Muse side chat per lane, minted as a fresh UUID. Session = chat ID. Resume = send to the same chat ID.
- This gets the lane a name and state in the herdr sidebar, waits, notifications, and session restore — the same escape hatch the vendor-owned shape uses.

## 4. Gaps and risks

1. **State is inferred, not real.** Nothing found so far says the Link exposes a turn-state signal. "Done" would mean "a reply arrived." A stall mid-turn would be invisible unless the event stream exposes more than has been verified.
2. **The `agent prompt` gate.** `herdr agent prompt` will not drive an unknown label. Prompting would go through the bridge, outside herdr's normal prompt path, until herdr adds "Muse" as a real `Agent` kind (enum, manifest, executable = the bridge command, integration target, authority lists) — the full-lifecycle shape.
3. **Chat lifecycle is not in the Link.** No enumerate/create/rename/archive/delete. Needs a Muse-side bridge chat executing queued lifecycle requests, or the deployment lives with mint-and-forget chats.
4. **Pairing and ops.** Needs Bluetooth LE on the host (unverified on vici), the Muse phone app, Developer mode, an SDK token, and a 10-minute pairing window. One pairing is one gadget identity; the `musegadget` service holds the encrypted session.
5. **Stability.** Hobbyist SDK, no support guarantees, "proceed at your own risk."
6. **Rate limits and quotas** of the Link channel are undocumented. The muse-mcp project notes per-caller rate caps are enforced by directory discipline and audit review, not in code — implying the channel itself may have limits.
7. **Identity loop.** A Muse lane's agent is the user's personal Muse — the same agent that manages herdr. The lane's capabilities are whatever that Muse chat can do, and approvals and access flow through the user's Muse runtime.
8. **Concurrency unverified.** Whether one pairing can drive many side chats concurrently, and how `ask` correlation behaves per chat, needs verification.
9. **Package surface.** The `musegadget` Python package is pip-installable (muse-mcp installs the SDK's `linux/` directory as a package), so a library API exists alongside the CLI — but its exact surface for send/ask/history/events needs reading, not assuming.

## 5. The inverse use (noted, not the ask)

Pairing vici as a gadget gives Muse direct `system.run` / `file.read` / `file.write` on vici without SSH and Tailscale in the middle. Arguably the more practical near-term use of the SDK for this setup.

## 6. Open questions for the plan

- Does vici have Bluetooth LE? (Check `hciconfig` / `bluetoothctl` / `lsusb`.)
- What exactly does the Link event stream carry — turn start/finish, errors, partial output? Read the `musegadget` source (link client / event subscription) rather than assuming.
- `ask` semantics: timeouts, correlation, what happens if the agent stalls or asks a question mid-turn?
- Verify in practice that `herdr pane report-agent` accepts an arbitrary label like `muse` on this herdr build (0.9.5).
- Can one pairing address many side chats concurrently? Any per-chat or global rate limits?
- Lane identity model: one chat per lane vs one chat multiplexed across lanes; allowlist/directory discipline for chat IDs (unlisted IDs refused).
- Bridge placement: pane process vs daemon vs herdr plugin (a plugin can call `report-agent` itself). How does the bridge learn herdr prompts — polling `herdr agent list`, socket events, or plugin event hooks (`pane.agent_status_changed`)?
- What should a Muse lane be allowed to do — the same tools as the main chat, or a scoped side chat with a standing brief?
- First-class path: what would adding "Muse" as an `Agent` kind in herdr entail (enum, manifest, executable = bridge command, integration target, authority lists), and is it worth it versus the bridge-only shape?

## Sources

- Harness research report: `/home/bitnom/Code/yellowstone/research/herdr-add-agent-harness.md` (784 lines, Yellowstone HEAD 0058015e7, herdr 0.9.5)
- Muse gadget SDK: https://github.com/facebookincubator/muse-gadget-sdk (`linux/README.md`, `linux/AGENTS.md`)
- muse-mcp (community project documenting the Link primitives): https://github.com/niclydon/muse-mcp
- Muse docs: `~/docs/devices/gadget.md` (gadget trust model), `~/docs/devices/home_link.md`
