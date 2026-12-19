# HarnessWorld: Learning to Look Ahead for Efficient Recursive Self-Improvement of Agent Harnesses

Filed Dec 12, 2026, Harness Research chat, at Tom's request ("Read the paper").
Verified against arXiv abstract + full HTML Dec 12, 2026.

- Authors: Jiakang Yu, Yun Chen, Jian Yang, Pinyan Lu, Guanhua Chen
  (SUSTech / Jianghan / Shanghai U. Finance & Economics / Beihang)
- arXiv:2612.15249v1, submitted Dec 9, 2026, cs.AI
- https://arxiv.org/abs/2612.15249
- No public code link seen in abstract page. Preprint, self-reported,
  not independently replicated.

## Claim

Recursive harness self-improvement is evaluation-bound: testing each
candidate edit on real tasks burns model calls and environment
interactions, most for edits that get discarded. A learned world model
that predicts edit effects can cut that cost — but one-step prediction
undervalues edits that enable later gains, and a fixed predictor goes
stale as harness/edit distribution shifts. HarnessWorld: multi-step
lookahead over predicted edit paths + online world-model updates from
accepted AND rejected edits. Headline: higher overall score than
exhaustive evaluation on both benchmarks, >60% fewer scored task
executions, GPU hours -44.2% AppWorld / -42.9% ScienceWorld.

## Method

State S = (harness H, behaviour state B, outcome state O). B is a
natural-language summary of recurring behaviour patterns aggregated
from held-in execution traces (Behavior Descriptor); O is held-in
performance measurements. Edit = state transition; Apply(H, edit) is
deterministic code transformation, consequences unknown.

Roles, all fixed except World Model: Task Agent, Proposer (generates
candidate edits, temp 0.7), Behavior Descriptor (shares model with
Proposer, different prompts), World Model (predicts successor B and
O given domain description, current state, edit). All four roles
Qwen3.8-27B BF16, thinking disabled, 262k context, 2x NVIDIA L40.
Online updates train only World Model LoRA (r=8, alpha 16, q/v proj,
AdamW lr 2e-5, 3 epochs/update, max seq 16,384).

Per round (T=10 rounds, K<=4 candidates):
1. Proposer samples up to K candidate edits from current state.
2. Lookahead: each candidate starts a hypothetical path, depth D=4
   AppWorld / D=3 ScienceWorld. World Model predicts successor
   state; Proposer samples ONE continuation edit conditioned on
   predicted state; repeat. Path terminates at depth, invalid
   continuation/prediction, or repeated harness.
3. Path value = weighted average of predicted held-in scores,
   raw weights (0.7, 0.2, 0.1, 0.05) — heavily front-loaded;
   early-terminated paths carry last score forward.
4. Evaluate ONLY first edit of highest-value path on real held-in
   AND held-out tasks. Rejected edit does not trigger next-ranked
   candidate — one real evaluation per round, win or lose.
5. Acceptance: two-split non-regression — held-in >= current AND
   held-out >= current, at least one strict. Else retain current.
6. Online learning: observed transition (accepted or rejected) added
   to cumulative experience set; World Model LoRA retrained on all
   accumulated transitions (autoregressive loss on B+O targets).
   Held-out traces/scores excluded from states, inputs, targets;
   held-out score only gates acceptance/reporting.

Edit surface (AppWorld, DeepAgents-based): registered hooks only —
prompts/instructions (system, bootstrap, execution, verification,
failure-recovery, multimodal), build_tools, middleware_policy,
build_subagents, subagent_call_policy, build_skills, skill_bundle,
build_permissions, build_interrupt_on. Initial harness: default
prompt, one AppWorld python tool, empty subagents/skills/memory/
permissions. Governed edit surface, not arbitrary code rewrite.

## Setup

AppWorld: 90 held-in / 57 held-out tasks, TGC primary, 2 rollouts/
task, 50 interaction limit. ScienceWorld: 120 held-in / 60 held-out,
Mean Final Score, 100 step limit. Overall = task-weighted average
of the two splits USED DURING EVOLUTION (held-out informs
acceptance — see caveats). Baselines: Full Evaluation (evaluate all
candidates, pick best held-in), Random, Direct (Proposer picks),
Self-Reflection, Frozen WM pointwise/listwise/multi-step,
In-Context Memory WM, Online WM single-step. Selection methods
evaluate <=1 candidate/round; same splits, same K.

## Results (paper's own)

AppWorld overall TGC: initial 33.0% -> HarnessWorld 63.6% vs Full
Evaluation 61.9%. BUT held-out: 71.1% vs Full 71.9% (lower);
held-in 58.9% vs 55.6% (higher). Executions 3,234 vs 8,634
(-62.5%); GPU 90.7h vs 162.6h (-44.2%). Best other selector Online
WM single-step 55.8% overall / 57.0% held-out at 77.3 GPU h —
HarnessWorld +7.8pp overall for +13.4 GPU h at equal executions.
HarnessWorld reaches final score round 9; Full round 5.

ScienceWorld overall: initial 38.0 -> 49.5 vs Full 48.6. Held-out
45.1 vs Full 46.9 (lower); held-in 51.8 vs 49.4. Executions 3,960
vs 10,440; GPU 48.1h vs 84.2h (-42.9%). Flat 43.1 rounds 2-6,
largest gain round 7 to 49.5. Random/Direct/Self-Reflection
selectors ~39-41 overall — selection quality is doing real work,
random edit acceptance barely beats initial.

Selection quality (10 shared AppWorld candidate pools from Full
Evaluation parents): Hit@1 60% (6/10) vs Frozen multi-step 50%,
Random 20%; mean regret 3.78pp vs 4.11 frozen; Spearman rho 0.22
(best, but weak in absolute terms); first-step MAE 8.39pp.
Online adaptation: regret reduction vs frozen slightly negative
after 1 transition, positive after, dips at 4 and 6, +0.33pp
after 9 transitions. Small-sample, noisy.

Behaviour-state ablation (AppWorld overall): full 63.6; w/o output
behaviour 56.8; w/o input behaviour 54.4; w/o behaviour state
49.7 (-13.9pp). Predicting HOW the agent will behave, not just
score, is load-bearing for proposer continuation quality.

Depth sensitivity AppWorld overall/GPUh: D2 56.8/81.8, D3
61.9/84.8, D4 63.6/90.7, D5 59.5/92.4. Non-monotone, single run
per depth — D4 optimum may be noise.

Unseen test (AppWorld test_normal, 168 tasks, Appendix D):
Qwen3.8-27B initial 34.8 -> Frozen pointwise 41.1 ->
HarnessWorld 58.9. Qwen3.5-9B all roles: initial 11.0 -> 16.4 ->
18.2 (held-out 13.2 -> 16.7 -> 20.2). No Full Evaluation or
Online-single-step unseen-test numbers — strongest baselines
omitted from the only clean generalisation comparison.

## Caveats / adversarial read

- Headline "higher overall" is a weighted average including
  held-in, where HarnessWorld wins, and held-out, where it LOSES
  to Full Evaluation on both benchmarks (71.1<71.9, 45.1<46.9).
  Held-out is reused every round in the acceptance gate, so it is
  a validation split under selection pressure, not a test set;
  overall is not a generalisation claim. Unseen test exists but
  omits Full/Online baselines.
- Efficiency claim is the strong one and survives scrutiny:
  executions -62.5%/-62.1%, GPU -44%/-43% end-to-end including
  proposer, descriptor, world-model inference and LoRA updates.
  But note selector baselines are far cheaper still (Random
  56.5 GPUh AppWorld) — HarnessWorld spends +34 GPUh over Random
  to buy selection quality. Full Evaluation is a strawman cost
  baseline if nobody would evaluate all candidates anyway; the
  honest comparison is vs Online single-step: +7.8pp for +17%
  GPU. That trade may or may not clear.
- One run per configuration, T=10, K=4, no seeds/error bars
  reported. Round-7 ScienceWorld jump and D4>D3>D5 pattern are
  consistent with high run variance. Selection-quality n=10 pools.
- Predictor quality is modest: rho 0.22, MAE 8.39pp, regret
  3.78pp. Lookahead amplifies a weak predictor through proposer
  continuations conditioned on predicted behaviour — behaviour
  ablation shows this helps here, but compounding prediction
  error is unmeasured; authors flag measuring how often deeper
  lookahead changes first edit as future work.
- Same backbone all roles, thinking disabled. Proposer=predictor=
  task agent model: correlated blind spots; transfer to
  heterogeneous fleet (Ember leaders, Qwen workers, Flash) unproven.
  9B backbone gains much smaller in absolute terms.
- Acceptance gate uses held-out every round: with T=10 and
  non-regression on both splits, gate is conservative; rejected
  rounds waste the round (no fallback candidate). Efficiency
  accounting includes those wasted evaluations, to their credit.
- Benchmarks are interactive but bounded (AppWorld APIs,
  ScienceWorld text). Transfer to open-ended coding/fleet harness
  edits unproven. Edit hooks are registered/governed — closer to
  Starla behaviour artifacts than to Gödel Agent monkey-patching.

## Connections to filed work

- Waiting for Gödel (arXiv:2612.06167, doc #48): evolved editors
  not reliably better at editing, mostly cheaper. HarnessWorld
  attacks the cost side directly and does not claim editor
  improvement — proposer fixed, predictor learns. Consistent:
  gains from selection efficiency, not compounding editor quality.
  Their acceptance gate (non-regression both splits) is the
  RACE-style gated acceptance we keep recommending, implemented.
- RACE (arXiv:2612.03366, doc #39): leave-out valuation = measured
  utility before keeping a rule. HarnessWorld = predicted utility
  before evaluating an edit. Complementary: predict to shortlist,
  measure to accept. Their rejected-edit training data is the
  negative evidence RACE-style valuation needs.
- SC2SE (doc #38): accumulates skills, no survival test.
  HarnessWorld survival test is strict (both splits non-regress).
- Freehand (doc #40): strip presets for frontier models.
  HarnessWorld edits within registered hooks — scaffolded
  self-improvement; initial harness near-empty, evolution adds
  structure. Opposite direction, weaker model (27B, no thinking):
  Freehand reversal line predicts scaffolding helps here.
- Starla: registered edit hooks + versioned behaviour artifacts +
  capability scopes is the governed surface this method needs.
  World-model lookahead over Starla behaviour-artifact versions,
  with manifest-diff gate (tightening auto, loosening human) as
  acceptance constraint, is a concrete composition. Behaviour
  state B = Starla session/behaviour summary; predicted B guides
  next artifact proposal.
- Yellowstone/fleet: candidate mode/prompt/skill edits are exactly
  K-candidate pools evaluated expensively by lane time. A cheap
  predictor (even rho 0.22) shortlisting one edit per round for
  real canary, trained online on accepted/rejected bead outcomes,
  maps to swarm-qgoov canary discipline. But fleet eval is not
  benchmark-scored; outcome state definition is the hard part.
- Decision models / termination: predictor-as-selector is the
  same shape as decision-model observer — small model judging
  trajectory/edit value, gated by measured outcome.

## Take

Efficiency result credible, performance-superiority claim weak
(held-out loses, overall is evolution-split average, unseen test
omits strong baselines, single runs). The durable ideas:
(1) predict behaviour, not just score — ablation -13.9pp without;
(2) train predictor on rejected edits too; (3) lookahead value
front-loaded weights, evaluate first edit only, strict two-split
non-regression acceptance; (4) governed edit hooks make RSI
auditable. For us: composition with Starla artifacts + RACE
acceptance + editor-swap measurement is the research direction;
no implementation authorised by this filing.
