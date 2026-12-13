# SC2SE: From Self-Correction to Self-Evolution — agentic test-time learning for math reasoning

SC2SE is the test-time version of the self-improvement loop the
fleet has been probing: with the model parameters frozen and no
ground-truth answers as learning feedback, four collaborating agents
turn stepwise correction experience into reusable skills, and the
skills then guide the next round of solving. It is the other side of
FWSP — FWSP edits weights directly (forward-only, no backprop);
SC2SE does the same job, accumulating what the agent learns, at the
prompt / skill level. Two different levers on the same
self-improvement goal, and the comparison between them should be
kept explicit rather than treating them as the same thing.

- Paper: Rui Zou, Yutao Zhu, Mengqi Wei, Ji-Rong Wen (Gaoling
  School of Artificial Intelligence, Renmin University of China;
  National Engineering Research Center of Educational Big Data,
  Central China Normal University) — "From Self-Correction to
  Self-Evolution: Agentic Test-Time Learning for Mathematical
  Reasoning" — arXiv:2612.03069v1, submitted Dec 2, 2026 —
  https://arxiv.org/abs/2612.03069v1
- Retrieved: 2026-12-03, abstract + full HTML text. Figures below
  are the paper's own, from its same-pool setup; see §5 for the
  caveats that travel with them.
- Filed at Tom's direction, from today's feed: a new paper that
  looks directly relevant to the harness self-improvement work.

## 1. What SC2SE is

An agentic test-time learning framework for mathematical reasoning.
Model parameters stay frozen; ground-truth answers are used only
for independent scoring of experimental results, never as learning
feedback. Four collaborating agents run a loop:

1. **Problem solving** — the solver agent generates a solution
   with the current skill library.
2. **Stepwise correction** — the correction agent follows a
   verification plan, gathers evidence with mathematical tools as
   needed, and revises the solution until verification passes or
   the correction budget is exhausted.
3. **Skill evolution** — the skill-evolution agent distills
   problem-solving guidance from the current round's correction
   experience and aggregates / rewrites it with the existing
   skills, reconciling duplicates or conflicts while retaining
   applicability conditions. Edits within the per-round proposal
   limit add, replace, or delete skills.
4. **Role calibration** — the calibration agent checks each skill's
   suitability for the *solver* role, before and after skill
   aggregation. This is the step that makes the idea work: a
   diagnosis of an existing solution ("this division omitted the
   zero case") is not solver guidance until it is rewritten as an
   action the solver can take from the problem conditions ("before
   dividing by an expression containing an unknown, check the zero
   case"). Statements tied to the current verification findings or
   to the correction process are revised or discarded, and because
   aggregation merges and rewrites guidance, suitability is
   rechecked afterwards.

The loop: correction → skill accumulation → skill-assisted answering
→ further correction. In the main experiments SC2SE starts from an
empty library and performs four skill-update rounds on each dataset;
after four rounds the final library is fixed, and skill-assisted
initial answers and their further-corrected counterparts are
evaluated separately.

The paper situates itself against Reflexion / ExpeL (reflective
memory / natural-language experience), LEAP (principles distilled
from errors, but with reference answers), Dynamic Cheatsheet and
ACE / ReasoningBank / EvoLib (continually maintained memories,
playbooks, and skills). Its claim to be different is the
combination: stepwise programmatic correction as the experience
source, plus role calibration as the transformation that makes the
distilled guidance usable by the solver.

## 2. Results

Same-pool evaluation: four base models, five public mathematics
datasets, 30 problems from each of the first four datasets and all
50 from AMO-Bench (170 problems per model). Models: DeepSeek-V4.1-
Flash, DeepSeek-V4-Pro, Qwen3.6-35B-A3B, GPT-5.6-Luna. Datasets:
AIME 2024, AIME 2025, BRUMO 2025, HMMT February 2025, AMO-Bench.
Each model maintains a separate skill library per dataset. Baselines
compared: Reflex, Self-Refine, Self-Reflection, CheckList, CoT-Tool,
ProgCo, ProgCo-Py, Dynamic Cheatsheet, ACE.

Main table, mean accuracy across the four models:

|  | Mean ACC |
|---|---|
| Base (shared initial answers) | 42.2% |
| Best baseline, Self-Refine | 50.3% |
| SC2SE, skill-assisted initial answers | 47.1% |
| **SC2SE, after further correction** | **64.6%** |

- **+14.3 percentage points** over the highest-mean-accuracy
  baseline (Self-Refine, 50.3%). Per model, corrected: DeepSeek
  Flash 74.7% (+21.8 over its base), DeepSeek Pro 70.0% (+31.2),
  Qwen 35B 65.3% (+11.8), GPT Luna 48.2% (+24.7). DeepSeek Pro's
  +18.8-point gain over its best baseline is the paper's evidence
  the benefit is not confined to strong starting models.
- Skill-assisted initial answers alone (47.1%) already beat both
  RSI baselines compared, Dynamic Cheatsheet (42.8%) and ACE
  (44.1%). Further correction adds 17.5 points on top of the
  skill-assisted initial answers.
- SC2SE beats the corresponding best baseline in 19 of 20
  model–dataset combinations (the exception: Qwen 35B on AIME 2025).
- Repair vs regression: SC2SE repairs 47.1% of shared-initial-answer
  errors while limiting regressions on initially correct answers to
  5.7% — repair gains substantially outweigh regression losses,
  and the repair rate exceeds both comparators' (ProgCo, ACE).
- Ablation: on Flash, Pro, and Qwen 35B, the full method still
  outperforms a no-skill reference after correction, so the gains
  from skill accumulation extend from initial answering through
  subsequent correction. On GPT Luna, final accuracy with skills
  was lower than the no-skill reference but higher than the
  empty-library control in the same implementation — the one
  counter-signal in the main results, worth keeping in view.

Transfer, tested separately from the same-pool main experiment:

- **Leave-one-dataset-out:** with DeepSeek Flash, skill-assisted
  initial answers achieve 60.0% ACC vs 52.9% for Base.
- **New problems from a later year:** pooled libraries tested on
  AIME 2026 and HMMT February 2026 improved initial accuracy by
  6.35 percentage points for both DeepSeek Flash* and GPT Luna
  (Flash* is an updated API version — by the time these tests ran,
  the submission's Flash version could no longer be selected).
- **Against EvoLib** (a skill-accumulation comparator, Appendix
  B.3): on DeepSeek Flash*, SC2SE achieved 76.5% accuracy, 10.6
  points above EvoLib's 65.9%.

Cost is reported in Appendix E (time per phase, context
compression, model calls and tokens per problem on DeepSeek Flash),
not in the main results — the +14.3-point gain is not a free one,
and any fleet borrowing would need to price the correction +
skill-evolution calls against it.

## 3. Harness relevance — the three connections

**FWSP is the other lever.** FWSP edits weights directly,
forward-only, no backprop: probe & localise, compile via four
closed-form operators, verify & rollback. SC2SE accumulates the
same kind of learned guidance at the prompt / skill level, with
parameters frozen. The two are complementary in principle — a
weight edit is durable and silent, a skill is inspectable,
editable, and revocable — and the fleet should keep the comparison
explicit: which learned guidance belongs in weights, which belongs
in a skill library, and what happens when the two disagree. The
FWSP filing rule (Dec 3: only the FWSP paper goes to Yellowstone
research / the Harness Research space from that sweep; the rest
is talked about first in the Model Training chat) does not cover
SC2SE — SC2SE was sent here explicitly by Tom.

**It rhymes with the memory study.** The rules / context / memory
eval already filed in Harness Research found fresh memory took task
success 6/16 → 16/16, and a one-line verification policy cut the
stale-information trap rate 40% → 15%. SC2SE's skill accumulation
is that same idea — learned guidance carried forward — but
generated by the agent itself at test time instead of handed to
it. The difference is the source of the guidance, not the shape of
it. That also imports the memory study's warning: accumulated
guidance goes stale, and a skill library needs the same
invalidation / verification discipline as a memory store. SC2SE's
role calibration and its add / replace / delete proposal step are
a start on that, not a complete answer — there is no temporal
invalidation in the paper, and the same-pool setup means the
library is never tested against a world that changed underneath it.

**It touches the decision-models thread.** A skill that says "you
already solved this shape, stop here" is a cheaper cousin of the
termination-lag observer: termination lag burns a median 35–60%
extra tokens after a task is done, and stage one prompt-based
observer steering is delivered while stage two shadow-testing of a
decision model is still in triage. A skill library that encodes
"this shape is done when X holds" could cut some of that lag
without a second model watching — but only if the skill is trusted,
which is exactly the role-calibration problem. Worth a line in the
filing, and worth an experiment before a claim: does a
SC2SE-style skill library, learned from a lane's own correction
history, reduce termination lag on fleet tasks, or does it just
add another prompt layer the lane has to read?

**The four-agent split is the part worth weighing.** Solver,
corrector, skill-evolver, calibrator is a cleaner separation than
the fleet's current single-lane self-improvement (a lane revises
its own prompt / skill files). The calibrator role in particular
has no fleet analogue: nothing in the fleet currently checks
whether a distilled lesson is actually usable by the agent that
will have to apply it, as opposed to true of the case it came
from. If any part is borrowed, borrow the calibrator first — or
at least the check it performs: rewrite every distilled lesson as
an action conditional on the problem conditions, and discard it if
it can't be rewritten that way.

## 4. What this does and does not support

- **Dec 2 preprint, self-reported, not independently replicated.**
  Numbers are the authors' own, on their own same-pool setup.
  No public code link was seen on the arXiv page at filing.
- **Same-pool is the headline, and it is also the caveat.**
  Skill learning and evaluation use the same fixed problem pool in
  the main experiment — the library is learned on the problems it
  is then scored on. The transfer tests (leave-one-dataset-out,
  AIME 2026 / HMMT Feb 2026) are the evidence that the skills are
  not just memorised answers, and they are much smaller gains
  (+6.35 points, +7.1 points on Flash leave-one-out) than the
  +14.3-point headline. Quote the transfer numbers when the
  question is "does it generalise", not the headline.
- **Math reasoning only, so far.** The transfer to coding /
  agentic fleet tasks is unproven — which is exactly the question
  the fleet would need to answer before borrowing the pattern.
  Math has stepwise programmatic verification (a checker can
  verify a step); fleet coding tasks have tests, but the "step"
  being corrected is a much longer, messier unit, and the
  corrector's feedback is correspondingly noisier.
- **One counter-signal:** GPT Luna's final accuracy with skills
  was lower than the no-skill reference. Skill accumulation is not
  uniformly helpful across models.
- **No action taken.** This note records the paper and its
  connections. No mode file, prompt, lane launch, or model pin was
  changed; §3 is analysis for a future decision, not a proposal.

## 5. Sources

- Paper: https://arxiv.org/abs/2612.03069v1
- Full text: https://arxiv.org/html/2612.03069v1
- FWSP filing: `Code/yellowstone/research/fwsp-forward-weight-space-programming-20261203.md`
  (Harness Research space doc 37)
- Memory study: rules / context / memory eval, filed in Harness
  Research (fresh memory 6/16 → 16/16; verification policy
  40% → 15% stale-information trap)
- Decision-models thread: termination lag, median 35–60% extra
  tokens after a task is done; stage one observer steering
  delivered, stage two shadow-testing in triage
