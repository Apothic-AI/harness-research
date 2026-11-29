# Learning What vs. Learning How: task vs interface competence in agentic training

Source: https://arxiv.org/html/2611.31427 (arXiv:2611.31427)
Authors: Chaeeun Lee, Hossein A. Rahmani, Aryo Pradipta Gema, Kexin Xu, Chen Jin, Amrutha Saseendran, Emine Yilmaz, Pasquale Minervini, T. Ian Simpson (Edinburgh, UCL, Oxford, AstraZeneca / Miniml.AI)
Saved: 2026-11-26, from a Muse Feed unit. Reference only; no action.

## What it says

LLM agents act through a harness (system prompts, action formats, feedback loops, resource constraints). The paper splits agentic competence in two:

- Task competence: the knowledge and reasoning to solve a task.
- Interface competence: the ability to express that knowledge through a given harness.

A model can know how to solve a task and still fail because it cannot operate the harness.

## Key results (four benchmarks: MedAgentBench, AppWorld, BFCL, Reasoning Gym; Harbor execution framework)

- Single-harness distillation (SFT on successful traces from one harness) improves the training harness but can collapse performance on a held-out harness, in some cases to near zero, even as underlying task knowledge improves.
- Multi-harness distillation (union of traces from three training harnesses) improves across training harnesses and largely avoids the held-out collapse.
- Harness rehearsal: distillation on traces that carry minimal task knowledge (the solution is given in the instruction) while exercising the target interface. It isolates interface supervision from task supervision.
- On BFCL V3 multi-turn with Qwen3-4B: cross-harness task supervision alone 8.5%, harness rehearsal alone 32.5%, together 58.8%. The combination is far larger than either alone.
- On-policy RL (GRPO) is more robust than distillation to single-harness training: it does not substantially degrade other harnesses, and interface competence gained from multi-harness distillation persists through subsequent RL.

## Why it matters for Yellowstone / the fleet

- Our agents run through harnesses (pi, herdr). A model or prompt setup tuned hard to one harness can silently break when the harness changes (pi upgrade, herdr change, new lane template).
- When a lane underperforms, the failure may be interface competence, not task knowledge: check how it is operating the harness before concluding the model cannot do the task.
- Relevant to any future fine-tuning of fleet models (including the SenseNova / Inkling evals): train across harnesses, or add harness rehearsal on the target harness; do not SFT on a single harness and expect it to transfer.
- Relevant to model evaluation: a benchmark score under one harness understates or overstates what the model can do under another.
