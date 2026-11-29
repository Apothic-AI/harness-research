# Recursive Collective Intelligence — identical agents form hubs at equal cost

Source: https://arxiv.org/abs/2611.32606v1 (arXiv:2611.32606v1)
Project page: https://lixuan27.github.io/RCI/
Authors: Lixuan He et al. (Stanford, incl. Fei-Fei Li, Leonidas Guibas, Yejin Choi, Yining Hong), submitted Nov 24, 2026.
"Recursive Collective Intelligence: Emergence on an Equal-Budget Ladder in Multi-Agent LLM Systems".

Checked/Saved 2026-11-28. Sources actually consulted: the fuller note at
`~/Documents/Assistant/research/recursive-collective-intelligence-hubs.md` (saved Nov 27, 2026 from the
paper's abstract, its project page and secondary summaries) and the operator's dictated findings. Not
re-researched here.

Status: **NOT read in full yet — note only.** Nothing below comes from the paper body; treat every
number as reported rather than verified.

## What it claims

- **Equal-budget ladder.** Grade a group of agents against solo runs at the same token cost: a single
  agent, a compute-matched majority vote, and compute-matched pass@n. A plain majority vote explains
  most reported team gains — interaction only helps when it moves information across agents.
- **Split facts.** Forwarding split facts lifts groups above pass@n at three model scales, by about a
  third at 27B: four Qwen3.8-27B agents on HiddenBench, each holding only part of the decisive facts,
  with shared facts pointing to a decoy. Verbatim fact forwarding ~0.959 accuracy, +0.310 over pass@n.
- **Spontaneous hubs.** Identical agents, each allowed to read only one message and allowed to hand
  that reading budget to another agent, organise themselves. In about a third of records one agent
  collects enough budget to read every fact and becomes a **hub**. Answering like one agent given every
  fact, the hub raises group accuracy by **18 percentage points** over a group without transfers.
- **Relays when a hub is ruled out.** When a cap rules out a single hub, agents build relays instead,
  mostly two-level trees.
- **Recursive Collective Intelligence (RCI)** is defined as a group whose own output, without a teacher
  or external labels, makes its next generation smarter at equal cost. Each generation reportedly
  outperformed its predecessor on unseen problems over 4–6 generations on PlanBench, HiddenBench and
  Hanabi (per secondary summary).
- **Prompt-encoded organisation.** Writing the emergent organisation into a prompt lets agents reach
  level 3 at less than half the token budget, in a descriptive comparison.

## Caveats (from the paper's own framing)

- Among six models tested, only Qwen3.8-27B forms hubs often — hub emergence may be model-specific,
  not general.
- Coordination is expensive: a self-organising group spends about two thirds of its tokens on
  coordination (negotiating transfers, waiting for the hub), which keeps it at level 2 on the ladder.
- Debate protocols mostly sit at or below zero margin over pass@n, except a hinted three-round one —
  interaction that does not move facts does not help.
- The ladder's numbered levels are used as the paper defines them; this note did not capture those
  definitions.

## Why it matters for the fleet

- The fleet runs identical agents as a team (DeepSeek V4.1 Flash 1017 default) under Overlord oversight.
  **OVERLORD IS AN IMPOSED HUB, NOT AN EMERGENT ONE** — the coordination topology is dictated, not
  discovered, so the paper's emergence result does not yet describe us.
- The paper's test is one we can run against our own lanes: grade team against solo at the *same token
  cost*, and see whether lanes spontaneously funnel to a hub or build relay trees when reading budget
  is scarce.
- The RCI loop (next generation trained on the group's own label-free output) is the fleet analogue of
  lanes learning from their own trajectories — no external labels needed.
- Prompt-encoded organisation is the cheap version of whatever topology we choose: if a good
  organisation can be written down, we can impose it for less than it costs to emerge.

## Open questions for the closer look

- Does hub emergence hold for DeepSeek Flash / GPT-6.2 Sol, or only for Qwen 27B? Six models tested and
  only one produced hubs often is thin evidence for a general claim.
- What does this look like at fleet scale — many lanes, not four agents? Do relays still form two
  levels deep when the group is wide as well as budget-capped?
- Is the coordination token cost worth the +18 points in real fleet work, or is prompt-encoded
  organisation the better trade?
