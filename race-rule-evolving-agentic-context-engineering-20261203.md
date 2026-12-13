# RACE: Rule-evolving Agentic Context Engineering — playbook maintenance as rule-level evolution

RACE tackles the same problem as SC2SE — improving agents with
frozen weights and little task-specific supervision — but from the
playbook side. SC2SE accumulates skills from correction experience;
RACE prunes rules by measured utility. Send the two as a pair: they
are the same self-improvement question answered two ways, and
RACE's gated protocol is the discipline SC2SE arguably lacks. A
skill that stops helping just sits in SC2SE's library. In RACE,
every rule has to prove its usefulness to stay in the playbook.

- Paper: Zihao Chen, Xiangyue Zhao, Peilin Zhao (School of
  Artificial Intelligence, Shanghai Jiao Tong University; Peking
  Union Medical College) — "RACE: Rule-evolving Agentic Context
  Engineering" — arXiv:2612.03366v1, submitted Dec 2, 2026 —
  https://arxiv.org/abs/2612.03366v1
- Code: https://github.com/ChenZihao0121/RACE
- Retrieved: 2026-12-03, abstract + full HTML text. Figures below
  are the paper's own; see §5 for the caveats that travel with them.
- Filed at Tom's direction, as the second of two papers from
  today's feed, paired with SC2SE. Companion note:
  `sc2se-self-correction-self-evolution-20261203.md`.

## 1. What RACE is

The paper's diagnosis of existing context-optimization methods:
they either rewrite the whole playbook at once (which erodes domain
knowledge) or accumulate new guidance append-only (which inflates
context and dilutes the guidance that matters). GEPA treats the
optimized context as a prompt-as-document — each iteration can
rewrite a monolithic artifact. ACE treats the playbook as a
playbook-as-log — execution-time insights are appended from single
sampled trajectories, preserving earlier knowledge but producing an
increasingly long and noisy context built on narrow behavioral
evidence. Both lack an explicit rule-level mechanism for estimating
which pieces of procedural knowledge actually improve downstream
agent behavior.

RACE reconceptualizes playbook maintenance as **rule-level
evolutionary optimization** — each rule is an individual with an
empirically estimated utility, and the playbook evolves through
variation, evaluation, and selection. Each rule is a versioned
record (id, section, text, lineage, mean utility estimate, pull
count); the playbook shown to the agent contains only active family
heads, and modifying a rule retires the old version and creates a
new one, preserving attribution for utility estimates. Each training
episode runs an integrated loop with three coupled stages:

1. **Tree-structured rollouts** expose contrastive behavioral
   evidence. Instead of sampling one independent trajectory, RACE
   builds a rollout tree via online branching: a deterministic seed
   trajectory at temperature 0, and after each non-terminal step a
   child branch may be spawned (nonzero temperature) sharing the
   prefix up to that step and continuing independently. Collapsing
   shared prefixes lets the LLM compare branches that diverge at
   the same decision point and isolate which action or reasoning
   choice led to success or failure, and output a compact reusable
   insight and a general rule-level lesson.
2. **UCB-guided leave-out valuation** estimates each rule's
   empirical utility. At each training step, k = max(1, floor(sqrt(M)))
   rules are chosen from the active pool by an Upper Confidence
   Bound score (mean estimate plus an exploration bonus that is
   larger for under-tested rules; unpulled rules are prioritised).
   The selected rules are removed as a group and the agent is
   re-evaluated deterministically on the same sample. Roughly: how
   much worse do rollouts get when this rule is removed? The score
   difference updates each selected rule's utility by EMA, and the
   playbook displays the Lower Confidence Bound as a conservative
   value score to guide downstream rule editing.
3. **A gated protocol** ensures only beneficial edits survive.
   The LLM receives the playbook with LCB scores, the reflected
   insight, and the task context, then proposes Add, Modify, or
   Delete operations. An edit is accepted only if a deterministic
   post-update rollout improves over the pre-update score or
   solves the sample; otherwise the LLM is retried up to 3 times,
   after which the pre-curation state is restored. Newly committed
   rules are initialised from the post-update gain, with one
   pseudo-pull.

The three stages are tightly coupled, per the paper: without
contrastive evidence the LLM lacks grounded behavioral signals for
extracting insights; without per-rule utility estimates it lacks
reliable guidance for preserving or revising rules; without
selective acceptance, noisy revisions can accumulate and
destabilise the rule pool.

## 2. Why leave-out valuation, not the LLM's own judgement

This is the paper's sharpest observation, and it is worth filing
on its own. ACE already has a bullet-level feedback mechanism: after
rollouts the model reviews the playbook and marks bullets helpful
or harmful, and those counts accumulate. RACE shows that mechanism
is a surface-level proxy, not a reliable estimate of a bullet's
actual contribution:

- In the final ACE playbook, only a small number of bullets have
  explicit positive or negative feedback; the majority remain
  unmarked — yet they stay in the prompt context, causing
  substantial token overhead.
- Pruning all Negative and Unmarked bullets greatly reduces token
  usage but also leads to clear performance degradation on
  GDVBench. Many useful bullets influence agent behavior implicitly,
  even though the LLM does not explicitly recognise them as helpful
  during rollouts.

So neither "keep what the model says helped" nor "delete what it
never praised" is a safe rule. The leave-out test — run the agent
without the rule and measure the difference — is the paper's
answer, and the UCB bonus is what makes it affordable: it probes
under-tested rules rather than re-testing the ones already known
to be good.

## 3. Results

Evaluated on three specialized tasks, all with the same backbone,
DeepSeek-V3.2, for every method, and the same training data,
evaluation splits, and tool environments. Baselines: GEPA and ACE.
Base agents: Search-R1 for search-QA, Retro-R1 for retrosynthesis.

- **GDVBench** (new benchmark, ClinGen Gene-Disease Validity
  curation — agent reads scientific papers, extracts experimental
  evidence, assigns structured classifications and scores per an
  expert-defined SOP). 100 train / 100 validation / 200 test.
- **Biomedical search-based QA** — PaperSearchQA and BioASQ;
  agent retrieves evidence from biomedical sources to answer
  domain questions. 100 train / 100 validation / 200 test for
  PaperSearchQA; 200 sampled for BioASQ.
- **Retrosynthesis planning** — Retro* and ChEMBL-1000; agent uses
  a product library and a single-step retrosynthesis model to
  construct feasible synthesis routes. 50 train / 50 validation /
  100 test for Retro*; 100 test for ChEMBL-1000.

Main results, additional context tokens = extra prompt tokens added
before the agent starts, relative to the base agent:

| Task | ACE | RACE | RACE playbook vs ACE |
|---|---|---|---|
| GDVBench, mean Jaccard | 45.80% | 46.28% | 56.3% fewer tokens (17,507 → 7,643) |
| Search-QA, mean accuracy | 56.0% | 60.0% | **57.4% shorter** (8,284 → 3,532 tokens) |
| Retrosynthesis, mean Pass@1 | 69% | 72% | 62.6% fewer tokens (6,857 → 2,566) |

- Search-QA: PaperSearchQA 67.5% → 70.0% (+2.5 points over ACE),
  BioASQ 44.5% → 50.0% (+5.5 points). Base agent mean was 45.75%.
- GDVBench: Jaccard 46.28% vs ACE 45.80% — essentially similar,
  with higher precision (52.32% vs 50.31%) and lower recall
  (64.23% vs 65.58%).
- Retrosynthesis: Retro* Pass@1 0.79 → 0.83, ChEMBL-1000 0.59 →
  0.61.
- **Of the three performance differences, only the Search-QA gain
  has a paired 95% confidence interval entirely above zero.**
  The GDVBench and retrosynthesis gains are not established that
  way — quote them as direction, not as proven wins.
- Offline cost: RACE took 25% longer than ACE on GDVBench, 38%
  longer on Search-QA, and 33% longer on retrosynthesis to
  optimise the playbook (1.25×, 1.38×, 1.33×). That cost is
  incurred once per learned playbook; the saving is paid back at
  inference time on every run that uses the shorter playbook.

Ablations (Search-QA / GDVBench, all with UCB selection):

- Adding tree rollouts to UCB alone raised mean Search-QA accuracy
  56.25% → 57.75%. Adding the gate to UCB alone *reduced* it,
  56.25% → 55.75%. Adding the gate to UCB *with* tree rollouts
  raised it 57.75% → 60.00%. The components interact — gating
  without contrastive evidence hurts; gating with it helps. The
  full configuration also achieved the best GDVBench Jaccard,
  precision, trend accuracy, and lowest normalised MAE.
- **Removing rules by final LCB:** ranking frozen-playbook rules
  by final LCB and removing each third separately — removing the
  low-LCB third beat removing the high-LCB third on all three
  source tasks, by a mean 3.69 points. Largest gap on Retro*:
  Pass@1 reached 92% after removing the low-LCB group and 86%
  after removing the high-LCB group, both above the full-playbook
  score of 83%. Pruning dead rules can *improve* performance, not
  just save tokens.
- **Showing the curator the scores matters:** hiding LCB scores
  from the curator dropped Search-QA mean from 60.00% to 55.50%;
  shuffling them dropped it to 55.25%, and the resulting playbooks
  were larger (46 / 48 rules vs 32). UCB probing beat random
  (55.75%), greedy-EMA (56.25%), and round-robin (57.75%), and
  produced the smallest playbook (32 rules vs 53–56).

Cross-model transfer: playbooks learned with DeepSeek-V3.2
transferred to Qwen3-8B, Gemma-4-E4B-it, and Qwen3.7-Plus without
further optimisation. RACE beat ACE in 3 of 4 Search-QA
combinations (exception: BioASQ on Gemma, ACE 33.5% vs RACE
32.5%). On GDVBench with Qwen3.7-Plus, ACE achieved the highest
Jaccard (50.27% vs RACE 48.99%), while RACE had the lowest
normalised MAE. Transfer is real but not uniformly in RACE's
favour.

Limitations the authors state: tree rollouts use random online
branching, which may produce branches that are not sufficiently
diverse and can introduce instability; branches are not compressed
before being passed to the LLM, so longer context may weaken
insight extraction; and LLM-based reflection may be less effective
on examples that are either too easy or too difficult, making
learned rules sensitive to the ordering and difficulty of training
samples.

## 4. Harness relevance — the pair, and the fleet's own learned-guidance problem

**SC2SE accumulates; RACE prunes.** SC2SE's skill accumulation
has no survival test — a skill that stops helping just sits there,
and its library only grows. RACE's gated protocol is the discipline
SC2SE arguably lacks: every rule has to prove its usefulness to
stay. The obvious synthesis, and the one worth writing down
before either is borrowed, is a loop with both halves: SC2SE's
four-agent correction → skill distillation, plus RACE's leave-out
valuation and gated acceptance as the survival test for every
skill the loop produces. A skill library that can only grow is a
context-bloat problem waiting to happen; a rule pool that can only
shrink never learns anything new. The pair together is a complete
design; either alone is half of one.

**Directly relevant to the fleet's own learned-guidance problem.**
The OpenRig borrow candidates already on file include per-lane
seat identity with LEARNED.md + handover recaps — lanes
accumulating guidance in session files. That is append-only
accumulation, exactly the failure mode RACE names. A UCB
leave-out valuation on lane guidance — keep the rules that
demonstrably help rollouts, cut the dead ones — is a concrete
pattern worth stealing, and it is cheaper to prototype than a
full RACE loop: take a lane's LEARNED.md entries, run the lane's
own task set with each entry (or each small group) removed, keep
what the leave-out test proves, cut the rest. The Retro* result
— 83% → 92% Pass@1 after removing the low-LCB third — is the
reason to try it: dead guidance is not neutral, it actively
hurts.

**It is also a token story.** A 57.4% shorter playbook that
performs better is the same cost lever as the FWSP token cuts and
the termination-lag work, just at the context layer instead of
the weights or the stopping rule. The fleet's cost engineering so
far has been mostly about which model serves a token; RACE is
about how many tokens of guidance the model has to read before
it starts. Both levers multiply: a shorter playbook on a cheaper
model is the combination to price, not either alone. Note the
trade: RACE costs 25–38% more offline optimisation time than ACE
to get there — the saving is at inference, the spend is at
learning time, which is the right side of the trade for guidance
that gets reused across many runs, and the wrong side for
one-off guidance.

**Rhymes with the memory study too.** Layered / scoped rules
scored best there (8.44/10, 11/16), and RACE gives each rule an
empirical utility score — a way to decide which rules deserve to
live in which scope. A rule with a high LCB on one lane's tasks
and a low LCB everywhere else is a scoped rule, not a global one;
a rule with a high LCB everywhere is a candidate for the global
mode file. The utility score is the missing adjudicator between
"this helped me once" and "this belongs in the shared config".

**The ACE-pruning observation generalises.** The finding that
removing Negative and Unmarked bullets degraded GDVBench — that
useful guidance influences behaviour implicitly, without the model
recognising it — is a warning for any fleet process that asks a
lane to self-report which guidance helped it. Self-report is a
surface proxy. Leave-out measurement is the ground truth, and it
is the only one of the two that survives the RACE paper's own
test.

## 5. What this does and does not support

- **Dec 2 preprint, self-reported, not independently replicated.**
  Numbers are the authors' own, on their own setups. Code is
  published (github.com/ChenZihao0121/RACE), which makes
  replication possible — but it has not happened yet.
- **Specialized domains only** — biomedical curation, biomedical
  search QA, retrosynthesis planning. Transfer to coding / agentic
  fleet tasks is unproven, which is exactly the question the fleet
  would need to answer before borrowing the pattern.
- **GDVBench is the authors' own new benchmark**, so the
  home-field advantage applies there. The Search-QA and
  retrosynthesis results are on established benchmarks
  (PaperSearchQA, BioASQ, Retro*, ChEMBL-1000), which is where
  the stronger evidence sits.
- **The 57.4% figure is the paper's reported result on the
  biomedical QA task, not a general claim.** The other tasks show
  56.3% (GDVBench) and 62.6% (retrosynthesis) fewer playbook
  tokens than ACE, but only the Search-QA performance gain has a
  paired 95% confidence interval entirely above zero.
- **No action taken.** This note records the paper and its
  connections. No mode file, prompt, lane launch, or model pin was
  changed; §4 is analysis for a future decision, not a proposal.

## 6. Sources

- Paper: https://arxiv.org/abs/2612.03366v1
- Full text: https://arxiv.org/html/2612.03366v1
- Code: https://github.com/ChenZihao0121/RACE
- Companion note: `sc2se-self-correction-self-evolution-20261203.md`
- OpenRig borrow candidates: `openrig-vs-yellowstone-20261202.md`
  (per-lane LEARNED.md + handover recaps)
- Memory study: rules / context / memory eval, filed in Harness
  Research (layered / scoped rules best, 8.44/10, 11/16; fresh
  memory 6/16 → 16/16)
- FWSP filing: `Code/yellowstone/research/fwsp-forward-weight-space-programming-20261203.md`
