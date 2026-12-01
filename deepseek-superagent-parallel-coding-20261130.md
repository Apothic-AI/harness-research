# DeepSeek Super-agent: what the 8-bug parallel test actually measured

A third-party audit and benchmark of DeepSeek's open-source Router/Worker
super-agent prototype. It is useful to the fleet for two reasons and neither is
the headline: the "5x tokens" gap is mostly a cold-start artefact of
seconds-long bugs, while two results hold at any scale — models do not delegate
on a soft instruction, and file-copy merges silently lose work under a green
test suite.

- Article: AIWithGhost, "DeepSeek Super-agent Parallel Coding Architecture and
  Results from Testing It on 8 Real Bugs", 30 Nov 2026 —
  http://aiwithghost.com/news/news-deepseek-super-agent-parallel-coding-architecture-and-results-from-testing-it-on/
- Design paper: DeepSeek Harness team, *Exploring Super-agent Design: Towards a
  More Autonomous Agent System*, published in Chinese on WeChat 31 Oct 2026
  (English editions are machine translations).
- Prototype: https://github.com/deepseek-ai/dsh-superagent-prototype —
  TypeScript, ~25k stars, last push 2026-11-03. Description: "Towards a More
  Autonomous Agent System".
- Retrieved: 2026-12-01. All figures below are the article's, from its own two
  test runs; they are not independently reproduced here.
- Companion: `antigravity-orchestrator-swarm-20261130.md` — Google's shipped
  `/swarm` (isolated workspaces plus verifier agents) as the commercial answer
  to the merge loss measured here; see §7.

## 1. The architecture

Dual-layer, and the split is structural rather than advisory:

- **Router** (`src/core/router.ts`) holds cross-channel memory, triages
  incoming triggers, opens/updates tickets, and is the only layer that talks to
  users. It **has no execution tools — not even `bash`** — so it cannot do the
  work itself.
- **Workers** (`src/executor/`, named `worker-<ticket id>`) each get an isolated
  context window, their own working directory, and full file/bash tools. They
  may not message users; they report back to the Router with status and PR
  links.

The stated thesis: a single task's ceiling is model intelligence; the
multi-task ceiling is human attention, which tops out at roughly 3–5 concurrent
sessions. Router turns are heavy prefill, tiny decode, so queued triggers batch
into one inference pass — measured average batch size 1.1 → 9.8 and amortised
routing time 6.4 s → 1.6 s when arrivals go from 6/min to 60/min.

## 2. DeepSeek's own ablation (5 runs, 300 messages, ~20 work requests)

Coding work in this test was mocked with a sleep timer.

| Architecture | p50 | p95 | Mean cached tokens |
|---|---:|---:|---:|
| Super-agent (full) | **12.4 min** | **15.7 min** | 23.23M |
| Super-agent without direct pass-through | 12.1 min | 16.5 min | 31.77M (+37%) |
| Single-session | 20.1 min | 26.8 min | 9.88M |
| Single-session with a `subagent` tool | 19.8 min | 29.5 min | 10.42M |

The last row is the result worth keeping: the model invoked the subagent tool
**zero times across all five runs**. Delegation offered as a tool plus a
system-prompt instruction did not fire under real multi-task load. P50 improved
3 min over the plain single session; the tail got worse.

## 3. The author's 8-bug repair benchmark (30 Nov 2026)

`logkit`: a 4-module Python log parser, 11 unit tests, 8 seeded bugs (4 in
`logkit/common.py`, 2 in `logkit/format.py`, 2 in standalone files); baseline
`pytest` 6 failed / 5 passed. Model `deepseek-v4.1-flash`, identical Chinese
prompts, tool schemas and repo across all three modes.

| Metric | Single session, serial | Single-ticket worker (bug #8) | Router + 8 workers |
|---|---:|---:|---:|
| Wall clock | **40.9 s** | 26.0 s | 93.4 s (2.28x slower) |
| Prompt tokens | **19,432** | 9,592 | 98,616 (5.07x) |
| Cached tokens | 13,696 | 5,248 | 61,696 (4.50x) |
| Completion tokens | 2,798 | 1,061 | 15,949 (5.70x) |
| LLM API calls | 7 | 5 | 47 (1 router + 46 workers) |
| Post-merge `pytest` | **11 passed** | 5 failed / 6 passed | 3 failed / 8 passed (4 fixes lost) |

### Cold-start tax

A fresh worker fixing one bug cost **9,592 prompt tokens**; inside a continuous
session the average was **2,429 tokens per bug** — a **3.95x** per-bug
overhead. Every isolated worker reloads system prompt, tool definitions and
repo files from zero. Prefix caching discounts the repeated prefix; it does not
discount 47 round trips across 8 workspaces.

### Merge loss

Workers edited shared files and were merged back by file copy in completion
order, with no worktree rebase gate — last writer won.

| Worker | Function | File | Outcome |
|---|---|---|---|
| `w0` | `parse_hour` | `common.py` | overwritten by `w3` — lost, **but tests passed** |
| `w1` | `pct` | `common.py` | overwritten by `w3` — lost |
| `w2` | `loose_eq` | `common.py` | overwritten by `w3` — lost |
| `w3` | `percentile` | `common.py` | kept (last writer) |
| `w4` | `fmt_duration` | `format.py` | overwritten by `w5` — lost |
| `w5` | `fmt_size` | `format.py` | kept (last writer) |
| `w6` | `slowest` | `stats.py` | kept (independent file) |
| `w7` | `parse_line` | `parser.py` | kept (independent file) |

`w0` is the important row: its fix was wiped out, and the suite still went green
because the test only asserted two-digit hours. File-level copy-back without a
rebase and a diff check lets an overwritten regression pass under a green
suite.

The author's own conclusion: hold off on multi-worker execution over shared
modules unless tickets take **10+ minutes each** and a strict worktree rebase
plus regression gate is wired into the merge path.

## 4. Router mechanisms worth copying

- **Two-stage filtering.** A programmatic Fast Path drops non-whitelisted
  senders, unmonitored repos and ignored bots for zero tokens; only survivors
  reach the LLM Slow Path, which applies natural-language rules (no outbound
  message over 100 words, no "got it, checking" filler, max 3 review-bot
  rounds per PR). The article reports ~80% of wasted webhook LLM calls cut.
- **Thread subscription pass-through.** Once a worker owns a PR thread,
  follow-ups route straight to it without waking the Router: −30% Router turns,
  −37% cached tokens (31.77M → 23.23M).
- **Inline vs spill context.** Short summaries and object IDs load inline;
  multi-thousand-line CI logs spill to disk behind a reference ID, traversable
  on demand through chained IDs.
- **Speculative execution and async ReAct.** Under a "silent reproduce and fix"
  policy the Router can spawn a worker on an unmentioned complaint and drop a
  ready PR before the humans finish discussing it; async `start()`/`stop()`
  keeps long builds off the foreground turn.

## 5. Prototype traps the author found in the source

- Default intake mode is `observe` (evaluate triggers, never edit); keep it on
  for 72 hours to audit Slow Path false positives.
- The GitHub 60-second poller compares `created_at` against a `readNotified`
  cursor and, given ~20 s `@mention` lag, silently skips roughly **1/3 of
  issues**. Rewind the window 5 minutes and deduplicate by trigger ID.
- The 30k-character worker prompt tells workers to ask clarifying questions,
  but `explicitRouted` tasks still invent UI specs instead of asking.
- Router and workers run directly as the host user; there is no container
  sandbox, and Windows needs WSL.

## 6. What the numbers do and do not support

- **The 5x token figure is a small-task artefact.** Per-bug in-session cost is
  2,429 tokens; a fresh worker's floor is 9,592. On seconds-long bugs the fixed
  cold-start dominates and parallelism loses on both tokens and wall clock. The
  *shape* — parallelising trivial tickets multiplies cost — is real and
  generalises; the *magnitude* does not.
- **One run per mode, one model, one repository.** No repetition, no variance,
  no second model. The 3-of-8 merge failure is a deterministic property of the
  merge procedure, which is why it is more credible than the timing figures.
- **Different tests measure different things.** DeepSeek's ablation mocks the
  coding step; the author's benchmark has no mocked work but no multi-run
  statistics. Neither measures a fleet-sized workload.
- **The article has a commercial interest** in the router it links (the model
  gateway and pricing pages are its own referrals). The architecture claims
  stand on the public paper and repo; the cost comparisons are the author's.
- **The merge-loss result is an implementation defect, not a law of
  parallelism.** The fix is explicitly stated, cheap, and the reason the result
  is worth citing.

## 7. Harness relevance

- **The merge-loss table is the corpus's cleanest evidence for the fleet's
  worktree-first rule.** Four of eight fixes vanished under file-copy merging
  and one of them passed CI. The rule "never merge by file copy; rebase each
  worktree through git with a regression gate" is already fleet policy — this
  is the measured failure it prevents, with a false-negative case that a test
  suite did not catch. Google ships the other half of the same rule in
  `/swarm` — see `antigravity-orchestrator-swarm-20261130.md`.
- **The zero-invocation result indicts prompt-based delegation.** A tool the
  model is told to use, sitting right there, went unused five times out of five.
  That is the same failure shape as the Nov 30 leader-delegation correction
  (leaders doing delegated work directly rather than handing it off): where a
  model's trained habit is to finish in its own loop, language in a mode file
  is a weak counter-pressure. The paper's answer is a capability boundary, not
  an instruction — the Router has no `bash`, so dispatch is the only path. For
  us that suggests capability shape over more mode-file prose: remove the tool,
  do not ask politely.
- **Router-side patterns are independently useful.** Fast-path/slow-path
  filtering, thread pass-through, and inline-vs-spill context are all
  cost-reduction moves that do not depend on the worker layer, and the
  spill-behind-a-reference-ID idea maps directly onto how a leader lane should
  hand a worker a failing CI log.
- **Do not copy the parallelism.** The author's conclusion — parallel workers
  only for tickets that take 10+ minutes each, and only behind a rebase gate —
  is the correct reading, and it matches fleet practice of giving a worker one
  durable job rather than a queue of small ones.
- **No action taken.** This note records the article, the paper and the
  prototype only. No lane, mode file or merge procedure was changed.
