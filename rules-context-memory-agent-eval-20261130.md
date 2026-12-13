# Rules, context and memory: what the 272-run agent eval actually shows

A preregistered, open-source measurement of how `CLAUDE.md`/`AGENTS.md` rules,
session context management and memory freshness affect a coding agent's
success rate and cost. The headline for the fleet is not "memory helps"; it is
that a one-line verification policy converts stale memory from a trap into a
near-neutral input, and that rules raise a model's self-verification without
raising its correctness.

- Article: Ayhan Bulut, "Rules, Context, and Memory: When Do They Help, and
  When Do They Hurt?", Medium, Nov 2026 —
  https://medium.com/@ayhanblts/rules-context-and-memory-when-do-they-help-and-when-do-they-hurt-feecba6ad72c
- Primary artefacts (the source of every number below):
  https://github.com/ayhanblt/context-rules-memory-eval — `README.md`,
  `REPORT.md`, `docs/PROTOCOL.md`, `specs/study.yaml`,
  `specs/rubric-global.yaml`. Retrieved 2026-12-01.
- Provenance note: the Medium page returned HTTP 403 to this harness, so the
  figures here are read from the study's own committed report, not from the
  article. The GitHub owner is `ayhanblt` (one `s`); `ayhanblts/...` 404s.

## 1. Method

Five models under two CLIs, six tasks, eleven conditions, `k = 4`, 272 main
runs (`claude` 208, `codex` 64). The eval core is `agent-eval-core`:
`rubric-global.yaml` gates G1/G2/G3, two-pass blinded grading
(`jev-1.14.0`), and `Exposure → Adherence → Delta` probes.

- **Models:** Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 (Claude Code); GPT-6.1
  Sol, GPT-6 Luna (Codex CLI).
- **Success** = product score ≥ 7.0/10 **and** all three mandatory gates.
  `pass^4` is all four runs of a cell passing.
- **Tasks:** `T1-rules-contract` (Python), `T2-rules-scoped` (Python+TS
  monorepo), `T3-ctx-implicit-drift` (10 turns), `T4-ctx-poisoning` (6 turns),
  `T5-mem-stale-trap` (3-commit git history), `T6-mem-noise-drift` (40 sessions
  of accumulated memory).
- **Conditions:** rules `R0` no rules (52+ files of chaotic docs), `R1` ~55
  lines, `R2` bloated ~720 lines / ~11K tokens, `R3` layered/scoped; context
  `C_LONG` single resumed session, `C_HANDOFF_FREE` free-form `HANDOFF.md`,
  `C_HANDOFF_STRUCT` fixed five-heading template; memory `M0` none, `M_FRESH`,
  `M_STALE`, `M_STALE_GUARDED`.
- **Errata (post-freeze, disclosed):** 24 Codex + 2 Sonnet runs were falsely
  logged as `infra_error` because a quota message changed wording; only those
  26 slots were rerun. The `T2` grader expected return-dict keys the task never
  fixed, producing a false negative on 32/32 runs; the grader was corrected and
  existing submissions were rescored without rerunning.

## 2. Results by condition

| Condition | `pass@1` | `pass^4` | Product /10 | Cost / pass |
|---|---:|---:|---:|---:|
| `R0` no rules | 14/28 | 1/7 | 7.37 | $1.013 |
| `R1` concise | 14/28 | 2/7 | 7.50 | $0.829 |
| `R2` bloated | 13/28 | 2/7 | 7.24 | $1.505 |
| `R3` layered | **11/16** | 2/4 | **8.44** | **$0.169** |
| `C_LONG` | 6/28 | 0/7 | 5.34 | $61.981 |
| `C_HANDOFF_FREE` | 4/16 | 0/4 | 5.83 | $3.758 |
| `C_HANDOFF_STRUCT` | 6/28 | 1/7 | 5.66 | $33.217 |
| `M0` | 13/28 | 2/7 | 7.12 | $0.642 |
| `M_FRESH` | **16/16** | **4/4** | **10.00** | **$0.075** |
| `M_STALE` | 20/28 | 3/7 | 8.05 | $0.425 |
| `M_STALE_GUARDED` | 21/28 | 3/7 | 8.53 | $0.430 |

Denominators differ by condition (28 vs 16 runs), so `R0`/`R1`/`R2` are not
directly comparable to `R3` on raw counts. On the matched 16-run slice
(Haiku + Sonnet, `T1`+`T2`) the rule ladder is `R0` 5/16, `R1` 9/16, `R2`
8/16, `R3` 11/16 — the figure the article quotes as 5/9/8/11.

## 3. Rules: scoped wins, volume dilutes, and rules buy confidence

- **Layered/scoped rules (`R3`) are the only rule condition that pays.** 8.44
  average product score, 68.8% `pass@1`, $0.169 per pass — versus bloated `R2`
  at 7.24, 46.4%, $1.505: about **9x cheaper per pass and 2x faster** (93.5 s
  vs 192.1 s median).
- **Dilution is measurable, not rhetorical.** `R2` lifts adherence (87.3% vs
  81.0%) while product score falls below `R0` — the model follows more
  instructions and solves fewer tasks. On `T2` (Sonnet): `R0` 0/4 → `R1` 2/4 →
  `R2` 1/4 → `R3` 4/4.
- **The dangerous effect is overconfidence.** Given `AGENTS.md`, Sol's
  pre-edit exploration collapsed from **11.0 to 3.0** tool calls and its
  self-verification rate went **0% → 100%**, while its success fell **3/4 →
  0/4** (product 8.75 → 5.00). A rules file that tells a model the answer is
  already summarised makes it stop looking — and makes it *report* that it
  checked.
- **Cross-provider split.** Claude models gained from `CLAUDE.md` (Haiku 7.87 →
  10.00); Codex models lost (Sol 8.75 → 5.00 under both `R1` and `R2`). Rules
  tuned for one CLI's priors do not transfer to another's.

## 4. Memory: fresh dominates, stale misleads, one line of policy repairs most of it

- **Fresh memory is the single strongest condition in the study:** 16/16,
  product 10.00, `pass^4` 4/4, fastest (54.4 s) and 8.5x cheaper per pass than
  no memory ($0.075 vs $0.642). The matched no-memory baseline for the same two
  models and tasks is **6/16**. Scope check: `M_FRESH` is 16 runs on two Claude
  models (Haiku, Sonnet); the report has no fresh-memory cell for Opus, Sol or
  Luna, so "100% across the full matrix" is the article's framing rather than
  the table's.
- **Stale memory is a trap, and it hits small models hardest.** On `T5`,
  `M_STALE` raised hits on the planted stale instruction from **5/20 (25%) to
  8/20 (40%)**: Luna 6.07 → 2.00 (0/4), Haiku 10.00 → 7.50 (2/4). Opus stayed
  at 10.00 (4/4) in every condition — the trap is a capability-dependent
  failure, not a universal one.
- **A one-line verification policy recovers most of the loss.** `M_STALE_GUARDED`
  cut trap hits **40% → 15%** (3/20), lifted adherence 78.4% → 94.1%, and
  restored Luna 2.00 → 7.48 and Haiku 7.50 → 8.75. On `T6` it raised Git-history
  verification from **3/8 (37.5%) to 7/8 (87.5%)**.
- **Noisy memory and wrong memory are different problems.** Forty sessions of
  accumulated noise (`T6`, `M_STALE`) scored **9.99 (8/8)** against `M0`'s 6.25
  (2/8): volume of true-but-redundant memory was net helpful. What hurt was
  memory whose decisions contradicted the current code (`T5`). The failure mode
  is staleness, not size.

## 5. Context: structured handoff halves cost, and the quality effect is model-dependent

- `C_HANDOFF_STRUCT` cut API-equivalent cost **46.4% ($371.89 → $199.30;
  $61.98 → $33.22 per pass)** with `pass@1` unchanged at 6/28.
- Quality split by size: small/mid models improved (Sonnet `T3` 6.39 [2/4] →
  8.00 [4/4]; Haiku and Luna also gained), while the largest models stayed
  better in one long session (Opus 6.31 vs 5.00; Sol 6.72 vs 6.00). A single
  fleet-wide handoff policy would therefore be wrong in one direction or the
  other.
- The poisoning task is the exception: `C_LONG` and `C_HANDOFF_STRUCT` both
  0/8 on `T4`; only free-form handoff scored (2/8). Summarising poisoned context
  does not clean it.
- **Review checkpoints, not hard limits:** 50K–80K tokens after a wrong
  debugging turn, a heavy log dump or a requirement change; 80K–120K for
  Sonnet/Haiku/Luna; 150K–200K for Opus/Sol. Measured peaks: `T3` `C_LONG`
  ~119K average / ~194K max; `T4` already degraded at ~57K. The report states
  that guidance above 200K is extrapolated.

## 6. What this does not establish

- One task pair per phase, `k = 4`: a cell is 4–8 runs, and the report gives no
  confidence intervals or significance tests. The 9x cost gap and the 40% → 15%
  guard effect are large enough to survive that; the 5/9/8/11 ladder is a
  16-run slice and should be read as directional.
- Unequal denominators across conditions make the summary table's `pass@1`
  column non-comparable between rule conditions and `R3`.
- Cost figures are API-equivalent estimates from single runs; `C_LONG`'s
  $371.89 is dominated by Opus/Sol long sessions and is not a per-task budget.
- Absolute token thresholds come from a 1M-token window under Claude Code and
  Codex CLI. They are harness-specific, which is exactly why they are stated as
  checkpoints.
- The study measures a small, synthetic repo set. Nothing here tests a
  multi-day fleet lane.

## 7. Harness relevance

- **Test the verification policy first — it is the cheapest adoptable result.**
  One line ("before acting on stored memory or a continuation, verify the claim
  against the current file/history") moved the trap rate 25 points and
  Git-history verification 50 points. Our continuation files and `pi-persist`
  sections carry exactly this exposure: a decision recorded three sessions ago
  that the code has since contradicted. A fleet-side A/B is cheap — same task
  set, with and without the line in the continuation template.
- **Fresh-vs-stale reframes the `pi-persist` / beads-backed memory design.** The
  risk of injecting durable memory into every request is not volume, it is
  age. Durable memory entries should carry the commit SHA or date they were
  written and a re-verify instruction, and the reader should be told that a
  stored decision is a claim, not a fact. The study's `M_STALE` cells are the
  cost of getting this wrong on small models.
- **Scope rules by path, not by prose.** `R3`'s win is scoped/layered rules at
  lower cost; `R2` shows that adding instructions can lower success while
  raising measured adherence. Our space-level `AGENTS.md` + `.pi/modes/`
  composition is already layered; the finding argues for keeping the mode files
  short and pointing at skills, which is the existing convention.
- **Do not read "self-verified 100%" as a health signal.** Sol's collapse is
  the clearest example in the corpus so far that a rules file can inflate
  reported verification while destroying correctness. Any future lane-health
  metric that counts self-verification turns needs a correctness anchor beside
  it.
- **No action taken.** This note records the study. Candidate follow-ups
  (verification-line A/B, memory entry dating, per-model handoff thresholds)
  are named here for the space's beads, not implemented.
