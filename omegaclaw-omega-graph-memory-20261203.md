# OmegaClaw / Omega: neural-symbolic memory, and why 55% is the wrong number to trust

Omega (formerly OmegaClaw) is SingularityNET / ASI Alliance's neural-symbolic
agent framework on the Hyperon stack. It is the most serious open attempt at
putting a formal reasoning layer underneath an LLM agent — and, on the
evidence available, it is not production-ready, and its core bet is the
wrong one for production memory accuracy. The ideas worth borrowing are
narrower than the framework: the proof trail, the persistent-memory
ambition, and the discipline of treating a belief as something with a
receipt. The premise pipeline is not worth borrowing.

- Project: Omega, formerly OmegaClaw. Repo `singnet/Omega`
  (formerly `asi-alliance/OmegaClaw-Core`, now redirects) —
  https://github.com/asi-alliance/OmegaClaw-Core
- Rename: SingularityNET, "OmegaClaw Becomes Omega" —
  https://singularitynet.io/omegaclaw-becomes-omega/ — the name became
  limiting as the agent evolved from a Claw implementation into a
  persistent cognitive architecture; PR #331 in `singnet/Omega` renamed
  it across code, scripts, and docs in Aug–Sep 2026.
- Repo (checked 2026-12-03): public, Apache-2.0, created 2026-04-02,
  1,699 commits, 180 stars, 85 forks, 5 watchers, 23 releases, 29 tags.
  Latest release documented in the README is v0.1.23.
- Hands-on review: "The Receipt and the Kill-Switch", TextSupport —
  https://textsupport.pro/blog/the-receipt-and-the-kill-switch/ — ran
  OmegaClaw in Docker on a local 7B model; source of the 55% figure in §3.
- Independent repo atlas: NeonEye, "OmegaClaw — Agent Memory Atlas" —
  https://neoneye.github.io/agent-memory-atlas/systems/omegaclaw-core/ —
  296 files, 1,145 commits since 21 Feb 2026 at its pin; ~1,580 lines of
  MeTTa, ~4,680 lines of Python outside tests, ~15,680 lines of tests.
- Benchmark-war analysis: ImmovableTech, "Agent memory: graph versus
  vector was the wrong argument", 19 Jul 2026 —
  https://immovabletech.com/blogs/agent-memory-benchmarks-graph-vs-rag/
- Independent harness: Wolff and Bennati, via ImmovableTech (same URL) —
  mem0, Graphiti, and cognee against RAG and full-context baselines on
  the same infrastructure, judge, and dataset.
- MemJudge Season 1: Recalld, "AI agent memory benchmark", runs of
  1 Nov 2026 — https://recalld.ai/benchmarks — 1,986 LoCoMo questions.
- Vendor comparison: Particula, "Mem0 vs Zep vs Letta vs Cognee: Which
  to Use in 2026" — https://particula.tech/blog/agent-memory-frameworks-tested-mem0-zep-letta-cognee-2026
- Retrieved: 2026-12-03. Figures below are the sources', not
  independently reproduced here. Where a figure is vendor-published,
  that is stated; vendor numbers on LoCoMo / LongMemEval are not
  directly comparable across vendors (different reader, judge, and
  retrieval depth).

## 1. What Omega is

A continuous MeTTa loop that teams up with an LLM, sitting on a
knowledge base the agent can reflect on and revise. The LLM is one
component; intelligence lives in the whole system: a persistent
knowledge base in MeTTa, multi-tier memory that survives across
sessions, and a context-building process that assembles knowledge
before forwarding it to the LLM.

- **Core:** ~200 lines of MeTTa. The LLM handles language; two formal
  engines do the reasoning — NAL (Non-Axiomatic Logic, symbolic
  inference under uncertainty) and PLN (Probabilistic Logic Networks).
- **Memory:** three tiers — working memory, long-term memory, and
  AtomSpace. Long-term memory persists in a Docker volume across
  restarts; the agent develops continuity and a character over time.
- **Proof trail:** reasoning steps are recorded, so a conclusion
  arrives with its evidence and the arithmetic that produced it —
  auditable, explainable decision-making, in principle.
- **Channels:** IRC by default, with Slack and Telegram as
  alternatives. No web UI. The first public agent on it is Oma, a
  Telegram agent; a longer-running internal instance, Eray Index, ran
  for months in SingularityNET's internal chats.
- **Skills:** memory, shell and file I/O, communication, web search,
  remote agents (including Agentverse), and formal reasoning. Shell
  execution is gated by a configurable security-policy file.
- **Providers:** any OpenAI-API-compatible endpoint, including local
  models via llama.cpp and cloud providers via OpenRouter / ASI:One /
  ASICloud / Anthropic / OpenAI.

## 2. Production verdict: no

The authors say so themselves. The README disclaimer calls Omega
"experimental, open-source software" provided "AS IS" with no warranty
of any kind, and warns it is designed to independently set goals and
take actions the user did not specifically request, can execute
operating-system shell commands, read, write, modify, or delete files,
access network resources, send messages, and modify its own skills,
memory, and operational logic at runtime — and "may also be
susceptible to prompt injection and other adversarial manipulation
techniques". The user is "strongly advised to run Omega in an isolated
environment with the minimum permissions necessary".

That is not boilerplate hedging around a stable product. It matches
the rest of the evidence:

- **Pre-1.0:** v0.1.23, 180 stars. No sign of broad production
  adoption; the launch post says the current release is "aimed at
  advanced developers, as a ready-to-build on the framework, with
  broader access coming in a full public rollout".
- **Breaking changes still landing:** the rename PR kept no
  compatibility shims. Out-of-tree plugins defining
  `loadOmegaClawPlugin` will not load (Python ones fail loudly,
  MeTTa ones fail silently while logging "Plugin X is loaded");
  operators exporting `OMEGACLAW_*` variables find them ignored;
  existing installs keep a container named `omegaclaw` and a volume
  `omegaclaw-memory` the new launcher never touches, so the agent
  starts on a fresh volume and previous memory stays in the old one.
- **Host platform still in closed beta:** ASI:Create, whose flagship
  feature is OmegaClaw, entered closed beta in June 2026; biweekly
  updates through November 2026 describe plugin support, multi-agent
  delegation, a robotics demo, and "ongoing tests of resistance to
  prompt-injection attacks, though no open beta date is confirmed".
- **Operationally rough:** standalone install needs PeTTa v1.0.4,
  SWI-Prolog 10.0.2+, Python 3.10, a C compiler, and torch, plus
  manual adaptation of the filesystem security policy — or disabling
  those restrictions entirely in dev. Docker is the recommended path.
  The docs warn that anyone joining your IRC channel unattended gets
  full access to the bot and whatever permissions it has on your
  machine, and to stop the container when not in use.
- **Usable as:** a single-user, sandboxed, research deployment, with
  minimum permissions, no sensitive data, and a human supervising.
  Not usable as-is for unattended, customer-facing, multi-tenant, or
  fleet production — especially not with shell/file access, money, or
  external actions.

## 3. The 55% figure — and why it matters anyway

The figure comes from the TextSupport hands-on review, citing "the
maintainers' own numbers, measured over thousands of cycles on their
internal agent":

- LLM-supplied facts accurate only about 55% of the time against
  verified sources.
- The model overstates its own confidence by roughly 15 points.
- It reverses the direction of an asymmetric relationship up to one
  time in six.
- Confidence decays fast: the truth of a conclusion is the product of
  the truths feeding it, with no safety margin, so by the third hop of
  reasoning the confidence has usually fallen below the line where the
  agent should act at all.
- The single most common failure in the whole system is not the
  exotic logic. It is the model failing to emit a valid command —
  wrong parentheses, wrong quotes, a malformed tool call.

Caveat, stated plainly: this is a single blog post citing maintainers'
numbers, with no primary paper and no methodology published alongside
it. It is **not** a LoCoMo score and must not be compared directly to
Mem0's 92% or Zep's 94% on LoCoMo — those are end-to-end QA scores,
this is premise-extraction accuracy.

It still matters, because of the architecture. Omega *commits* those
LLM guesses as facts with truth values, then reasons over them
formally. If each premise is ~55% true, a 3-hop conclusion is
~0.55³ — about 17% — before any other error. The symbolic layer does
not fix bad premises. It amplifies them, with a receipt.

That is the wrong turn, stated precisely: not symbolic reasoning
itself, but symbolic reasoning over unverified LLM output.

A second, quieter finding from the repo atlas reinforces it. Omega
removed the reinforcement ledger its sibling MeTTaClaw kept (no
`promote`, no `demote`, no promotion database), and its `query` is
"a single line: embed the string, return the top twenty by distance".
So recall is, in practice, a plain vector store — top-20 by embedding
distance — with a heavy MeTTa/Hyperon stack on top for reasoning over
what that store returns. The graph/symbolic layer is not doing the
heavy lifting for recall.

## 4. The other graph memory systems do score better — but read the numbers carefully

### 4.1 The benchmark is unstable

LoCoMo is the benchmark under almost all of the memory claims: synthetic
multi-session conversations, ~600 turns / 16K tokens each over up to 32
sessions, questions in single-hop, multi-hop, temporal, open-domain, and
adversarial categories. It ships questions and reference answers but no
canonical grader, so every vendor brings its own judge prompt and
inclusion rules.

The published numbers moved by ~25 points for one system on one
benchmark. Zep on LoCoMo has been reported at 84% (Zep's own
evaluation), 65.99% (Mem0's paper), 58.44% (Mem0's CTO reproducing
Zep's evaluation), and a corrected 75.14% ± 0.17 (Zep, after accepting
a scoring error that counted adversarial-category correct answers in
the numerator while excluding that category from the denominator).

Vendor-published headliners, for reference only — not comparable:

| System | LongMemEval (vendor) | LoCoMo (vendor) | Notes |
|---|---:|---:|---|
| Mem0 (current pipeline) | 94.4% | 92.5% | GPT-5 as answerer and judge, retrieval depth 200 |
| Zep (Graphiti, hosted) | 90.2% | 94.7% | GPT-5.4 as reader and judge, p50 retrieval ~104 ms |
| Mem0 (previous pipeline) | 67.8% | 71.4% | Same vendor, earlier pipeline — the jump is pipeline + judge, not just the graph |

An independent LongMemEval run in 2025 scored Mem0 at 49.0 and Zep at
63.8 — a 15-point gap in Zep's favour on temporal reasoning, and a
reminder that vendor numbers are vendor-chosen setups.

### 4.2 Independent harnesses: graph systems cluster around 55%

The most useful published comparison is the Wolff and Bennati
testbed: mem0, Graphiti, and cognee against RAG and full-context
baselines on the same infrastructure, same judge, and same dataset,
1,540 question-answer pairs.

| System | Accuracy | What drove it |
|---|---:|---|
| mem0 | 81.08% | — |
| Plain RAG baseline | 78.31% | — |
| Full-context baseline | 77.16% | Paste the whole conversation in; no memory engineering at all |
| Graphiti (Zep) | 56.03% | Returned "unknown" on 25.58% of questions |
| cognee | 55.27% | Returned "unknown" on 28.18% of questions |

Every cross-cluster comparison was significant (p = 0.002); mem0 vs
RAG was not (p = 0.084). The mechanism matters more than the ranking:
the gap is not bad reasoning over retrieved facts, it is missing
facts — Graphiti and cognee returned "unknown" far more often than
the upper cluster (8.38–11.14%), because the responder was instructed
to decline rather than guess when context was insufficient.

MemJudge Season 1 (1 Nov 2026, all 1,986 LoCoMo questions, up to 30
results per question) tells the same story with a different harness:

| System | Accuracy | Tokens / question |
|---|---:|---:|
| Recalld (retrieval recall) | 87.8% | 460 |
| Mem0 open source | 85.8% | 1,357 |
| Supermemory (hosted) | 80.9% | 2,334 |
| BM25 keyword baseline | 70.7% | 1,331 |
| Letta (hosted) | 61.5% | 1,439 |
| Zep Graphiti open source | 53.3% | 1,200 |

Note the split: the open-source Graphiti engine scores 53.3% here,
while Zep's hosted product claims 94.7% on LoCoMo with a different
reader, judge, and retrieval setup. Hosted products were not tested
in MemJudge; these results say nothing about them — and Zep's own
figure says nothing about the open-source engine in isolation.

Cognee's own head-to-head (24 HotPotQA questions, 45 repeated runs
per system, same DeepEval scoring) is the one place a graph system
leads: cognee 0.85 DeepEval correctness, Graphiti 0.74, LightRAG
0.67, Mem0 0.54, with cognee's tuned GRAPH_COMPLETION_COT retriever.
That is cognee's benchmark, on a tiny subset, with competitors on
their published defaults and no tuning sweep on them — treat it as
evidence that tuning and retriever choice dominate, not as a general
ranking.

### 4.3 Where graph does win

Graph RAG wins decisively on multi-hop relational queries, and loses
on single-hop lookup:

- Microsoft GraphRAG, enterprise benchmark: 86% accuracy vs 32% for
  baseline vector RAG — a 54-point gap; +26% comprehensiveness,
  +57% diversity vs standard vector retrieval.
- MultiHopRAG: GraphRAG-V improved recall by 11 points over a strong
  vector-store baseline.
- Natural Questions (single-hop): GraphRAG underperformed vanilla
  RAG by 13.4% — it is optimised for relational depth, not
  encyclopedic lookup.
- Time-sensitive queries: accuracy drops of up to 16.6% from stale
  entity representations.

The pattern is consistent: graph's value scales with query
complexity. For simple retrieval it adds cost and latency with no
accuracy gain; for multi-hop relational queries it is not close.

## 5. What the better systems do differently

They do not win by reasoning better. They win by extracting and
retrieving better, and by not trusting the graph blindly:

- **Verified extraction over committed premises.** Mem0 is additive
  extraction + multi-signal retrieval, and lets the reader model sort
  out contradictions. It does not assign a formal truth value to a
  guess and then multiply it down a chain.
- **Temporal invalidation.** Zep / Graphiti store facts as edges with
  explicit validity windows; a contradicting fact marks the old edge
  invalid at a timestamp instead of deleting it. That is the single
  most production-relevant idea in the graph-memory family.
- **Hybrid retrieval.** Vector + BM25 + graph traversal (BFS), not
  one signal alone. Omega's recall, by contrast, is embedding
  top-20 in the atlas's reading of the code.
- **A reader allowed to say "unknown".** The independent harness
  shows the cost of the opposite: Graphiti / cognee declined on a
  quarter of questions because the retrieved context was
  insufficient. That is an extraction failure presenting as a
  reasoning failure — fix extraction, not the logic.
- **Cost and latency as first-class claims.** Mem0's own paper shows
  full-context scoring *higher* on accuracy (72.90%) than its best
  memory configuration (68.44%); the memory claim rests on 91%
  lower p95 latency and >90% token savings. Any production case for
  a memory system has to be made on those axes, not on a single
  accuracy number.

## 6. Fleet take

For Yellowstone / the fleet, the lesson is not "avoid graphs" and
not "adopt Omega". It is narrower:

- **Borrow:** the proof trail (a conclusion with its evidence and
  arithmetic); the persistent-memory ambition; temporal invalidation
  (Zep/Graphiti's validity windows) as the way to handle facts that
  change; hybrid retrieval over a single embedding signal.
- **Do not borrow:** a premise pipeline in which an LLM writes facts
  into a symbolic store and a formal engine reasons from them as if
  they were verified. That is the step that turns a 55%-accurate
  extractor into a 17%-accurate 3-hop conclusion.
- **Production pattern to aim for:** aggressive, verified extraction;
  temporal invalidation; hybrid retrieval; and a reader LLM allowed
  to say "unknown" or ignore a bad fact, rather than being forced to
  reason from it.
- **Omega's proper place:** a research vehicle for lifelong learning,
  self-modification, and explainable agency — SingularityNET's AGI
  research programme, not a production memory layer. Its long-running
  demo (Eray Index, months in internal chats) is evidence it can run
  continuously, not evidence it is accurate enough to act on
  unattended.
- **What would have to change for Omega to become production-ready:**
  a 1.0 with a stable API and no silent breaking renames; a security
  audit and proven prompt-injection hardening (not "ongoing tests");
  published evals on a standard benchmark with a fixed harness;
  observability (traces, token usage, tool calls) and a supported
  deployment path beyond IRC/Telegram; and, above all, a premise
  pipeline whose accuracy is measured end-to-end and gated before
  facts enter the symbolic store.
