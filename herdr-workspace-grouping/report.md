# FT-46 — herdr plugin support for grouping and nesting workspaces

**Investigation date:** 2026-11-09
**Subject:** herdr TUI 0.9.5, fork `Apothic-AI/herdr` at `6dca9a29` (upstream `herdrdev/herdr` master `ee5bfb50` + 8 Pi-provenance commits, `git rev-list --count origin/master..HEAD` → 8)
**Scope:** read-only. No installs, no fork changes, no herdr state mutated. `herdr workspace list` / `herdr api schema` / `herdr --help` are read-only reads.

---

## Answer in one paragraph

A plugin that provides **either** capability does not exist — not because the ecosystem is thin (the
registry holds **2,086** repos tagged `herdr-plugin`) but because herdr's plugin system **cannot address
the sidebar at all**. Plugins register actions, panes, event hooks, startup hooks and link handlers;
there is no sidebar/tree-node/widget registration and no native plugin UI. Upstream says so in one
sentence (`docs/next/website/src/content/docs/plugins.mdx:31-33`), and the manifest struct has no
field that could carry it. What herdr itself has is a **one-level, collapsible, unnamed group whose only
key is `git repo_key`** — a *visible* container, not merely a lifecycle relation, but one you cannot
name, define, or nest. Several plugins (notably `quocdaijr/herdr-space-kit` and
`kwanwooi25/herdr-plugin-workspace-groups`) **emulate** grouping on top of that by abusing workspace
labels as group headers and `workspace report-metadata` tokens as row decoration; none of them nests
beyond herdr's own single level, because the renderer's indent is a hard-coded `bool`.

---

## 1. What herdr already supports

### 1.1 Grouping is `repo_key` + worktree provenance — and it *is* a visible container

The object model has no group. `Workspace` (`src/workspace.rs:176-206`) carries exactly one
grouping-relevant field:

```rust
/// Explicit Herdr-managed worktree grouping provenance.
pub worktree_space: Option<WorktreeSpaceMembership>,   // src/workspace.rs:195-196
```

and `WorktreeSpaceMembership` is five fields, no parent pointer, no children, no name
(`src/workspace.rs:33-39`):

```rust
pub struct WorktreeSpaceMembership {
    pub key: String,                 // == repo_key, e.g. "/home/bitnom/Code/yellowstone/.git"
    pub label: String,
    pub repo_root: PathBuf,
    pub checkout_path: PathBuf,
    pub is_linked_worktree: bool,    // canonical_path != repo_root  (src/app/api/worktrees.rs:415)
}
```

`WorkspaceInfo` on the wire has **no** `group` and no `parent` field — only `worktree`
(`src/api/schema/workspaces.rs:105`, schema dumped to `_evidence/api-schema.json`, definition
`WorkspaceInfo`). So a group is not a stored object you can enumerate or address. It is **derived at
render time**, in one function:

`src/client/shell/sidebar.rs:458-556` — `workspace_entries()`

1. bucket workspaces by `worktree.key` (lines 463-467);
2. a bucket counts as a group **only if it holds both a linked worktree and a non-linked primary**
   (lines 468-483) — a lone repo-root workspace is just a row;
3. emit the primary row(s) first, unindented (lines 505-514);
4. then emit the linked children with `indented: true` (lines 539-549).

So it is a real, visible, *collapsible* container:

- **Collapsible** — `collapsed_groups: HashSet<String>` keyed by `repo_key`
  (`src/client/shell/state.rs:883`). When collapsed, only the focused child is shown, still indented
  (`src/client/shell/sidebar.rs:517-533`), and the parent's row shows a **rolled-up max agent status**
  across the group (`displayed_workspace_status`, `src/client/shell/sidebar.rs:633-660`).
- **Visible as a chevron** — `▾`/`▸` drawn in the rightmost column of the parent row by
  `render_parent_group_toggle` (`src/client/shell/sidebar.rs:603-629`).
- **Visible as a tree** — hard-coded glyphs `   ├─ ` / `   └─ ` and an 8-space continuation for
  `   │    ` or `        ` for a continuation row, with no depth parameter
  (`src/client/shell/sidebar.rs:713-720`).

### 1.2 What grouping is *not*

Four hard limits, each with a source reference. These are the constraints any design has to live with:

| Limit | Evidence |
|---|---|
| **One level only.** `WorkspaceEntry.indented` is a `bool`; the indent is four literal glyph strings with no depth parameter. No depth field exists anywhere. | `src/client/shell/state.rs:989-993`, `src/client/shell/sidebar.rs:713-720` |
| **Keyed only by git repo.** Grouping is unreachable for non-git workspaces. | `src/client/shell/sidebar.rs:463-467` |
| **Unnamed.** The header *is* the primary workspace's own label; no group label exists. | `src/client/shell/sidebar.rs:505-514` |
| **Collapse is client-local and mouse-only.** Persisted in client preferences, toggled from a click hit-box; no API method, no CLI verb, no keybinding action. | `src/client/shell/mouse.rs:2094-2099` → `state.rs:1173-1184`; no `workspace.group*` in the 103-method API |

### 1.3 The two leads in the brief, resolved

**`workspace close --group` / `workspace_group_close_required`** — real, and it is the *lifecycle* half
of the same relation, not a separate feature.

- API: `WorkspaceCloseParams` is `{workspace_id, close_group?: boolean}`, a **boolean**, not a group id
  (`_evidence/api-schema.json`; also `src/api/schema/workspaces.rs`). It means "also close this
  workspace's repo group", nothing more.
- The error is emitted at `src/app/api/workspaces.rs:333`; the closed set is computed by
  `workspace_group_close_indices()` at `src/app/actions.rs:899-921`, which is *literally*
  "every workspace whose `worktree_space().key` equals mine", with a `>= 2` guard.
- The flag is **hidden** in the CLI: `herdr workspace close --help` does not list it, because it is
  registered with `.hide(true)` — asserted by a test at `src/cli/workspace_bindings.rs:268-272`
  (`arg.get_long() == Some("group") && arg.is_hide_set()`). That is why the brief saw it in the API
  but not in `--help`.

**Worktree commands referring to "linked workspaces"** — same relation, creation side.
`worktree create` sets the membership and therefore the group key; `is_linked_worktree` is simply
`canonical_path != repo_root` (`src/app/api/worktrees.rs:415`). Docs:
`docs/next/website/src/content/docs/cli-reference.mdx:184` — "creates a Git worktree checkout, opens it
as a workspace, and **groups it with the parent repo workspace**."

**Verdict on the brief's question:** grouping is **both** — it is a lifecycle/close relation *and* a
visible container — but it is only ever the repo relation, it is one level deep, unnamed, and
inaccessible to plugins.

---

## 2. Can a plugin reach the sidebar? No.

### 2.1 The documented statement

`docs/next/website/src/content/docs/plugins.mdx:24-33` (decisive sentence at **31-33**):

> There is no separate plugin SDK or restricted command set. The entire Herdr CLI is the plugin API.
> […] **Runtime action registration and native non-terminal plugin UI are not part of plugin v1.**
> Actions, event hooks, panes, and link handlers are all declared in the manifest.

That sentence is the whole answer. A sidebar row, a tree node, a widget and a container are all
"native non-terminal plugin UI".

### 2.2 The manifest cannot express it

The complete manifest vocabulary, from the schema structs in `src/api/schema/plugins.rs`:
`PluginManifestBuild:242`, `PluginManifestStartup:249`, `PluginManifestAction:256`,
`PluginManifestEventHook:269`, `PluginManifestPane:277`, plus `link_handlers` and top-level metadata.
Enumerated in prose at `docs/next/website/src/content/docs/plugins.mdx:54-121`.

What a plugin may register:

| Registration | Reach into the sidebar |
|---|---|
| `[[actions]]` (`contexts = ["workspace"\|"tab"\|"pane"]`) | Appears in context menus / can be keybound. Cannot draw a row. |
| `[[panes]]` (`placement = overlay\|popup\|split\|tab\|zoomed`) | A **terminal pane**, not a sidebar region. `PluginPanePlacement` enum, `_evidence/api-schema.json`. |
| `[[events]]` (`on = "workspace.focused"`, `worktree.created`, …) | Hooks. Can *react*, then call back over the socket. |
| `[[startup]]` | One-shot hook. |
| `[[keys.command]] type = "plugin_action"` | Binds a key to an action. |
| `[[link_handlers]]` | Routes ctrl-click on a terminal URL to an action. |

There is **no** sidebar node type, no tree provider, no view/widget registration, no renderer hook.
`placement` has no `sidebar` variant. This is not a gap in documentation: the enum in the compiled
schema has exactly five values.

### 2.3 What a plugin *can* do to a row

Two indirect levers, both real and both already in production on this machine:

1. **`workspace report-metadata` → custom `$token`s rendered in the row.** Declared in client config
   `[ui.sidebar.spaces] rows = [[...]]`, and filled at runtime by
   `herdr workspace report-metadata <id> --source X --token name=value`
   (`docs/next/website/src/content/docs/configuration.mdx:458-478`; schema
   `WorkspaceReportMetadataParams`: ≤16 tokens, name `^[A-Za-z0-9_-]{1,32}$`, `ttl_ms` ≤ 86 400 000).
   A Space row's `$name` is resolved at `src/ui/sidebar/tokens.rs:162-166`, inside `space_rows()`
   (`:133`); the Agent-panel equivalent is `agent_rows()` (`:67`) at `:106`. Style rules (`equals`,
   `contains`, `starts_with`, `gt`, `lt`, `hide`) are applied at `:167-170` through
   `configured.style_for_value(value)`.
   **Live proof here:** this fleet's `~/.config/herdr/config.toml:11-12` is

   ```toml
   [ui.sidebar.spaces]
   rows = [["state_icon", "workspace"], ["branch", "git_status"], ["$jj_bookmark", "$jj_status"]]
   ```

   fed by the installed `mroth.jj-status` plugin — and `herdr workspace list` shows
   `wF … "tokens":{"jj_bookmark":"master:: @n"}`.

2. **Reorder via `workspace.move` / `workspace.move_block`.** These exist in the API (103 methods) but
   **have no CLI verb** — `herdr workspace` exposes only list/create/get/focus/rename/
   report-metadata/close (`herdr workspace --help`), and there is no `move`/`reorder`/`move-block`
   subcommand. A plugin can still reach them via the raw socket, because herdr injects
   `HERDR_SOCKET_PATH` into every plugin command
   (`docs/next/website/src/content/docs/plugins.mdx:268-269`, `:285-295`).

   But **ordering cannot escape the grouping rule**: `workspace_entries()` always emits a group's
   primary before its children and ignores list position within the group
   (`src/client/shell/sidebar.rs:505-549`). So a plugin can reorder *top-level rows and whole groups*,
   never a child inside its group. This is precisely what upstream confirms in
   [herdrdev/herdr#5694](https://github.com/herdrdev/herdr/issues/5694) (closed 2026-10-30):
   linked child rows are deliberately excluded from drag-reorder.

**So: the sidebar is not addressable by plugins.** That is the answer to FT-46's second bullet, and it
holds regardless of plugin count.

---

## 3. What plugins exist that touch it

### 3.1 Where the registry is

The "herdr plugin registry" is **not a curated index** — it is a GitHub topic scan. Per
`docs/next/website/src/content/docs/marketplace.mdx:11-18`:

> The marketplace lists public repositories tagged with the GitHub topic `herdr-plugin` when their
> default branch contains at least one `herdr-plugin.toml` whose required metadata can be parsed.
> Discovery is automatic and unreviewed.

So the authoritative query is the GitHub API, not a herdr endpoint. As of **2026-11-09**:

```
GET https://api.github.com/search/repositories?q=topic:herdr-plugin   → total_count: 2086
```

(`_evidence/gh-topic-p1..4.json`, `_evidence/gh-topic-all.json` — 400 fetched, sorted by `updated`.)
Keyword sweeps over the whole corpus (`topic:herdr-plugin` + `group` / `nest` / `folder` / `tree` /
`collaps` / `sidebar` / `spaces` / `workspace groups` / `nesting` / `subpanel`) surfaced the
candidates below. `nesting` → **0 results**. `nest` → 5, none about workspace nesting.

`herdr workspace list` on this box currently shows **33** workspaces, not the 40+ in the brief —
recorded for accuracy, not as a disagreement.

### 3.2 Candidates, assessed

`min_herdr_version` is the plugin's own declared floor; our binary is 0.9.5, so every row below is
**declared** compatible. That is a static check — per the brief's no-installs rule, none was installed,
so "installs against our fork" is **declared-unverified**, not measured.

| Plugin | Source | Last commit | Stars | min herdr | What it actually does | Real nesting? |
|---|---|---|---|---|---|---|
| **`quocdaijr/herdr-space-kit`** | [repo](https://github.com/quocdaijr/herdr-space-kit) | 2026-10-27 (v0.2.1) | 0 | 0.9.1 | Groups in Spaces; each group gets a **header workspace** `⟦Group⟧`; per-row agent-state tokens; grouped Agents tab; manager popup tree | **No** — header is a real workspace; children are label/pseudo-children. Leans on herdr's own worktree level for "linked worktrees under their repo". Self-described "Experimental and vibe-coded". |
| **`kwanwooi25/herdr-plugin-workspace-groups`** | [repo](https://github.com/kwanwooi25/herdr-plugin-workspace-groups) | 2026-09-20 (v0.6.0) | 0 | 0.9.1 | Keyboard-first grouping, coloured `[Work]`/`[Personal]` badges, `└─` tree glyphs in the label | **No** — cosmetic prefixes; worktrees "inherit" the parent group by reading `WorktreeSpaceMembership`. **No licence file.** Its setup action *rewrites your `config.toml`* (`[ui.sidebar.spaces]`). |
| **`mrvnklm/herdr-space-groups`** (`hv`) | [repo](https://github.com/mrvnklm/herdr-space-groups) | 2026-11-09 (v0.3.1) | 0 | 0.9.0 | Drag-and-drop groups; header is a **workspace renamed `▦ name`**; state in plugin `groups.json`; physically re-sorts rows via the API; clicking a group reparents agent panes side-by-side | **No** — header workspace + label prefix + `$gap` token + reordering. Author explicitly notes the **desktop app has a different system (mods) and does not load TUI plugins**. Newest of the set (5 days old). |
| **`yojahny55/herdr-space-groups`** | [repo](https://github.com/yojahny55/herdr-space-groups) (`master`) | 2026-08-29 | 1 | — | Named, coloured groups; picker popup; sidebar group headers; auto ordering | **No** — same emulation. README 404s on `main`; only `master` has it. |
| **`C0R0NELL/herdr-agents-sidebar`** | [repo](https://github.com/C0R0NELL/herdr-agents-sidebar) | 2026-10-12 (v0.3.0) | 1 | 0.9.3 | Grouped/Priority layouts for the **native Agent panel** | **No** — agents, not workspaces; `platforms = ["linux"]` only. |
| **`dboeter/herdr-agent-tree`** | [repo](https://github.com/dboeter/herdr-agent-tree) | 2026-11-08 (v0.4.0) | 2 | — | "workspaces and their agents as a live tree, **docked** on the left or right of every tab" | **Visual tree, but in its own plugin pane**, not the sidebar. Closest thing to a real recursive tree — at the cost of replacing the sidebar with a pane. |
| **`Ukrian/herdr-agent-tree`** | [repo](https://github.com/Ukrian/herdr-agent-tree) | 2026-10-28 | 1 | — | Agents panel as a space→agents tree via `$tree_space`/`$tree_branch` tokens | **No** — token decoration; its own manifest notes rows were "only seen rendered by a 0.9.5 client". |
| **`jiangkoumo/herdr-plugin-layerfs`**, `tjs0/herdr-repo-worktrees`, `bonkey/herdr-keep-root` | — | — | — | — | Make *more things* look like herdr worktree groups | **No** — they feed herdr's one existing level. |

Honourable mentions that are ordering or badges only, not containers: `collinpeters/herdr-spaces-order`,
`dorzey/herdr-sort-spaces-plugin`, `mike-bronner/herdr-plugin-recent-spaces`,
`abrose/herdr-numbered-workspaces`, `patraianton/herdr-sidebar`, `dannyking/herdr-sidebar-customizer`,
`Tomcao1013/herdr-agents-group`, `igor-gorohovsky/herdr-agent-groups`, `dptty/herdr-collapse-agents`.

**No plugin in the registry provides recursive workspace nesting, and none can.**

---

## 4. What upstream has said

The maintainers have ruled on this more than once, and always the same way. This is stronger evidence
than the absence of a plugin.

### 4.1 User-named workspace groups were proposed and **closed unmerged**

[herdrdev/herdr#2383 — `feat: workspace groups`](https://github.com/herdrdev/herdr/pull/2383)
(PR, opened 2026-08-05, closed 2026-08-05, `merged: false`). It is almost exactly FT-46's ask, and its
own description is the best available design sketch:

> Adds user-named workspace groups, shown as collapsible sections of the workspace list.
> `Set group...` […] Group headers render above their member workspaces in the sidebar. Clicking a
> header toggles collapse, and a collapsed header shows the aggregate agent state of its members. […]
> Group definitions […] live in server state, persist in the session snapshot, and are exposed through
> the JSON API as `workspace_group.list/set/rename/delete`, a `group` field on `WorkspaceInfo`, and a
> `WorkspaceGroupsChanged` event subscription. Collapse state stays client-side.

It was closed by the contribution gate, not on the merits — 37 files / 2,410 changed lines against a
20-file / 1,000-line budget for non-maintainer *bug fixes only*:

> Contributors who are not maintainers may submit only focused bug fixes. […] Feature requests,
> behavior changes, and other proposals belong in GitHub Discussions and require maintainer approval
> before a pull request.

So the *policy* is: features come from maintainers, and this one has not been taken up. Note what the
PR's own shape confirms: `workspace_group.*` methods and a `group` field on `WorkspaceInfo` **do not
exist** in 0.9.5 — that was the proposal, and it is the extension point any fork work would build.

### 4.2 A second grouping PR, also closed unmerged

[#5605 — `Feat/spaces group by repo`](https://github.com/herdrdev/herdr/pull/5605) (2026-10-27,
`merged: false`). Same fate.

### 4.3 The maintainer bot has twice said "grouping by anything other than git is a feature request"

[#4138 — *Dispatcher child workspaces are grouped logically but remain physically separated*](https://github.com/herdrdev/herdr/issues/4138)
(closed 2026-09-14). A user had been reporting a `dispatcher` metadata token to try to get nesting.
The maintainer bot answered precisely:

> `workspace report-metadata` stores display values. **`dispatcher` and `herdr_role` are not built-in
> parent/child relationships**, and reporting them does not change workspace order. **Built-in child
> indentation comes from Git worktree grouping, not these tokens.** Automatically grouping workspaces
> by dispatcher would add new behavior, so this is a feature request. Explicit reordering is already
> available through the socket API's `workspace.move` and `workspace.move_block` methods, **though
> there is no matching workspace CLI verb**.

I verified that claim against the source: `dispatcher` appears **nowhere** in `src/` outside unrelated
test names (`grep -rn dispatcher src/ --include="*.rs"` → only `src/app/api/panes.rs:4450`,
`src/sound.rs:440`). Any "nested workspace" screenshot you see from a plugin is a label prefix.

[#5694 — *Sidebar: drag-to-reorder of worktree children within a repo group*](https://github.com/herdrdev/herdr/issues/5694)
(closed 2026-10-30): "Sidebar dragging currently moves top-level workspaces or whole worktree groups;
**linked child rows are deliberately excluded**. […] Closing as a feature request."

### 4.4 Still open, and evidence the current model is not settled

[#2229 — *Workspace `number` follows creation order, but the sidebar renders grouped by space*](https://github.com/herdrdev/herdr/issues/2229)
(open since 2026-08-03): expanded sidebar renders `1,3,6,7,2,5,4` while the collapsed rail renders
`1..7`. Same root cause as everything above — display order is a derived grouping, not the workspace
list. Its duplicate #2150 was closed.

**Roadmap statement:** none exists. I found no discussion, project item, or maintainer comment
committing to workspace folders, recursive nesting, or a tree sidebar. The only related fixes
(`#4736`, `#3206`, `#2876`, `#3236`) harden the *existing* repo-group lifecycle, not extend it.

---

## 5. Cost of the smallest thing that would work

If the fleet wants grouping, there are two honest options, and they cost wildly different amounts.

### Option A — a plugin that emulates grouping (days, no fork)

This is what the ecosystem does, and it works today on 0.9.5. Extension points used:

| Need | Extension point |
|---|---|
| Store group definitions | `HERDR_PLUGIN_CONFIG_DIR` (plugin-owned JSON). **Not** herdr state — there is nowhere to put it. ¹ |
| Make a group visible | Rename a real workspace into a header (`▦ clients` / `⟦Group⟧`) via `workspace rename`, then render an affordance with a custom token |
| Decorate rows | `workspace report-metadata --token group=X` + `[ui.sidebar.spaces] rows` with `{ token = "$group", rules = [{ contains = "▦", bold = true }] }` |
| Put members under the header | `workspace move` / `workspace move_block` **over the raw socket** (`HERDR_SOCKET_PATH`), since there is no CLI verb |
| Collapse | Nothing native. Emulate by reordering, or accept that only git groups truly fold. |
| Discover/refresh | `[[events]] on = "workspace.created" / "workspace.focused"` + `[[startup]]` |

¹ Metadata tokens are `ttl_ms`-bounded (≤24 h) and display-only — they are **not** storage.

**Honest costs of Option A:**

- A header workspace consumes a real workspace slot, a number in `herdr workspace list`, and a row in
  the sidebar. With 33-40 workspaces, this is the difference between a tree and a longer list.
- `[ui.sidebar.spaces] rows` is **client-local config**, so the plugin's documented setup step rewrites
  `~/.config/herdr/config.toml` (`kwanwooi25` does exactly this). That is a config mutation on the
  operator's machine, and it collides with the fleet's existing `$jj_bookmark`/`$jj_status` rows.
- Nesting stays **one level**. `WorkspaceEntry.indented` is a `bool`
  (`src/client/shell/state.rs:991`); a second level has nowhere to go.
- Reordering fights the git grouping: children can never be moved relative to their parent.

**Would I do it?** For *visible grouping* of the `space-*` pilots, yes — packaging is small. For
*nesting*, no: it buys a lie that breaks the moment you look at `workspace list`.

### Option B — a fork change exposing real groups (weeks, in `Apothic-AI/herdr`)

The design is already written, by the community, in #2383. The surface it needed:

1. `Workspace.group_id: Option<String>` (or a `workspace_group` table) in server state, persisted in
   the session snapshot;
2. API: `workspace_group.list / set / rename / delete`, a `group` field on `WorkspaceInfo`,
   `WorkspaceGroupsChanged` event — i.e. +4 methods to the existing 103;
3. `workspace_entries()` (`src/client/shell/sidebar.rs:458`) taught to group by `group_id` *first*,
   falling back to `repo_key`. That function already gathers into buckets and emits headers+children,
   so it is a natural seam, not a rewrite;
4. clients keep `collapsed_groups` as-is (`src/client/shell/state.rs:883`).

**Recursive nesting is a further step** and a different size of job: `indented: bool` becomes a depth
`usize`, and the four glyph literals at `src/client/shell/sidebar.rs:713-720` become a
repeating prefix with correct last-child-at-each-level tracking. That is a small change in lines
but a wide one in behaviour (mouse hit-testing, drag-drop slots, scroll math, mobile
`src/client/shell/mobile.rs:781-800`).

**Which belongs in the fork?** Grouping, if the fleet genuinely needs it, because it must live in
*server* state to be shared across clients and to survive session restore — a plugin cannot put it
there. But note the maintenance cost: this fork is 8 commits ahead of upstream `master` and tracks it
closely; adding a sidebar feature deepens the divergence in a file upstream is actively editing
(#2229 is open on exactly this rendering path).

### Recommendation

Do neither yet. The cheap move is to **ask upstream for a decision** in GitHub Discussions (legal per
CONTRIBUTING) pointing at #2383 rather than re-proposing it in a PR. If the fleet needs something
sooner, Option A with `mrvnklm/herdr-space-groups` as the reference implementation is the smallest
thing that visibly works — and it should be run on one workspace family, not the fleet, because it
rewrites sidebar rows and `config.toml`.

---

## 6. What I could not establish

1. **Whether any candidate actually installs against our fork.** Per the no-installs rule, nothing was
   installed. Compatibility is inferred from `min_herdr_version` in each manifest against 0.9.5 — a
   declaration, not a measurement. `quocdaijr/herdr-space-kit` needs a `cargo` build at install time;
   `C0R0NELL/herdr-agents-sidebar` declares `platforms = ["linux"]` only.
2. **How `mrvnklm/herdr-space-groups` captures drag-and-drop.** Its README shows drag interactions, but
   the manifest vocabulary has no mouse-region registration. Presumably a plugin pane overlay acts as
   the panel; I did not read its 60 KB `hv` script to confirm, and did not test it.
3. **Whether the desktop app's "mods" system can group.** `herdr.dev/app/mods/` reports **576 mods**
   across 312 layouts, and the app's marketing claims "your agent can change any part of it, from the
   sidebar to whole new panels". That is a *different product with a different extension system* — the
   repo carries no mods docs (`grep -rn mods docs/next/.../*.mdx` → none), and `mrvnklm`'s README states
   plainly: "The herdr desktop app has its own extension system (mods) and does not load herdr plugins."
   If the fleet ever moves to the desktop app, this whole report needs redoing. The gallery was not
   searched for grouping mods.
4. **Exact workspace count.** Brief says 40+, live `herdr workspace list` says 33 at the time of
   inspection.
5. **Whether #2383's author was ever asked to move it to Discussions.** Only the bot's gate comment is
   on the thread; no maintainer reply follows it.

---

## Reproduction

All evidence is read-only and re-runnable:

```sh
herdr --version                                    # herdr 0.9.5
herdr workspace --help                             # no move/reorder/group verbs
herdr workspace close --help                       # --group absent: it is .hide(true)
grep -n is_hide_set src/cli/workspace_bindings.rs  # :272 asserts the hidden flag
herdr api schema --json > api-schema.json          # 103 methods; WorkspaceCloseParams.close_group
herdr workspace list                               # 33 workspaces; tokens{} on wF
sed -n '458,556p' src/client/shell/sidebar.rs      # workspace_entries(): the whole grouping model
sed -n '899,921p' src/app/actions.rs               # workspace_group_close_indices()
curl -s 'https://api.github.com/search/repositories?q=topic:herdr-plugin' | jq .total_count   # 2086
```

Evidence artefacts: `_evidence/api-schema.json`, `_evidence/gh-topic-p1..4.json`,
`_evidence/gh-topic-all.json`.

**Key sources**

- `docs/next/website/src/content/docs/plugins.mdx:31-33` — "native non-terminal plugin UI [are] not part of plugin v1"
- `docs/next/website/src/content/docs/configuration.mdx:362-478` — `[ui.sidebar.spaces] rows`, `$token`s, rules
- `docs/next/website/src/content/docs/cli-reference.mdx:164,184,186` — `close [--group]`, worktree grouping
- `docs/next/website/src/content/docs/socket-api.mdx:364,368,819` — `close_group`, `workspace.moved`/`reordered`
- `src/client/shell/sidebar.rs:458-556,603-629,713-720` — grouping, chevron, tree glyphs
- `src/ui/sidebar/tokens.rs:133-170` — `space_rows()`, custom `$token` resolution
- `src/app/actions.rs:899-921` — group close membership
- `src/workspace.rs:33-39,195-196` — `WorktreeSpaceMembership`
- `src/api/schema/plugins.rs:242-291` — complete manifest vocabulary
- `herdrdev/herdr#2383`, `#5605`, `#4138`, `#5694`, `#2229` — upstream decisions
