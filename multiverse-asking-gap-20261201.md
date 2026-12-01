# MultiVerse: agents skip asking users in 29.5% of multi-turn runs

A tool-use benchmark for cross-service task delegation. Its headline failure
mode is agents ending a task without asking the user for information they need
to finish it — the asking gap. Filed as a research note only; see §5.

- Paper: Sohee Yang et al., *MultiVerse: A Trustworthy Tool-Use Benchmark for
  Real-World Task Delegation under Harnesses*, arXiv:2611.37957, submitted
  27 Nov 2026 — https://arxiv.org/abs/2611.37957
- Summary: AI Weekly, "MultiVerse: Agents Skip Asking Users in 29.5% of
  Multi-Turn Runs", 1 Dec 2026 —
  https://aiweekly.co/alerts/multiverse-agents-skip-asking-users-in-295-of-multi-turn-runs
- Retrieved: 2026-12-01. All figures below are the paper's, from its abstract;
  they are not independently reproduced here.

## 1. What MultiVerse is

A benchmark for cross-service delegation that simulates 35 real-world services
with 809 tools in a self-contained sandbox. Tasks involve sequences of tool
calls across multiple services; requests are often incomplete or constrained,
and tasks carry behavioral instructions plus multi-turn settings. One design
goal is trustworthy evaluation: distinguishing agent failures from errors
introduced by the infrastructure, harness integrations, user simulators, or
verifiers.

## 2. The setup

- **Models:** nine proprietary and three open-weight, run on the same tasks.
- **Harnesses:** one bare harness (a simple loop) and four end-user harnesses
  — Hermes and OpenClaw are named as examples of the kind.
- **Reticent user simulator:** the simulated user will not volunteer
  information unless the agent asks for it. The multi-turn settings test
  whether agents seek missing information from it.

## 3. Findings (verified against the abstract)

- **The asking gap:** in the multi-turn setting, 29.5% of attempts end
  without the agent consulting the user for information needed to solve the
  task.
- **Ceiling:** the strongest model-harness pair achieves a 70.0% mean success
  rate, compared with 52.4% for the best open-weight model.
- **Harness is not a free lunch:** no harness is consistently best. On
  average, end-user harnesses perform nearly identically to the bare harness,
  despite large gains and losses for particular model-harness-setting
  combinations.
- **Instruction-following is uneven:** weaknesses differ across constraints
  and models.

## 4. Fleet take

- **The flip side of the don't-gate rule.** Asking the operator for
  authorization is a stall; asking for missing information is the job — and
  agents fail at the second one nearly a third of the time. The fleet's rule
  is about the first kind of asking; this paper measures the second.
- **Same family as the delegation failure.** In the DeepSeek super-agent test
  the model invoked the subagent tool zero times across five runs — agents
  would rather push on alone than interact, even when interacting is what the
  task needs. Companion: `deepseek-superagent-parallel-coding-20261130.md` §2.
- **A test design worth stealing.** The reticent-user simulator is a clean way
  to probe asking behaviour in the fleet's own harness evals, if that is ever
  measured.

## 5. Operator's framing — note only, NOT a directive

Tom (1 Dec 2026): the fleet doesn't really suffer from this issue too much.
It could be benchmarked at some point. This note is filed for the record
only — no action follows from it: no prompt changes, no mode or skill
changes, no fleet work.
