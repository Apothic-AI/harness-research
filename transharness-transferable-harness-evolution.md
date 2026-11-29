# TransHarness: From Benchmark Overfitting to Transferable Harness Evolution

Research note, 2026-11-28. Every figure below was read off the paper itself, not taken from the
brief that commissioned this note; where the paper is internally inconsistent or ambiguous, the
inconsistency is recorded rather than smoothed over.

- Paper: *TransHarness: From Benchmark Overfitting to Transferable Harness Evolution*
- Abstract page: https://arxiv.org/abs/2611.33757v1
- Full text (HTML): https://arxiv.org/html/2611.33757v1
- Submitted: v1, Wednesday 25 November 2026, 04:15:25 UTC (cs.AI; 22 pages, 8 figures, references
  and appendices included). DOI 10.48550/arXiv.2611.33757.
- Authors: Tianze Xia, Zimo Wang, Heng Tong, Zhaoxiang Liu, Shiguo Lian, Fan Huang, Wenyu Liu,
  Yunchao Wei, Xinggang Wang. Equal contribution is declared; Xinggang Wang is the corresponding
  author. Affiliations: Huazhong University of Science and Technology (Wuhan), Unicom Data
  Intelligence / China Unicom (Beijing), Xiamen University, and Beijing Jiaotong University.
  Tianze Xia submitted the preprint.

## What harness evolution is

A coding agent is a model wrapped in a harness: the scaffolding that decides what the model is
shown, which tools it may call, how tool output is interpreted, when the loop retries, and when
the agent is allowed to declare a task finished. Harness evolution keeps the model's weights fixed
and improves that scaffolding instead — prompts, checks, retry and recovery behaviour, verification
steps, the points at which the harness interjects a correction. It is attractive because it is
cheap relative to training and because it can be applied to an already-deployed model. The paper's
own framing is that harness evolution "offers a path to improving coding agents without updating
model weights".

## The problem: benchmark overfitting

An evolved harness can gain on the tasks that drove its evolution and lose on everything else. The
paper's worked example is its own reproduction of Meta-Harness: that method gains 2.0 points on
the authors' independent evolution set but *loses* 4.1 points on DeepSWE v1.1. The paper also
cites a case in HarnessOpt-Bench where an evolved simple Python harness still trails the mature
OpenCode harness under the same model and held-out tasks.

The mechanism it names is arithmetic, and it is the part of the paper most worth carrying away.
With base success rate `p0`, rescue rate `r` (evolved succeeds where base failed) and regression
rate `q` (evolved fails where base succeeded), the net change is

    Δ = (1 − p0)·r − p0·q

so a positive gain requires `q < ((1 − p0)/p0)·r`, and the ceiling on any gain is `1 − p0`. A
strong base therefore has few failures left to recover and much already-working behaviour to
break: at high `p0` the tolerable regression-to-rescue ratio collapses. This is why improving a
strong agent in a mature harness is harder than improving a weak agent in a minimal one, and it is
why the paper reports recovery and regression as two separate quantities rather than a single
delta.

This is the same failure mode flagged in the Amazon ARC-AGI-3 harness study
(https://arxiv.org/abs/2610.30499, *Can LLMs Improve Their Own Harness? A Controlled Study on
ARC-AGI-3*), which found that development gains overstate held-out improvement: two revisions
raised mean held-out Relative Human Action Efficiency by only 2.80 points, with a 95% interval of
[−1.44, 7.35] that crosses zero. Two independent 2026 papers, same shape of result.

## Method

### Where policies come from

TransHarness evolves *intervention policies* from same-task success/failure contrasts. Starting
from the base harness, it takes a pair of executions of the *same* task — one that succeeded, one
that failed — has an author diagnose the divergent decisions, and derives a reusable principle
from them. Diagnoses that yield no reusable principle can be declined.

### What a policy is

Each policy `u = (s, g, c)` is a location, a trigger and some guidance:

- `s`, the harness location: model calls, tool calls, context updates, or completion.
- `g`, an executable trigger over observable execution context (history and current event). When it
  fires, the harness injects guidance at that location.
- `c`, diagnostic guidance: what to check and correct, grounded in the *current* task's
  requirements and evidence.

The distinction that matters is that `c` is explicitly **not** a prescribed fix. The paper's own
example: a completion policy originally said "run the existing tests and fix any failures"; review
found a case where that instruction forced an unrelated repair, so it was rewritten to repair
failures caused by the current change and report unrelated ones. The trigger transfers; the
resolution stays responsive to the task in front of it. The paper's Koota case shows the intended
behaviour: after local tests pass, the policy prompts a requirement audit, the agent notices
untested NOT-update behaviour, adds a test and repairs a cache key.

### Two honesty filters

Both exist to stop the evolution from memorising source-specific solutions:

1. **Cross-task replay.** Each candidate is replayed against `N` trajectory pairs from *other*
   source tasks, recording activation on failed-only, success-only, and both. The gate rejects
   candidates whose event-triggered activation is near-indiscriminate (`n±/N ≥ 0.9`) and candidates
   that fire more often on *successful* executions than on failed ones (`n− < n+`).
2. **Independent semantic selection.** Surviving candidates are judged on the frozen candidate and
   its motivating pair *with the replay statistics withheld*: is the diagnosis supported, is it
   independent of the source solution, are the corrective actions grounded in a failed check or an
   explicit task requirement. A candidate is kept only if all three verdicts pass. The selector
   accepts or rejects; it does not edit.

The split is deliberate: a credible diagnosis can still trigger indiscriminately, and a selective
trigger can still carry an unjustified correction, so the two filters catch different failures.

### Isolation from the target

Policies are **frozen before any target evaluation**. The evolution set is built from SWE-bench Pro
by difficulty-ranked selection with repository-coverage constraints: 100 tasks spanning eleven
repositories, three executions each, for 300 trajectories. It shares **none** of DeepSWE's 91
repositories. The paper quantifies the resulting shift as total-variation distance between task-type
and application-domain distributions; replacing a benchmark-internal evolution set with this
independent one raises mean domain distance from 0.13 to 0.70 against DeepSWE and from 0.18 to 0.64
against Terminal-Bench.

## Results

### The two headline configurations

DeepSWE v1.1 is 113 tasks; Terminal-Bench 2.1 is 89. All of this note's deltas are percentages or
percentage points as appropriate, from the paper's main cross-benchmark table.

| Configuration | DeepSWE v1.1 | Terminal-Bench 2.1 |
|---|---|---|
| DeepSeek V4.1 Flash (1017), Mini-SWE / Terminus 2 | 73.2 → **76.4** (+3.2) | 84.3 → **86.5** (+2.2) |
| DeepSeek V4.1 Flash (1017), DeepSeek Harness | 70.8 → **75.2** (+4.4) | 89.9 → **95.5** (+5.6) |

### The other four configurations

| Configuration | DeepSWE v1.1 | Terminal-Bench 2.1 |
|---|---|---|
| Qwen3.8-Flash-Next, Mini-SWE / Terminus 2 | 65.5 → 69.0 (+3.5) | 85.4 → 86.5 (+1.1) |
| Qwen Code | 55.8 → 63.7 (+7.9) | 86.5 → 89.9 (+3.4) |
| GLM-5.3 Flash, Mini-SWE / Terminus 2 | 63.4 → 67.3 (+3.9) | 77.5 → 82.0 (+4.5) |
| ZCode | 60.2 → 61.9 (+1.7) | 82.0 → 83.1 (+1.1) |

Two of those rows are named after a *native harness* rather than a model, and the table does not
restate the model on them; from the model/harness list in Section 4.1 the pairing is Qwen Code with
Qwen3.8-Flash-Next and ZCode with GLM-5.3 Flash. Reading the rows that way is an inference from
that section, not something the table row itself asserts.

Reference public scores in the same table, for scale: GPT-6 Astra (Mini-SWE / Terminus 2) 74.0 /
89.9; Claude Opus 5 74.0 / 89.1; GPT-5.6 Sol 73.0 / 89.5; Claude Fable 5 70.0 / 84.6.

### Recovery versus regression

The paired outcomes are where the method's claim actually lives. On DeepSWE, TransHarness recovers
13.0% of paired executions and regresses 9.7%, the lowest regression rate among the compared
evolution methods. In raw counts: 259 of 339 executions solved versus 248 for the base harness, with
44 recoveries and 33 regressions.

For contrast, on the same model, harness and source trajectories: Self-Harness recovers 13.3% and
regresses 13.0%, and RRSI recovers 11.5% and regresses 11.2% — both a net +0.3 points. TransHarness
keeps Self-Harness's recovery rate and roughly a quarter less regression. That, not the headline
delta, is the paper's actual result.

### Cost

Evolution cost on the DeepSWE comparison is 132.7M tokens for TransHarness, the lowest among the
compared methods. The explanation is mechanical: fresh source executions are over 99% of the
recorded evolution tokens for Meta-Harness and Self-Harness, whereas TransHarness replays archived
trajectories for its trigger checks and spends its new tokens on review instead of re-execution.

### Which part does the work

Ablations on DeepSWE v1.1, each changing one thing in the runtime design:

| Variant | DeepSWE | Recovery | Regression |
|---|---|---|---|
| TransHarness (7 reviewed interventions) | **76.4** | 13.0 | 9.7 |
| Same guidance, delivered at first eligible event instead of the learned trigger | 72.6 | 12.7 | 13.3 |
| Evidence-based reassessment replaced by a prescribed correction | 65.5 | 8.8 | 16.5 |
| Prescribed correction + early activation combined | not stated in the text | not stated | 17.7 |
| No construction review (14 unreviewed interventions, separately built set) | 67.3 | fewer than reviewed | more than reviewed |

The reading is consistent across rows: the *trigger* mainly protects working executions (removing
it costs only 0.3 points of recovery, 13.0 → 12.7, but raises regression from 9.7 to 13.3), while
the *diagnostic* framing is what
buys recovery (fixing the correction in advance drops recovery by 4.2 points and raises regression
by 6.8). Review is the largest single effect, 76.4 versus 67.3 — but see the caveat below, that
comparison is not a clean ablation.

Two supporting analyses point the same way. In the source-budget study, harnesses built from 25 and
50 evolution tasks fall *below* the base; 75 tasks gains 1.2 and 100 tasks gains 3.2. The 50-task
harness actually recovers more failures than the 100-task one yet regresses 17.1 points against
9.7 — the better result comes from disrupting fewer successes, not from rescuing more failures.
On compositional out-of-distribution tasks, the DeepSeek configurations improve on all four
variants the paper reports (Mini-SWE +14.6, Terminus 2 +4.1 for the two it states numerically).

## Two things the abstract's numbers do not mean

1. The abstract says 76.4 "surpasses GPT-6 Astra by 2.4". Section 4.3 separately says TransHarness
   "exceeds the base harness and strongest comparator by 3.2 and 2.9 points". Both are in the
   paper and they are not in conflict: 2.4 is the gap to GPT-6 Astra under Mini-SWE (76.4 − 74.0),
   while 3.2 and 2.9 are the gap to the DeepSeek base harness (76.4 − 73.2) and to the strongest
   *evolution* method in the controlled comparison. One names a public model score; the other names
   the comparison against methods that were run under the same model, harness and source
   trajectories. Neither corrects the other. (Section 4.3 does not state the comparator's own score;
   2.9 is only given as a difference.)
2. On Terminal-Bench 2.1, 89.9 is **both** the DeepSeek Harness base score and GPT-6 Astra's
   public score. So "95.5, 5.6 over GPT-6 Astra" and "95.5, 5.6 over the base harness" are the same
   number because the two reference points happen to be equal. They are not two independent
   margins, and the paper does not claim they are.

## Caveats

- **Preprint, not peer reviewed.** v1, submitted 2026-11-25, no venue. Everything here is the
  authors' own reporting.
- **N = 3 runs.** Each score is a mean over three independent runs. Per-run results on DeepSWE are
  80/83/85 base versus 87/87/85 evolved, i.e. per-run gains of +6.2/+3.5/0.0 and a mean of 76.4
  (+3.2). The across-run standard deviation is 1.0 point, which is small next to the reported mean
  gain and large next to the smallest per-run gain.
- **The headline gains are not statistically significant at 95%.** The paired confidence intervals
  for the gains over the respective base harnesses are [−2.4, 8.8] on DeepSWE and [−1.1, 12.4] on
  Terminal-Bench. **Both cross zero.** The paper reports these intervals accurately and does not
  claim significance, but a reader who takes "76.4" as a settled improvement is reading more than
  the experiment supports. The +5.6 on Terminal-Bench has the same status as the +3.2 on DeepSWE.
- **The tightest claim is the paired outcome counts, not the headline scores.** 44 recoveries and
  33 regressions out of 339 paired executions is the most directly evidenced result in the paper;
  it is also the one the ablations actually explain.
- **The headline model is DeepSeek V4.1 Flash (1017)**, which is the configuration this fleet
  runs by default. Its results are therefore the ones most likely to be reproduced here — and,
  because it is a strong base (73.2 on DeepSWE under Mini-SWE, 89.9 on Terminal-Bench under its
  native harness), the configuration where the regression/recovery arithmetic is least forgiving.
- **The construction-review ablation is not a clean one-variable comparison.** The 67.3% no-review
  variant "uses a separately constructed intervention set", per the table caption, so the 9.1-point
  gap confounds review with a different set of policies (14 versus 7).
- **One comparator was not at its best.** No RRSI candidate passed its own acceptance rule, so the
  authors evaluated "the candidate with the highest source success rate, breaking ties by lower
  token cost". The reported RRSI numbers are a best-effort baseline.
- **Rounding.** The paper states that scores, recovery/regression contributions and net gains are
  each rounded independently from full-precision outcomes, so displayed parts can disagree with the
  displayed total by 0.1 point. Deltas computed across rows should be read as ±0.1.
- **Table labelling is internally inconsistent in the HTML.** The main cross-benchmark results table
  carries the caption "Table 1: Results on DeepSWE v1.1 (113 tasks) and Terminal-Bench 2.1 (89
  tasks)", while Sections 4.1, 4.2 and 4.5 cite that same table as "Table 3"; Table 2, for its part,
  is a DeepSWE-only table about a shared source archive. This note therefore cites numbers by
  section and by what the table contains, not by table number. The figures themselves are not in
  doubt — every one of them appears consistently in the body text, the tables and the per-run
  appendix.

## Why this matters to us

The fleet's self-improvement loop already has the same shape: a `DECISIONS.md` entry records the
problem, the change, why that approach, what it was tested against, and what breaks if reverted.
What this paper adds is *measurement discipline* around the same instinct:

- **Recovery and regression are separate quantities, and only their difference is a score.** A mode
  file, skill, or harness edit is usually validated against the prompt that motivated it. That is a
  recovery measurement with the regression term unmeasured. The paper's arithmetic says that on a
  strong base the unmeasured term is the one that decides the sign.
- **The two filters have direct institutional analogues.** Cross-task replay — re-run the artifact
  against other tasks before adopting it — is what a worker lane's worktree plus a leader's
  multi-task check buys. Independent semantic selection, with replay statistics withheld, is the
  reviewer question "does this guidance depend on the specific case that produced it?", which is
  why review is separated from authorship and why a lane should not approve its own ask.
- **The cost figure is a decision input.** 132.7M tokens for one measured evolution pass, most of it
  spent on construction and source validation rather than fresh execution, is a plausible price for
  asking "does this harness change actually transfer?" before landing it. It is also a reminder
  that replaying archived trajectories is much cheaper than re-executing to test the same question.
- **The distribution-shift requirement is the hard part.** The evolution set had to share no
  repositories with the target, and harnesses built from 25–50 tasks fell *below* baseline. A
  fleet's equivalent of an in-distribution evolution set is "the last few prompts I happened to
  work on", and this is the paper's evidence about what that is worth.

The planning consequence for us is a separate document; this note stops at the measurement
vocabulary.

## Verification notes against the commissioning brief

Every figure in the brief was checked against the paper. All of them matched: the two headline
configurations and their base scores, the four secondary configurations, the public comparator
scores (GPT-6 Astra 74.0/89.9, Claude Opus 5 74.0/89.1, GPT-5.6 Sol 73.0/89.5), the paired intervals
[−2.4, 8.8] and [−1.1, 12.4], the 1.0-point across-run standard deviation, the recovery 13.0% /
regression 9.7%, the four ablation conditions, the 132.7M-token cost, the ">99% fresh source
executions" claim, and the per-run table (80/83/85 → 87/87/85, +6.2/+3.5/0.0, mean 76.4 / +3.2).
Three non-numeric points differ from the brief and are recorded above rather than silently fixed:

- The brief attributes the headline cross-benchmark figures to "Table 2"; in the HTML the main
  results table is captioned Table 1 and cited in the text as Table 3, and Table 2 is a
  DeepSWE-only table. Table numbering in this preprint does not resolve consistently.
- The brief's affiliation list omits Beijing Jiaotong University, the affiliation of one co-author.
- The "2.9 over the strongest comparator" sentence is in Section 4.3, not Section 4 generally, and
  the comparator's own score is not printed beside the difference.

Verified from https://arxiv.org/html/2611.33757v1 and https://arxiv.org/abs/2611.33757v1, read on
2026-11-28. The ARC-AGI-3 cross-reference was checked against https://arxiv.org/abs/2610.30499 on
the same date.