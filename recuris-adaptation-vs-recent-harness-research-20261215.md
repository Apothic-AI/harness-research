# Recuris / Adaptation vs recent harness research — Dec 15, 2026 synthesis

Source: main chat analysis routed Dec 15, 2026; Harness Research space Library #102.
Status: research filing only. No fleet action authorised; benchmark suite not beaded pending Tom decision.

## What it was

- Recuris (arXiv:2608.24876, cloned `~/Code/Recuris`): deterministic self-improvement loop. Model proposes diagnoses/candidate edits; code-controlled evaluation runs baseline/candidate/leakage/fingerprint/integrity checks; SHA-256 protected packages; candidates disposable until admission gates pass; receipts-only completion evidence; held-out paired evaluation decides promotion.
- Adaptation (Aug 28–29, 2026 tranches, `apps/starla`): Starla-native implementation. Typed adaptive profiles, gate plans/results, evidence/receipts, protected-surface findings, admission outcomes, `adaptation.planEvaluation`/`admitCandidate` tool bindings, deterministic failures unbypassable by judge recommendations or force. 766 lib tests green at the time, eval module passing.
- Self-evolution sprint plan (`apps/starla/docs/development/self-evolution-sprint-plan.md`) evidence base: Self-Harness, Harness Updating Is Not Harness Benefit, HORMA, HIPIF, DeepWeb-Bench.
- Memory evals exist (`evals/memory`, Python, LoCoMo/LongMemEval/EverMemBench/PersonaMem); `evaluation/` empty stub.

## Verdict: not superseded — validated, with added constraints

- Self-Harness: held-out Terminal-Bench +14–21 pts from bounded proposals with regression gates. Direct support for Recuris shape.
- Waiting for Gödel (arXiv:2612.06167, filed Dec 4): evolved editors do not consistently improve at improving. Kills naive recursion, not gate design; gates matter more than proposer cleverness.
- Self-Improvement Memory (Nov 13): recording WHY each edit was made won 9/10 paired runs. Clear addition Adaptation lacks: it has evidence/receipts/outcomes, not rationale memory.
- HarnessWorld (arXiv:2612.15249, filed Dec 12, Library #87): lookahead cuts executions ~62%, GPU ~44%, but held-out loses to full evaluation both benchmarks. Efficiency layer later; still needs admission gate. Predict behaviour not just score; train/record rejected edits.
- Harness Updating Is Not Harness Benefit: measure activation/adherence, not just update; harnessUse metrics already do this.
- RACE (arXiv:2612.03366, Library #39) aligns: gated Add/Modify/Delete only on measured improvement; utility estimated, not self-reported.
- DejaVuBench replication (Dec 15, bead swarm-dv6tu): supersession sweep for dependent rules — adaptation admissions that change standing behaviour need dependent-rule re-check, or stale twins survive.

Consensus: gates necessary, proposer improvement mirage, rationale memory compounding asset, search efficiency on top.

## Gap

Loop has gates/memory/promotion but no own coding-task benchmark. Tom wants small set of complex multi-subtask tasks, subtask-checklist scoring, defined in Starla sandbox JS so Starla can iterate on evals itself. Never built; missing piece. Not beaded yet — Tom decision pending.

## Harness Research agreement

Agree with synthesis. Two sharpenings:
1. Rationale recording should include rejected candidates and why (HarnessWorld rejected-edit training; RACE utility), not only admitted edits.
2. Admission that changes standing rules must trigger supersession sweep of dependents (AGENTS/modes/skills/memory) and loaded-version verification, per swarm-dv6tu; otherwise gate passes, fleet keeps stale twin.
