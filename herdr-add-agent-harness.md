# Adding a new agent harness to herdr

**Subject:** herdr, the terminal workspace manager for coding agents, and what its code requires
before it can drive an agent CLI it does not already know.

**Read at:** yellowstone `HEAD = 0058015e716a49d1ba0739a25982b08c824777b7`
(`git -C /home/bitnom/Code/yellowstone rev-parse HEAD`, 2026-11-23 05:59:01 -0500).

**herdr source inside that HEAD:** a git subrepo, not a plain directory.
`src/apps/herdr/.gitrepo` records `remote = https://github.com/Apothic-AI/herdr`,
`branch = apothic-main`, `commit = 501275a38e7f59e1b4704d95d98fb386c6afddcb`,
`parent = 60a7a50a4784462a90ebc66854ae65a6b7d7fb12`. The crate version is `0.9.5`
(`src/apps/herdr/Cargo.toml:3`). The installed binary on this machine reports `herdr 0.9.5`
(`/home/bitnom/.local/bin/herdr`). The changelog points releases at `herdrdev/herdr`
(`src/apps/herdr/CHANGELOG.md:7`); YellowStOne carries an Apothic fork/branch of it.

Everything below cites the source at that HEAD. No build, test, install, or state-changing herdr
command was run; the read-only commands I relied on are in the appendix.

---

## 0. The map: where harness support actually lives

This is the first finding, because it determines the shape of every other answer. Harness support
is not one adapter file. It is five layers, only two of which are compiled into the binary:

| Layer | Where it lives | Can it be added without shipping a new herdr binary? |
| --- | --- | --- |
| **Detection manifest** (screen rules) | `src/detect/manifests/*.toml`, embedded via `include_str!` (`src/detect/manifest.rs:240-263`) and also published as a remote catalog | Yes for *existing* agents: remote manifests are fetched and hot-reloaded (`src/detect/manifest_update.rs:168`, `:235`). No for a *new* agent: the catalog parser drops ids that `parse_agent_label` does not know (`src/detect/manifest_update.rs:349-366`). |
| **Agent identity** (enum, aliases, executable, process matching) | `src/detect/mod.rs:43-243` | No — compiled. |
| **Integration** (hook assets + installers into the agent's own config) | `src/integration/` and `src/integration/assets/<agent>/` | No — compiled assets and installer code. |
| **Self-report API** (agent reports its own state/session) | `pane.report_agent*` / `pane.release_agent`; CLI `herdr pane report-agent` | Yes — this is the vendor-owned path, documented for agents that are not in herdr at all (`docs/next/website/src/content/docs/add-herdr-support.mdx:17-100`). |
| **Plugins** (consume events, render UI, react to state) | `herdr-plugin.toml` + CLI/socket | Yes, but plugins **consume** harness state; they cannot declare a new harness (see §1.5). |

Two consequences worth stating up front:

1. **A vendor can make its agent a first-class citizen without touching herdr** — state, name,
   notifications, `agent wait`, and native resume — by calling `herdr pane report-agent` from
   inside the agent (`add-herdr-support.mdx:17-100`). This is the cheapest possible "support".
2. **A harness that herdr itself should recognise** (foreground-process detection, screen rules,
   `herdr agent start`, integration install, resume on restore, sidebar/config treatment) needs
   changes in the Rust binary. That is the bulk of this report.

### 0.1 What is *not* in the yellowstone checkout

- **Installed plugins** live outside the repo: `~/.config/herdr/plugins/` (config + GitHub
  installations), `~/.config/herdr/plugins.json` (15 installed entries, including `Unblock`),
  and `~/.local/state/herdr/plugins/` (runtime state). Only two plugin sources are in-tree:
  `src/herdr-plugins/unblock/` and `src/herdr-plugins/herdr-voice-linux/`.
- **The docs site** source is in-tree (`src/apps/herdr/docs/next/website/src/content/docs/`), but
  deployment is external: a push that touches `src/detect/manifests/**` or `distribution/**`
  triggers a Cloudflare Pages build (`.github/workflows/website-deploy.yml:10-16,28-31`).
- **The published detection catalog** is served at `https://herdr.dev/agent-detection/index.toml`
  (`src/detect/manifest_update.rs:16`); its source is `distribution/agent-detection/`
  (`scripts/agent_detection_manifest_check.py:16`) and publishing is gated by CI
  (`--require-published` in `.github/workflows/distribution.yml:70`; `--require-all-published`
  in `.github/workflows/release.yml:224`).
- **Upstream herdr** is `herdrdev/herdr` per the changelog; the checkout is an Apothic branch.

So: "add a harness to herdr" can mean a vendor-side integration (no herdr change), a
manifest-and-enum change (herdr change, released with the binary), or a full integration
(herdr change plus an installer that mutates the agent's config). The rest of this report
scopes all three.

---

## 1. The adapter contract

### 1.1 The detection manifest — the data half of a harness

A harness that herdr reads from the screen is described by one TOML file. The schema is
`AgentManifest` at `src/detect/manifest.rs:139-150`; both the manifest and every rule/gate reject
unknown keys (`#[serde(deny_unknown_fields)]`, same lines), so this is a closed schema.

Manifest fields:

| Field | Type | Meaning | Source |
| --- | --- | --- | --- |
| `id` | string | Must equal the canonical agent label returned by `agent_label`; the loader re-parses it (`parse_agent_label`) and drops mismatches | `src/detect/manifest.rs:141-142`, `:394-398` |
| `version` | dotted numeric | Manifest version, compared numerically; used by remote updates | `src/detect/manifest_update.rs:22-47` |
| `min_engine_version` | u32 | Minimum detection-engine version; the engine is at version 3 | `src/detect/manifest.rs:144`; `src/detect/manifest_update.rs:15` |
| `updated_at` | timestamp | Informational | `src/detect/manifest.rs:145-146` |
| `aliases` | string list | Extra names accepted for the agent (e.g. `herdr:pi` in `src/detect/manifests/pi.toml:5`) | `src/detect/manifest.rs:147-148` |
| `rules` | rule list | The state machine | `src/detect/manifest.rs:149-150` |

Rule fields (`ManifestRule`, `src/detect/manifest.rs:153-182`):

| Field | Meaning |
| --- | --- |
| `id` | Rule name, surfaced in `herdr agent explain` |
| `state` | `idle` / `working` / `blocked` / `unknown` (`ManifestState`, `:216-231`) |
| `priority` | Higher wins when several rules match (`:160-161`) |
| `region` | Which slice of the screen to evaluate; default `whole_recent` (`:162-163`, `:233-235`) |
| `visible_idle`, `visible_blocker`, `visible_working` | Publish the match as live chrome, not scrollback. `visible_blocker` can override a hook-reported state (§2.4) |
| `skip_state_update` | Use the screen only for identification, not state (used for transcript viewers) |
| `all`, `any`, `not` | Boolean gates (`ManifestGate`, `:184-197`) |
| `contains`, `regex`, `line_regex` | Matchers; `line_regex` is anchored per line, plain `regex` runs over the region |

Regions are a fixed grammar validated by `scripts/agent_detection_manifest_check.py:34-42`
(`whole_recent`, `bottom_lines(N)`, `bottom_non_empty_lines(N)`, `top_non_empty_lines(N)`,
prompt-box markers, `osc_title`, `osc_progress`, etc.). Limits are hard-coded:
128 rules, gate depth 8, 512 gates, 1024 matchers, 512 matcher chars
(`src/detect/manifest.rs:268-273`).

Registration is two places:

- `BUNDLED_MANIFESTS` in `src/detect/manifest.rs:240-263` — the embedded table.
- The published catalog `distribution/agent-detection/index.toml` — the same agents, published so
  remote updates can target them (`distribution/agent-detection/index.toml:1-...`).

But a manifest alone is inert: the cache is built by iterating
`Agent::SCREEN_MANIFEST_AGENTS` (`src/detect/manifest.rs:324-331`). An agent missing from that
const never loads its manifest, even if the TOML is embedded.

### 1.2 The `Agent` enum — identity in the binary

`Agent` is a closed enum of 24 variants (`src/detect/mod.rs:43-69`) with three semantic lists:

- `ALL` — every agent (`:71-96`).
- `SCREEN_MANIFEST_AGENTS` — the 22 agents that have screen manifests (`:98-121`). The other two,
  `Omp` and `Mastracode`, deliberately have no screen manifest; the test at `:1130-1136` asserts
  Mastracode is hook-authority-only.
- The per-agent match arms: `agent_label` (`:124-150`), `interactive_agent_executable`
  (`:153-186`), `lookup_agent` (`:198-243`).

`lookup_agent` is where process detection is defined. It matches the process basename against
aliases (`"claude" | "claude-code"`, `"kiro" | "kiro-cli"`, …), so a new harness must add its
binary names here. There is also wrapper handling for `node`/`bun`-launched agents, currently
allow-listed to `Qwen | Cline | Letta` (`src/detect/mod.rs:398-411`), and a generic
`HERDR_AGENT=<label>` environment hint for sandbox wrappers (`src/platform/mod.rs:723-729`,
used by `live_runtime_agent` at `src/app/agents.rs:442-451`).

### 1.3 `IntegrationTarget` — the installer half

An integration is a hook asset installed into the agent's own config. It is a second closed enum:

- `IntegrationTarget` has 17 variants (`src/api/schema/integrations.rs:30-50`, `ALL` at `:52-72`).
- Label and command mapping live in `src/integration/registry.rs:7-78` (e.g. `AntigravityCli` →
  `"antigravity-cli"` label, `"agy"` command).
- Platform support is a separate allow-list (`registry.rs:83-108`); availability checks command
  presence on `PATH` (`registry.rs:110-118`).
- Install/uninstall dispatch is a big `match target` (`src/integration/actions.rs:92` onward for
  install, `:330` onward for uninstall).
- Per-harness install paths and results are structs in `src/integration/types.rs` (e.g.
  `ClaudeInstallPaths` at `:3-7`, `CodexInstallPaths` at `:10-15`).
- Per-harness config directories and env overrides are in `src/integration/env.rs:9-27`
  (`CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `KIMI_CODE_HOME`, …).
- Hook assets are `src/integration/assets/<agent>/herdr-agent-state.sh` and `.ps1` (for Claude:
  `src/integration/assets/claude/herdr-agent-state.sh:1-5` records the integration id and version).
- The CLI parses targets by hand (`src/cli/integration.rs:144-190`) and prints the list in help
  text (`:200+`).

One nuance: **Letta is an experimental integration** that is deliberately not in
`IntegrationTarget`; it is a separate `IntegrationCommandTarget::Letta` arm
(`src/cli/integration.rs:139,163`) with its own install function
(`src/integration/targets.rs:1162`). The comment at `src/integration/types.rs:120-123` says why:
the client endpoint enum is frozen. So there are two supported shapes for a new integration —
a builtin target, or a CLI-only experimental one.

### 1.4 The self-report contract — no herdr change

This is the only path a third-party vendor can use without a herdr release. The contract is
small and fully public:

**Environment inherited by every pane process** (`src/integration/env.rs:9-11`, `:29-32`):
`HERDR_ENV=1`, `HERDR_PANE_ID`, `HERDR_BIN_PATH`, `HERDR_SOCKET_PATH`. The docs table is
`add-herdr-support.mdx:21-33`.

**Reports** (`herdr pane report-agent` / `report-agent-session` / `release-agent`,
`src/cli/pane.rs:386-405`; params `src/api/schema/panes.rs:405-422`, `:425-435`, `:500+`):

- state: `idle | working | blocked | unknown`, optional `--message`, optional `--seq`
- session: `--agent-session-id` or `--agent-session-path`
- resume: `resume_argv` after `--` (first word a plain command name)
- release: `pane.release_agent`

**Server handling:** `handle_pane_report_agent` (`src/app/api/panes.rs:1554`),
`handle_pane_report_agent_session` (`:1654`), `session_verified` (`:1599`),
`report_agent_resume` (`:1723`). The reported label is normalised through
`normalize_reported_agent_label`, which **accepts an arbitrary non-empty label** and only
canonicalises labels it recognises (`src/app/api_helpers.rs:191-201`).

**Arbitration:** the report becomes `HookAuthority` on the terminal (`src/terminal/state.rs:708`).
Whether it wins depends on two things:

- `hook_authority_is_effective` (`:2169-2174`): a full-lifecycle authority is only effective while
  the detected foreground process still matches it; any other source is always effective.
- `visible_blocker_overrides_hook` (`:2215-2226`): a live visible blocker on screen overrides a
  non-blocked hook report, unless the source has full-lifecycle authority
  (`full_lifecycle_hook_authority`, `src/detect/mod.rs:330-340`).

Full-lifecycle authority is an allow-list: `herdr:pi`, `herdr:omp`, `herdr:mastracode`,
`herdr:opencode`, `herdr:kilo`, `herdr:kimi` (`src/detect/mod.rs:330-340`). A new integration's
reports are accepted, but screen blockers still override them, and its reports do not suppress
screen detection the way those six do. `session_identity_only_integration`
(`src/detect/mod.rs:342-351`) is the opposite list: integrations that only report sessions and
leave state entirely to the screen (Hermes, Qwen, Letta, Antigravity).

**Resume from self-report:** `resume_argv` is validated (`src/agent_resume.rs:58-103`: plain
command name, no apostrophes/control chars, ≤64 args, ≤8 KiB) and stored only if the reporter
already holds the pane (`src/app/api/panes.rs:1723-1755`, `resume_not_accepted` otherwise). It is
persisted per pane (`src/persist/restore.rs:457-458`, `:542-603`) and restored on restart — so a
vendor-owned agent can resume without herdr knowing it.

**What self-report does *not* buy:** `herdr agent prompt` refuses a pane whose
`effective_known_agent()` is `None` (`src/app/api/agents.rs:178`; note `effective_known_agent` is
just `effective_agent_label().and_then(parse_agent_label)`, `src/terminal/state.rs:2189-2192`).
So an unknown self-reported label can show state, receive waits and notifications, and restore a
session, but cannot be driven by `agent prompt` until herdr knows its kind. I mark the
promptability gap as a real limitation, not an oversight claim: it follows directly from the
`effective_known_agent` gate.

### 1.5 The plugin contract — consumer, not provider

A plugin is a directory with `herdr-plugin.toml`. The manifest schema is `RawPluginManifest`
(`src/app/api/plugins/manifest.rs:15-33`): `id`, `name`, `version`, `min_herdr_version`,
`description`, `platforms`, `[[build]]`, `[[startup]]`, `[[actions]]`, `[[events]]`, `[[panes]]`,
`[[link_handlers]]`. Event hooks are `on` + `command` (`manifest.rs:64-68`).

The plugin API is the entire herdr CLI/socket — there is no separate SDK
(`docs/next/website/src/content/docs/plugins.mdx:23`). Harness-relevant events include
`pane.agent_status_changed` (`src/api/schema/events.rs:75-80`), emitted from the app
(`src/app/api.rs:729`) and dispatched to hooks by `run_plugin_event_hooks`
(`src/app/api/plugins/runtime.rs:203`, called at `src/app/api.rs:799`).

The in-tree `unblock` plugin is the concrete example: it subscribes to
`pane.agent_status_changed` and `pane.exited` (`src/herdr-plugins/unblock/herdr-plugin.toml:44-49`)
and its handler reads `agent_status` from the event JSON (`src/herdr-plugins/unblock/plugin/on-status.js:9,13,74`).
It files a second-tier queue entry when herdr detects `blocked` but the agent declared no ask.

**Key limit:** a plugin cannot add a harness. There is no agent/manifest field in
`RawPluginManifest` (`src/app/api/plugins/manifest.rs:15-33`), and the docs are explicit that
plugins extend the existing host surface, not the core
(`docs/next/website/src/content/docs/plugins.mdx:20-25`). A plugin can only *simulate* a vendor by
calling `pane.report_agent` itself (the same self-report path), or react to state. If the
operator's phrase "state plugins" meant "a plugin that plugs in a new harness's state", no such
mechanism exists at this HEAD; the state surface is the API + manifest, and plugins are consumers.

---

## 2. Every touchpoint for a new harness

### 2.1 Detection and registration

| Concern | File / function | Line |
| --- | --- | --- |
| Add the enum variant | `src/detect/mod.rs` `enum Agent` | `43-69` |
| Add to every-agent list | `Agent::ALL` | `71-96` |
| Add to screen-manifest list (or deliberately not) | `Agent::SCREEN_MANIFEST_AGENTS` | `98-121` |
| Canonical label (used in API, config, events) | `agent_label` | `124-150` |
| Interactive executable for `herdr agent start` | `interactive_agent_executable` | `153-186` |
| Process-name aliases | `lookup_agent` | `198-243` |
| Node/bun wrapper allow-list (if applicable) | `normalized_process_name` | `398-411` |
| Wrapper hint `HERDR_AGENT` | `parse_agent_env_hint` | `src/platform/mod.rs:723-729` |
| Embed the manifest | `BUNDLED_MANIFESTS` | `src/detect/manifest.rs:240-263` |
| Manifest file | `src/detect/manifests/<id>.toml` | new |
| Published copy + catalog | `distribution/agent-detection/<id>.toml`, `index.toml` | new/edit |
| Remote manifest targeting (if any) | `parse_catalog` requires `parse_agent_label` | `src/detect/manifest_update.rs:349-366` |

Also data, not compiler-enforced:

- Per-agent sound overrides (`src/config/sound.rs:27-49`, `:123-148`, defaults `:176+`).
- Accepted-names doc comments (`src/config/model.rs:1097-1104`, `src/main.rs:435`).
- Sidebar `rows_by_agent` canonical ids (`src/config/sidebar.rs:412-435`, example at `:710`).

Missing any of these compiles but produces a half-visible agent: e.g. an agent with a manifest
but no `SCREEN_MANIFEST_AGENTS` entry is never detected from the screen; an agent with an enum but
no sound field cannot have a per-agent sound override.

### 2.2 Launch

`herdr agent start` does not exec the agent directly. It types a shell command into the pane's
existing shell:

- `start_agent` (`src/app/agents.rs:145`) validates the kind via `parse_agent_label`
  (`:153`), builds `argv = [interactive_agent_executable(kind), ...params.args]` (`:197`),
  wraps it with `platform::interactive_shell_command` (`:199`), encodes it for the pane's input
  mode (`:200`), and writes the bytes (`:219-227`).
- It then marks the terminal as a managed agent (`begin_managed_agent`, `:219`), which gates
  prompt delivery until the process appears (`managed_agent_launch_pending`).
- `runtime_hosts_agent` (`:431-451`) checks the live foreground job via
  `identify_agent_in_job` or `HERDR_AGENT`, so prompt delivery can refuse a pane whose agent
  exited.

Environment is prepared separately by `apply_pane_base_env` (`src/integration/env.rs:29-32`),
which injects `HERDR_SOCKET_PATH` and `HERDR_BIN_PATH`; the pane-id/workspace vars are in the same
module (`:9-11`).

### 2.3 Prompt delivery

- CLI: `herdr agent prompt` (`src/cli/agent.rs:59`, implementation `:386+`).
- Server: `Method::AgentPrompt` dispatch (`src/app/api.rs:1127`), deferred handler
  (`src/app/api/agents.rs:83`), validation (`:140-207`), submission (`:209-268`).
- Validation refuses: empty prompt (`:144-150`), blocked agent (`:165-173`), unknown agent kind
  (`:178`), launch pending (`:181-183`), foreground process no longer the expected agent
  (`:185-193`).
- Submission is generic **text + Enter**, encoded for the pane
  (`queue_user_input_submission`, `:261-267`), with two harness-specific quirks baked into herdr:
  - GitHub Copilot gets a synthetic focus-gained event first (`:238-252`) because it ignores
    synthetic Enter after focus loss.
  - Codex on Windows gets a paste boundary appended (`:255`).

So "how a prompt is delivered" is not a per-harness protocol. It is keystrokes into the agent's
TUI, with per-agent compatibility hacks in `submit_agent_prompt` and
`append_codex_paste_boundary` (`:22`). A harness with an unusual input model (needs a different
submit key, bracketed paste, an IPC channel) needs host changes, not just a manifest.

### 2.4 Busy / idle / blocked / done

The core state diagram is only four states: `Idle`, `Working`, `Blocked`, `Unknown`
(`src/detect/mod.rs:11-22`). `Done` exists only in the public API/event enum
`AgentStatus { Idle, Working, Blocked, Done, Unknown }`
(`src/api/schema/common.rs:247-253`), produced by a projection where an idle state with a
particular flag maps to `Done` (`src/app/api_helpers.rs:101`); I did not trace that flag's full
meaning (§6).

There are three ways state is produced, in priority order at recompute time
(`recompute_effective_state`, `src/terminal/state.rs:2541-2582`):

1. **Visible blocker override** — a live screen blocker beats a non-blocked hook report when the
   source is not full-lifecycle authority (`visible_blocker_overrides_hook`, `:2215-2226`).
2. **Hook authority** — the last accepted integration report (`hook_authority_is_effective`,
   `:2169-2174`; acceptance at `:708-838`).
3. **Screen fallback** — the manifest engine's `fallback_state`.

The manifest engine (`detect_with_osc`, `src/detect/manifest.rs:368`; evaluation at `:431`;
fallback at `:519`) reads the live bottom of the pane plus OSC title/progress. Its output also
publishes `visible_idle` / `visible_blocker` / `visible_working`, which is what makes rule
authorship consequential: a wrong `visible_blocker` can override a truthful hook.

Integration state arrives via the hook assets. Example, Claude:

- Hook header records integration id/version (`src/integration/assets/claude/herdr-agent-state.sh:1-5`).
- It no-ops unless `HERDR_ENV=1` and the pane/socket vars are set (`:16-18`).
- It filters to `SessionStart`, skips subagents, then posts a report with
  `source = "herdr:claude"` and session id/transcript path (`:30-71`).
- The installer writes the hook and updates `settings.json` atomically
  (`install_claude`, `src/integration/targets.rs:124-158`); uninstall reverses it (`:575+`).

The authority lists are the single most important "gotcha": adding a hook asset and installer is
not enough to make herdr treat its reports as authoritative. You must also add the source to
`full_lifecycle_hook_authority` (`src/detect/mod.rs:330-340`) — and decide whether it belongs in
`session_identity_only_integration` (`:342-351`) instead.

### 2.5 Session ids, transcripts, resume

- Self-report path: `--agent-session-id` / `--agent-session-path` / `resume_argv`
  (`src/api/schema/panes.rs:411-421`), stored as `AgentSessionRef` (`src/agent_resume.rs:9-19`),
  normalised by `session_ref_from_report` (`:116-130`: Pi/OMP prefer a path, everyone else an id),
  and persisted per pane (`src/persist/restore.rs:457-458`).
- Native (herdr-owned) resume is a hard-coded argv table in `agent_resume::plan`
  (`src/agent_resume.rs:199-322`): Claude `--resume <id>`, Codex `resume <id>`, Copilot
  `--resume=<id>`, Kimi `--session <id>`, Pi `--session <path|id>`, OMP `--resume=<...>`, Grok
  `--resume`, Antigravity `--conversation`, Letta `--conversation ... --agent ...`, etc.
- Official sources are allow-listed in `is_official_agent_source`
  (`src/agent_resume.rs:328-347`); without an entry, `session_ref_from_report` returns `None` and
  `plan` returns `None`, so no native resume.
- Reserved native-state sources are a third list, `is_reserved_native_state_source`
  (`src/agent_resume.rs:163-175`), for integrations that own session identity.
- Pi has an extra verified path: `pane.report_agent_session_verified` checks the reporting pid is
  the exact foreground owner (`src/app/api/panes.rs:1599-1652`) before accepting a session path.
  This exists because Pi's session is a file path, not an opaque id (inference: the check is only
  wired for Pi, and the docs call Pi/OMP path-based).
- Codex has a launch-argument special case: `codex resume <id>` typed by the user is captured as
  a persisted session (`persisted_session_from_launch_args`, `src/agent_resume.rs:145-162`).

### 2.6 Naming and identity

Three distinct names exist; do not conflate them:

1. **Agent label** — the canonical kind (`"claude"`, `"pi"`), from `agent_label`
   (`src/detect/mod.rs:124-150`). This is what config and API enums use.
2. **Reported label** — the free-form string an integration sends (`--agent`). It is canonicalised
   when recognised, otherwise passed through (`src/app/api_helpers.rs:191-201`). This is what the
   sidebar can show for a vendor-owned agent.
3. **User-assigned agent name** — `herdr agent rename`. It must be unique among agents
   (`agent_name_conflicts`, `src/app/agents.rs:90-127`), cannot be set on a pending launch
   (`:125-127`), and is cleared/changed by handoff logic (`reconcile_agent_name_owner`,
   `src/terminal/state.rs:2490+`).

`is_agent_terminal` is `agent_name.is_some() || effective_agent_label().is_some()`
(`src/terminal/state.rs:2486-2488`): a self-reported unknown agent *is* an agent terminal for the
sidebar/API, even though `effective_known_agent()` is `None` for prompt delivery.

### 2.7 Plugin-side

- Event surface: `pane.agent_status_changed` (`src/api/schema/events.rs:75-80`), `pane.exited`,
  `pane.agent_detected` (`:62-66`), plus the full event catalog in `operations.rs`.
- Dispatch: `run_plugin_event_hooks` (`src/app/api/plugins/runtime.rs:203`), called for every
  emitted event (`src/app/api.rs:799`).
- Manifest: `[[events]] on = "pane.agent_status_changed"` + `command`
  (`src/app/api/plugins/manifest.rs:64-68`; real example
  `src/herdr-plugins/unblock/herdr-plugin.toml:44-49`).
- Plugin panes get `HERDR_ENV=1` and plugin context JSON in the environment
  (`src/app/api/plugins/panes.rs:268`, `src/app/api/plugins/runtime.rs:45`); the `unblock` handler
  reads `HERDR_PLUGIN_CONTEXT_JSON` as a fallback event source
  (`src/herdr-plugins/unblock/plugin/on-status.js:74-81`).

A new harness does **not** require a plugin. A plugin is how a workflow (queue, voice, status
bar) reacts to the harness. The only harness-adjacent plugin change is if you want a plugin to
*originate* reports: call `herdr pane report-agent` from it, which is the self-report path again.

### 2.8 TUI, config, docs, packaging

- TUI: the sidebar renders agent rows from config (`src/config/sidebar.rs:412-435`), sounds are
  per-agent (`src/config/sound.rs`), pane borders can show agent labels
  (`src/main.rs:311-312`), and terminal titles are generic (no per-agent title code beyond tests,
  `src/app/terminal_titles.rs:88+`).
- Config reference and example config: `src/main.rs:335-402` (generated comments) and
  `docs/next/website/src/content/docs/config-reference.mdx` (checked by
  `scripts/config_reference_check.py`, wired in `.github/workflows/distribution.yml:72`).
- Docs: `agents.mdx`, `integrations.mdx`, `add-herdr-support.mdx`, `plugins.mdx`, plus `ja` and
  `zh-cn` translations (parity checked by `scripts/docs_translation_parity.py`,
  `.github/workflows/distribution.yml:73`).
- Packaging: `packaging/windows/conpty.json` is the only file under `packaging/`; installers
  (`distribution/install.sh`, `.ps1`, `.cmd`) are agent-agnostic. The per-harness "packaging" is
  the published detection catalog, not OS packages.
- Distribution CI: `scripts/agent_detection_manifest_check.py --require-published`
  (`.github/workflows/distribution.yml:70`) and `--require-all-published`
  (`.github/workflows/release.yml:224`) fail the build if a bundled manifest has no published
  counterpart.

---

## 3. Worked example

### 3.1 The simplest existing harness: Cline (screen-only, no integration)

Cline has no `IntegrationTarget` (`src/api/schema/integrations.rs:30-50`), no hook asset, no
resume entry, no `is_official_agent_source` entry. It is pure manifest + enum. Its complete
footprint in this tree:

| Order | File | Change |
| --- | --- | --- |
| 1 | `src/detect/manifests/cline.toml` | **new** — rules: blocked permission prompts, inline question, active turn, composer idle, default working; 6 rules, `version`, `min_engine_version = 1` (`:1-62` observed) |
| 2 | `src/detect/manifest.rs:240-263` | add `("cline", include_str!("manifests/cline.toml"))` |
| 3 | `src/detect/mod.rs:43-69` | add `Cline` variant |
| 4 | `src/detect/mod.rs:71-96` | add to `ALL` |
| 5 | `src/detect/mod.rs:98-121` | add to `SCREEN_MANIFEST_AGENTS` |
| 6 | `src/detect/mod.rs:124-150` | `Agent::Cline => "cline"` |
| 7 | `src/detect/mod.rs:153-186` | `Agent::Cline => "cline"` |
| 8 | `src/detect/mod.rs:198-243` | aliases `"cline" \| ".cline"` |
| 9 | `src/detect/mod.rs:398-411` | (already present) node-wrapper allow-list includes Cline |
| 10 | `src/config/sound.rs:27-49,123-148,176+` | `cline` field, match arm, default |
| 11 | `src/config/model.rs:1097-1104`, `src/main.rs:435` | add name to accepted-names doc text |
| 12 | `distribution/agent-detection/cline.toml` + `index.toml` | published copy + catalog entry |
| 13 | `docs/.../agents.mdx:16-45` | table row ("state only, less tested" like Cline today) |
| 14 | tests | `identify_agent("cline")`, wrapper test, manifest check script |

That is the floor: **one TOML, three const/arm sites, two config sites, two data files, docs, and
tests**. The compiler will point at the exhaustive matches (steps 6-9); it will **not** point at
`SCREEN_MANIFEST_AGENTS`, the distribution catalog, sound, or docs. That asymmetry is the main
source of half-done harness additions.

### 3.2 The same harness with an integration: Claude

Claude adds, on top of the above pattern:

| Order | File | Change |
| --- | --- | --- |
| 1 | `src/integration/assets/claude/herdr-agent-state.sh` (+ `.ps1`) | hook asset; versioned header (`:1-5`) |
| 2 | `src/api/schema/integrations.rs:30-50,52-72` | `Claude` variant + `ALL` |
| 3 | `src/integration/registry.rs:7-78` | label `claude`, command `claude` |
| 4 | `src/integration/registry.rs:83-108` | platform support list |
| 5 | `src/integration/types.rs:3-7` | `ClaudeInstallPaths` |
| 6 | `src/integration/env.rs:14-16` | `CLAUDE_CONFIG_DIR` resolution |
| 7 | `src/integration/targets.rs:124-158` | `install_claude` (write hook, patch `settings.json`) |
| 8 | `src/integration/targets.rs:575+` | `uninstall_claude` |
| 9 | `src/integration/actions.rs:114-126` | install dispatch arm |
| 10 | `src/integration/actions.rs:358-384` | uninstall dispatch arm |
| 11 | `src/cli/integration.rs:164` and help text | CLI target name |
| 12 | `src/agent_resume.rs:206-212` | resume argv (`--resume <id>`) |
| 13 | `src/agent_resume.rs:163-175` | reserved native-state source (Claude is in it) |
| 14 | `src/agent_resume.rs:328-347` | official source allow-list |
| 15 | `src/detect/mod.rs:330-340` | full-lifecycle authority (Claude is **not** in it; state stays screen-driven) |
| 16 | docs `integrations.mdx:58-66` | version table and how-it-works text |
| 17 | tests `src/integration/tests.rs` | install/uninstall/idempotence tests (the file has 172 `#[test]`s; Claude's install block starts at `:943`) |

Note the interesting part: Claude's integration reports **session only**; state still comes from
screen detection. That is why Claude is absent from `full_lifecycle_hook_authority`
(`src/detect/mod.rs:330-340`) even though it has a hook. The code does not say why; my inference
is that Claude's hook surface is lifecycle events (SessionStart) rather than per-turn state, so
herdr must not let it override screen state. Mark: **inference**.

### 3.3 The third shape: Pi (self-report plus full lifecycle)

Pi adds, beyond Claude's list:

- `src/integration/targets.rs:80-88` installs an **extension**, not a hook
  (`PiUninstallResult` at `src/integration/types.rs:155-159`).
- Pi is in `full_lifecycle_hook_authority` (`src/detect/mod.rs:330-340`), so its hook reports
  win over screen state.
- Pi/OMP sessions are **paths**, not ids (`session_ref_from_report`,
  `src/agent_resume.rs:123-127`), and Pi has the verified-path endpoint
  (`src/app/api/panes.rs:1599-1652`).
- Pi's resume is `pi --session <path|id>` (`src/agent_resume.rs:231-238`).

Why the three shapes differ is only partly in the code. Claude/Codex/Grok have vendor hook systems
that expose session lifecycle but not a trustworthy turn state; Pi/OMP/OpenCode/Kilo/Kimi/
Mastracode own their event stream end-to-end and can report state, so herdr grants them
authority. That reading is consistent with the docs (`agents.mdx:16-45`, where "also reports
state" is called out per agent) but the *reason* is not written down in the code — mark
**inference** for the "why".

### 3.4 A vendor-owned harness (no host change)

The `add-herdr-support` contract (`docs/next/website/src/content/docs/add-herdr-support.mdx:17-100`)
is enough for: sidebar name and state, notifications, `agent wait`, session restore. The agent
sends `pane report-agent` with `--source`, `--agent`, `--state`, `--seq`, optional
`--agent-session-id` and `resume_argv` after `--`. Herdr stores it, displays it, and restores it.
The only gap is `agent prompt`'s known-kind gate (§1.4).

---

## 4. The diff surface

### Files to add

| File | Purpose |
| --- | --- |
| `src/detect/manifests/<id>.toml` | Screen rules |
| `distribution/agent-detection/<id>.toml` | Published copy (CI requires it) |
| `src/integration/assets/<id>/herdr-agent-state.sh` | Hook for Unix (if integrating) |
| `src/integration/assets/<id>/herdr-agent-state.ps1` | Hook for Windows (if integrating) |
| tests (inline or in `src/detect/manifest/tests.rs`, `src/integration/tests.rs`) | See below |

### Files to edit

| Area | File | What |
| --- | --- | --- |
| Identity | `src/detect/mod.rs` | `Agent` variant, `ALL`, `SCREEN_MANIFEST_AGENTS`, `agent_label`, `interactive_agent_executable`, `lookup_agent`; wrapper allow-list if needed |
| Manifest registry | `src/detect/manifest.rs` | `BUNDLED_MANIFESTS` |
| Published catalog | `distribution/agent-detection/index.toml` | `[[agents]]` entry |
| Integration enum | `src/api/schema/integrations.rs` | `IntegrationTarget` variant + `ALL` |
| Integration registry | `src/integration/registry.rs` | label, commands, platform gate |
| Install layout/types | `src/integration/types.rs` | install/uninstall result structs |
| Config dirs | `src/integration/env.rs` | config-home env var/resolution |
| Installer | `src/integration/targets.rs` | `install_*` / `uninstall_*` |
| Dispatch | `src/integration/actions.rs` | install + uninstall arms |
| CLI | `src/cli/integration.rs` | target parse + help text |
| Resume | `src/agent_resume.rs` | `plan` arm, `is_official_agent_source`, possibly `is_reserved_native_state_source`, `full_lifecycle_hook_authority` |
| State authority | `src/detect/mod.rs` | `full_lifecycle_hook_authority` and/or `session_identity_only_integration` |
| Sounds | `src/config/sound.rs` | field, `for_agent` arm, default |
| Docs comments | `src/config/model.rs`, `src/main.rs` | accepted-agent names |
| Sidebar | `src/config/sidebar.rs` | only if the agent needs custom default rows (optional) |

### Tests to write or extend

- `src/detect/manifest/tests.rs` (24 tests today): parse/validate the new manifest, rule
  precedence, region behaviour, `deny_unknown_fields`, version/min-engine rejection.
- `src/detect/mod.rs` inline tests: `identify_agent` aliases, wrapper detection, `parse_agent_label`
  round-trip, `Agent::ALL` / `SCREEN_MANIFEST_AGENTS` invariants (the existing tests at
  `:1096`, `:1130-1152`, `:1212-1278` are the pattern).
- `src/integration/tests.rs` (172 tests today): install idempotence, preserves user config,
  uninstall restores, existing-config parsing, missing-config error.
- `src/api/schema/tests.rs`: report-agent params/response shape if the API changes.
- `scripts/test_agent_detection_manifest_check.py`: schema/region/limit validation for the new
  TOML.
- Docs checks: `scripts/config_reference_check.py`, `scripts/docs_translation_parity.py`,
  `tests` for the docs lifecycle (`bun test scripts/docs/*.test.ts`,
  `.github/workflows/distribution.yml:66`).

### Docs and examples

- `docs/next/website/src/content/docs/agents.mdx` — add to the correct table
  (`:16-45` supported-by-herdr, `:46-58` supported-by-agent).
- `docs/next/website/src/content/docs/integrations.mdx` — install/uninstall lists and the version
  table (`:58-66`).
- `docs/next/website/src/content/docs/plugins.mdx` — only if the harness ships a plugin.
- `ja/` and `zh-cn/` translations of every page touched (parity gate).

### Config / schema

- No user config *must* change for a new harness. Optional per-agent keys (sounds, sidebar rows)
  are additive and default-preserving (`src/config/sound.rs:176+`, `src/config/sidebar.rs:412-435`).
- The API schema changes only if you add a new `IntegrationTarget` variant (it is part of the
  frozen client endpoint enum, `src/integration/types.rs:120-123`).

### Outside herdr

- **Detection catalog publish** to `herdr.dev/agent-detection/` is a release/CI concern
  (`distribution.yml:70`, `release.yml:224`); the site deploy is triggered by the same paths
  (`website-deploy.yml:10-16`).
- **Docs site deploy** is Cloudflare Pages, not in-repo (`website-deploy.yml:28-31`).
- **No OS packaging per harness**: `packaging/` has only the Windows ConPTY file. Installers are
  agent-agnostic.

---

## 5. Effort and risk

### Estimate

| Shape of work | Effort | Basis |
| --- | --- | --- |
| Vendor-owned self-report (no herdr change) | 0.5-2 days | Implement three report calls + env gating in the agent; validate with `herdr pane get` / `agent list`; docs procedure is explicit (`add-herdr-support.mdx:17-100`). No herdr code, no release. |
| Screen-only harness (Cline shape) | 1.5-3 days | One manifest plus 3 const sites, 2 config sites, catalog, docs, tests. The TOML rules are the variable: writing regex for a live TUI and checking them with `herdr agent explain` can take a day on its own. |
| Integration-backed harness, state still screen-driven (Claude shape) | 3-5 days | Adds installer/uninstaller for a third-party config format, hook asset for sh+ps1, resume table, authority lists, ~172-test integration file patterns, docs version table. |
| Full-lifecycle harness (Pi shape) | 5-8 days | Everything above plus an extension/plugin in the vendor's own API, path-vs-id session model, verified-session endpoint if path-based, authority changes that affect state arbitration, and more tests. |
| Review/release overhead | +1-3 days | Docs translations, catalog publish, release gates, Windows verification. |

So: **~2 days for a screen-only agent, ~1-2 engineer-weeks for a fully integrated one**, with the
caveat that the manifest iteration loop (run the TUI, read `herdr agent explain`, fix regex) is
where estimates usually slip. These are engineering-judgement estimates, not measured from commit
history; I did not mine the repo's history for prior harness additions.

### What is most likely to be fiddly

1. **Screen rules.** Regex over TUI output, region semantics, and `visible_*` flags. A wrong
   `visible_blocker` can override a correct hook report (`src/terminal/state.rs:2215-2226`).
2. **Authority lists.** Three separate allow-lists (`full_lifecycle_hook_authority`,
   `session_identity_only_integration`, `is_official_agent_source`) plus
   `is_reserved_native_state_source`. Missing the right one silently downgrades the integration
   without a compile error.
3. **Prompt delivery quirks.** Copilot's focus event, Codex's Windows paste boundary, and the
   generic text+Enter model (`src/app/api/agents.rs:238-255`) mean an agent with a non-TUI input
   path needs host changes.
4. **Session model.** Path vs id, verified reporter identity (Pi only), `resume_argv` rules
   (no apostrophes/control chars, plain command name), and restore ordering.
5. **Windows parity.** Separate executable names (`cursor-agent.cmd`, `:163-167`), `.ps1` assets,
   a platform support allow-list (`registry.rs:83-108`), and Windows-only prompt workarounds. I
   could not verify any of it on this machine (§6).
6. **Distribution/docs gates.** `--require-published`, `--require-all-published`, translation
   parity, config reference check. These fail late if forgotten.
7. **Manifest schema is closed.** `#[serde(deny_unknown_fields)]` on both manifest and rule
   (`src/detect/manifest.rs:139-197`) means any new matcher/field is an engine change plus a
   `min_engine_version`/catalog migration, not an additive TOML tweak.

### What a new harness cannot do without host changes

- Be identified from its process name (`lookup_agent`), or via `HERDR_AGENT` for a wrapper.
- Appear in `herdr agent start` (`interactive_agent_executable`).
- Have a screen manifest loaded (`SCREEN_MANIFEST_AGENTS`).
- Be targeted by `herdr agent prompt` (requires `effective_known_agent`, i.e. a core `Agent`).
- Get herdr-owned resume (`agent_resume::plan`) or be an official session source.
- Get an integration installer (`IntegrationTarget` + installer code).
- Get first-class sidebar/config/sound treatment.
- Have its hook reports treated as full-lifecycle authority.

What it *can* do without host changes: report state, name, session and resume command; get
notifications, waits, and restore. That is the deliberate escape hatch.

---

## 6. What I could not establish

1. **Why `Omp` and `Mastracode` are outside `SCREEN_MANIFEST_AGENTS`.** The test at
   `src/detect/mod.rs:1130-1136` asserts it for Mastracode, but no comment states the design
   reason. Inference: their state is only trustworthy from their own event stream. Resolution:
   read the commit/PR that introduced the exclusion.
2. **The full meaning of `AgentStatus::Done`.** `AgentState` has no `Done`; the API projection
   maps `(Idle, false)` to `Done` (`src/app/api_helpers.rs:101`). I did not trace what the second
   flag is or which events use `Done` vs `Idle`. Resolution: read the surrounding function and
   the notification/sound paths.
3. **Remote catalog publication and versioning.** The source lives in
   `distribution/agent-detection/`, but how it reaches `herdr.dev/agent-detection/` (Cloudflare
   Pages build vs another job) is outside this tree; `website-deploy.yml` only triggers a deploy
   hook. Resolution: inspect the website repo or the deploy pipeline.
4. **Windows behaviour.** Everything above was read on Linux. The Windows-only command names,
   `.ps1` assets, platform gates, and prompt workarounds are untested here. Resolution: run the
   Windows CI lane or a Windows host.
5. **Whether a self-reported unknown-label agent can ever be prompted.** The gate at
   `src/app/api/agents.rs:178` says no at this HEAD. Whether herdr intends to relax it is not
   stated; the docs promise `agent list` and `agent wait`, not `agent prompt`, so this may be
   intentional. Resolution: ask the maintainers or check the issue tracker.
6. **Plugin-side state origination.** I found only the `unblock` plugin consuming agent status.
   I did not find a plugin that declares a harness or originates reports; the plugin manifest has
   no field for it. If a "state plugin" exists outside this checkout, it is not visible here.
7. **Build/test results.** Nothing was built or run (read-only brief). Any statement about test
   counts is from counting `#[test]` attributes, not from running the suites.
8. **History-based effort.** The estimate in §5 is judgement from the diff surface, not measured
   from past harness-addition commits.

---

## Appendix: commands relied on

All read-only; run from `/home/bitnom/Code/yellowstone` unless noted. Outputs trimmed to the
lines that matter.

```bash
git -C /home/bitnom/Code/yellowstone rev-parse HEAD
# 0058015e716a49d1ba0739a25982b08c824777b7

git -C /home/bitnom/Code/yellowstone log -1 --format='%ci %s'
# 2026-11-23 05:59:01 -0500 git subrepo pull src/pi-extensions/pi-persist

cat src/apps/herdr/.gitrepo
# remote = https://github.com/Apothic-AI/herdr
# branch = apothic-main
# commit = 501275a38e7f59e1b4704d95d98fb386c6afddcb
# parent = 60a7a50a4784462a90ebc66854ae65a6b7d7fb12

grep -n '^version' src/apps/herdr/Cargo.toml
# 3:version = "0.9.5"

file /home/bitnom/.local/bin/herdr
# ELF 64-bit LSB pie executable, x86-64 ...
/home/bitnom/.local/bin/herdr --version
# herdr 0.9.5

ls src/apps/herdr/src/detect/manifests
# amp.toml antigravity.toml claude.toml cline.toml codex.toml cursor.toml devin.toml
# droid.toml gemini.toml github-copilot.toml grok.toml hermes.toml kilo.toml kimi.toml
# kiro.toml letta.toml maki.toml muse.toml opencode.toml pi.toml qodercli.toml qwen.toml  (22)

grep -n 'pub enum Agent\|pub const ALL\|SCREEN_MANIFEST_AGENTS\|pub fn agent_label\|pub fn interactive_agent_executable\|fn lookup_agent\|full_lifecycle_hook_authority' src/apps/herdr/src/detect/mod.rs
# 43:pub enum Agent
# 71:    pub const ALL: [Self; 24]
# 98:    pub const SCREEN_MANIFEST_AGENTS: [Self; 22]
# 124:pub fn agent_label(agent: Agent)
# 153:pub fn interactive_agent_executable(agent: Agent)
# 198:fn lookup_agent(name: &str)
# 330:pub(crate) fn full_lifecycle_hook_authority(source: &str, agent_label: &str)

grep -n 'const BUNDLED_MANIFESTS\|pub(crate) struct AgentManifest\|fn build_manifest_cache\|pub fn detect_with_osc\|fn parse_manifest' src/apps/herdr/src/detect/manifest.rs
# 141:pub(crate) struct AgentManifest
# 240:const BUNDLED_MANIFESTS
# 324:fn build_manifest_cache
# 368:pub fn detect_with_osc
# 881:pub(crate) fn parse_manifest

grep -n 'DEFAULT_CATALOG_URL\|MANIFEST_ENGINE_VERSION\|fn parse_catalog' src/apps/herdr/src/detect/manifest_update.rs
# 15:pub(crate) const MANIFEST_ENGINE_VERSION: u32 = 3
# 16:const DEFAULT_CATALOG_URL: &str = "https://herdr.dev/agent-detection/index.toml"
# 349:fn parse_catalog

grep -n 'IntegrationTarget' src/apps/herdr/src/api/schema/integrations.rs
# 30:pub enum IntegrationTarget
# 32-50: Pi, Omp, Claude, Codex, Copilot, Devin, Droid, Kimi, Opencode, Kilo,
#        Hermes, Qodercli, Qwen, Cursor, Mastracode, AntigravityCli, Grok

grep -n 'pub(crate) fn install_claude\|pub(crate) fn install_codex\|pub(crate) fn install_pi' src/apps/herdr/src/integration/targets.rs
# 80:install_pi  124:install_claude  160:install_codex

grep -n 'pub fn start_agent' src/apps/herdr/src/app/agents.rs
# 145:    pub(super) fn start_agent(
# (argv built at 197: vec![crate::detect::interactive_agent_executable(kind).to_string()])

grep -n 'AgentPrompt\|fn effective_known_agent\|GithubCopilot' src/apps/herdr/src/app/api/agents.rs
# 83:handle_deferred_agent_api_request
# 178:let Some(expected_agent) = terminal.effective_known_agent()
# 238:if expected_agent == crate::detect::Agent::GithubCopilot

grep -n 'pub fn plan\|pub fn validate_resume_argv\|is_official_agent_source\|is_reserved_native_state_source' src/apps/herdr/src/agent_resume.rs
# 58:validate_resume_argv  116:session_ref_from_report  163:is_reserved_native_state_source
# 199:plan  328:is_official_agent_source

grep -n 'pub fn set_hook_authority_at\|fn hook_authority_is_effective\|pub fn effective_known_agent\|fn visible_blocker_overrides_hook\|fn recompute_effective_state' src/apps/herdr/src/terminal/state.rs
# 708:set_hook_authority_at  2169:hook_authority_is_effective
# 2189:effective_known_agent  2215:visible_blocker_overrides_hook
# 2541:recompute_effective_state

grep -n 'enum AgentStatus' -A 6 src/apps/herdr/src/api/schema/common.rs
# 247:pub enum AgentStatus { Idle, Working, Blocked, Done, Unknown }

grep -n 'AgentStatus::Done\|AgentState::Idle' src/apps/herdr/src/app/api_helpers.rs
# 101: (crate::detect::AgentState::Idle, false) => crate::api::schema::AgentStatus::Done

grep -n 'pane.agent_status_changed' src/apps/herdr/src/api/schema/events.rs
# 75:    #[serde(rename = "pane.agent_status_changed")]
# 250: EventKind::PaneAgentStatusChanged => "pane.agent_status_changed"

grep -n 'run_plugin_event_hooks' src/apps/herdr/src/app/api/plugins/runtime.rs src/apps/herdr/src/app/api.rs
# runtime.rs:203:    pub(crate) fn run_plugin_event_hooks
# api.rs:799:        self.run_plugin_event_hooks(&event);

grep -n 'on = ' src/herdr-plugins/unblock/herdr-plugin.toml
# 45:on = "pane.agent_status_changed"
# 49:on = "pane.exited"

grep -n 'herdr-plugin.toml' src/apps/herdr/src/app/api/plugins/manifest.rs
# 124:        path.join("herdr-plugin.toml")

grep -n 'require-published\|require-all-published' src/apps/herdr/.github/workflows/distribution.yml src/apps/herdr/.github/workflows/release.yml
# distribution.yml:70: python3 scripts/agent_detection_manifest_check.py --require-published
# release.yml:224:    python3 scripts/agent_detection_manifest_check.py --require-all-published

ls /home/bitnom/.config/herdr/plugins.json /home/bitnom/.config/herdr/plugins /home/bitnom/.local/state/herdr/plugins
# plugins.json (15 installed entries), config/ and github-installations/ under plugins/
```

No write occurred in `/home/bitnom/Code/yellowstone`; the only file written for this task is this
report.
