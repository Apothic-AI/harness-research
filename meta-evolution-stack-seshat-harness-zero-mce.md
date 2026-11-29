# Composing the Meta-Evolution Stack: MetaEvo + MCE + Harness-Zero (+ Seshat)

**Date:** 2026-11-29
**Status:** Research note — synthesis only, no code. Seshat's claims are unverified; see Caveats.

## Thesis

Three independently published, real systems each attack a different layer of
the same problem — agents that get better from experience instead of staying
static:

| Layer | System | What it optimizes |
|---|---|---|
| Learning ability | MetaEvo | The model's *capacity to abstract principles* from experience (training-time, via DPO) |
| Context | MCE (Meta Context Engineering) | The *context-engineering skills and artifacts* themselves (inference-time, bi-level evolution) |
| Deployment | Harness-Zero | The *harness behavior*, distilled into model weights so the gains survive without the harness |

Seshat (PCL-RSI-lab) claims the combined effect of this stack on coding
agents — +37 points on SWE-Bench Pro, 57.7% → 94.94%. That claim is
unverified and the numbers are far larger than anything any single component
has demonstrated. The stack itself, however, is real, and its components
compose in principle: MetaEvo makes the model better at learning, MCE makes
the context it reasons with better, Harness-Zero bakes the resulting behavior
into the weights. Nothing in the three papers contradicts combining them;
no one has published a combined system.

## 1. MetaEvo — learning how to learn

**Paper:** MetaEvo: A Meta-Optimization Framework for Experience-Driven
Agent Evolution — Bowen Ren et al., Beijing Institute of Technology,
arXiv:2606.07603, June 2026, under review at ICLR 2026.
**Code:** none released (awesome-lists show no repo link).

**Method (two stages):**
1. **Meta-optimization.** For each query, the base model writes a revision
   principle; a stronger model (DeepSeek-R1) writes a preferred one. DPO
   trains the base model to prefer the better principles — optimizing the
   *ability to abstract principles*, not the answers.
2. **Principle accumulation.** The meta-optimized model builds a structured
   principle library in a modular agent (plan / memory / execution modules),
   retrieves relevant principles at inference, and iterates. Principles are
   extracted with Contrast-Driven Abstraction (CDA), which contrasts
   fine-grained answer differences so principles target specific errors
   instead of generic advice.

**Results** (GSM8K, SVAMP, MATH, MMLU, BBH):

| Backbone | Base avg | MetaEvo avg | Gain |
|---|---|---|---|
| LLaMA 3.1-8B-Instruct | 71.2% | 78.7% | +7.5 |
| Qwen 2.5-14B-Instruct | 81.5% | 85.5% | +4.0 |

Ablations: dropping meta-optimization (w/o MO) or CDA (w/o CDA) costs most
of the gain; meta-optimization alone (no memory reuse) still improves the
base model, confirming the meta-ability itself transfers. Gains grow
monotonically over three iterations. Benchmarks are math/knowledge reasoning
only — no coding agents, no SWE-bench.

## 2. MCE — evolving the context skills

**Paper:** Meta Context Engineering via Agentic Skill Evolution — Haoran Ye
et al., arXiv:2601.21557, ICML 2026.
**Code:** https://github.com/metaevo-ai/meta-context-engineering (MIT,
187 stars). Reproduction code/data: https://github.com/metaevo-ai/mce-artifact

**Method (bi-level):** the *context-engineering skill itself* is the
learnable object. A meta-agent evolves skills (methodology, executable code,
context templates, dynamic operators) via "agentic crossover" over task
specs and performance history; the base level runs those skills to optimize
context artifacts, with no structural constraints on the context
representation. This replaces fixed CE heuristics (GEPA prompt rewriting,
ACE additive curation) that the authors show are biased toward brevity or
verbosity.

**Results** (five domains: finance, chemistry, medicine, law, AI safety):

| Setting | MCE | Best baseline (ACE) |
|---|---|---|
| Offline, avg relative gain vs base | **89.1%** | 70.7% |
| Online, avg relative gain vs base | **74.1%** | 41.1% |

Efficiency: **13.6× faster training than ACE, 4.8× fewer rollouts.**
Worked example: DeepSeek V3.1 from 45% → 70% accuracy on symptom
diagnosis with only 100 training rollouts.

## 3. Harness-Zero — distilling the harness into weights

**Paper:** Harness-Zero: Harness Distillation via Agent-as-Harness — Haoran
Ye et al., arXiv:2609.24974.
**Code:** https://github.com/metaevo-ai/harness-zero (Apache-2.0,
155 stars). Distilled checkpoints on Hugging Face
(`metaevo-ai/ahd-9b-ssb`, `-appworld`, `-uspto`).

**Method:** an optimized harness improves agent performance, but the gains
stay tied to the harness at deployment. Harness-Zero moves them into the
model: a *harnessing agent* reviews the student's every response during
training rollouts (using an evolved reference harness K) and either PASSes
it or REPLACEes it with a response valid under the minimal target harness
(one bash tool, fixed system prompt). SFT on the reviewed trajectories —
with reviewer-perspective reasoning masked — internalizes the behavior.
At deployment the harness is gone and the gains remain.

**Results** (distilled into Qwen3.5-9B, macro-average across
SpreadsheetBench / AppWorld / USPTO):

| Setting | Avg |
|---|---|
| Minimal harness (base) | 23.3% |
| Base + evolved harness attached | 41.7% |
| **Harness-Zero distilled, minimal harness only** | **44.3%** |

- **+21.0 points** macro-average (23.3% → 44.3%), +90.1% relative.
- The distilled model under the minimal harness alone **beats the base
  model with the optimized harness still attached** (44.3% vs 41.7%).
- **82.3% recovery** of 28 harness-exclusive behavior patterns (memory,
  skill, tool, middleware) — direct evidence the behavior moved into the
  weights.
- Agent-as-harness beats code-as-harness on frontier models (81.1% vs
  78.1% average).

## 4. Seshat — the claimed combination (unverified)

**Source:** https://huggingface.co/PCL-RSI-lab/Seshat-agent-pro (also
listed as `PCL-RSI-lab/Seshat-agent`). Org: PCL-RSI-lab ("University",
16 followers, 1 contributor, no verification badge, Gmail contact).
**Code:** none — model-card-only repo (README + eval-result files,
~10 kB). No GitHub org (api.github.com/orgs/PCL-RSI-lab returns 404);
no GitHub repo for Seshat or its MetaEvo exists.

**Claims:**
- SWE-Bench Pro: Kimi K3 base agent 57.7% → **94.94%** (694/731)
- DeepSWE-v1.1: GLM-5.3 base agent 59.3% → **90.3%** (102/113)
- Terminal-Bench 2.1: **93.3%** (83/89)
- #1 / near-perfect scores on HumanEval (100.0), ScienceQA (98.0),
  StrategyQA, LogicBench, LiveCodeBench, SciCode, PatentMatch, CyberGym.

**Why the claims don't substantiate the thesis:** the README language
(meta-knowledge base, task-conditioned enhancement, experience
internalization) mirrors the MetaEvo paper, but Seshat is a different org
with no code, no weights, and self-reported evidence hosted in its own
datasets. Internal inconsistencies: README says the SWE-Bench Pro base was
Kimi K3, eval files say Kimi K2.5 via Kimi Code CLI; a table says 95.1
where the text says 94.94%. The claimed +37-point jump on a coding-agent
benchmark dwarfs MetaEvo's +7.5 on reasoning benchmarks. Treat as an
unproven claim, not a result.

## How the stack composes (hypothesis)

1. **MetaEvo** trains the base model to abstract better principles from
   its own trajectories (meta-ability, in weights via DPO).
2. **MCE** evolves the skills that build the context the agent reasons
   with, so the accumulated principles are delivered in their most
   effective form (context, at inference).
3. **Harness-Zero** distills the evolved harness behavior — including the
   principle-guided and skill-driven behavior — back into the weights,
   so deployment needs only a minimal harness.

Each step's output is the next step's input, and each is measured on
different benchmarks, so **the gains do not add arithmetically** and no
combined number can be quoted. A combined system would need one shared
evaluation (e.g. SWE-bench / DeepSWE / Terminal-Bench) run end-to-end,
with ablations removing each layer.

## What would be needed to test this

- A coding-agent harness to evolve against (Seshat never shipped one;
  Harness-Zero's harness_bank + evolved harnesses are the closest
  starting point, but on SpreadsheetBench/AppWorld/USPTO, not SWE-bench).
- A base coding model the fleet can fine-tune (Harness-Zero used
  Qwen3.5-9B with LoRA SFT via Tinker; MetaEvo used DPO with a stronger
  teacher — DeepSeek-R1 — for preference pairs).
- Shared eval: run the same SWE-bench-style suite at each stage
  (base → +MetaEvo → +MCE → +Harness-Zero) with per-stage ablations.
- Cost note: all three methods are rollout-heavy (MCE's selling point is
  needing *fewer* rollouts than ACE; Harness-Zero needs teacher-model
  rollouts + SFT). Budget the teacher/eval spend before starting.

## Excluded

- **MetaBox** (github.com/MetaEvo/MetaBox) — benchmarking platform for
  meta-black-box optimization. Same "MetaEvo" name, different field
  (evolutionary optimization, not agents). Excluded per operator direction.

## Sources

- MetaEvo paper: https://arxiv.org/html/2606.07603
- Harness-Zero repo: https://github.com/metaevo-ai/harness-zero
  (paper arXiv:2609.24974)
- MCE repo: https://github.com/metaevo-ai/meta-context-engineering
  (paper arXiv:2601.21557)
- Seshat HF: https://huggingface.co/PCL-RSI-lab/Seshat-agent-pro
- MetaEvo paper has no public code; Seshat has no public code.
