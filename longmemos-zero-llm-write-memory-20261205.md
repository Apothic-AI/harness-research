# LongMemOS: zero-LLM-write deterministic long-term memory

LongMemOS is the deterministic end of the agent-memory design
space, and the strongest claim yet for that direction: a single
Rust binary that writes long-horizon agent memory with no LLM and
no learned embedding on the write path, and still reports 95.40%
on LongMemEval-S. That matters here for two reasons. It is squarely
Tom's deterministic-first rule applied to memory — no agent in the
loop burning tokens on every write, provenance preserved verbatim
instead of summarised away — and it is directly comparable to
Tom's own deterministic-memory-framework (dmf / dmf-rs, with a
LongMemEval setup) on vici. The last deterministic memory system
filed, MGMem, scored 75.89% on LoCoMo and did not beat Mem0;
LongMemOS claims a different league entirely, which is exactly why
the caveats in §5 need to travel with the headline.

- Paper: Yi Wang (Fidwell Technology) — "LongMemOS: Zero-LLM-Write
  Deterministic Long-Term Memory for Enterprise AI Agents" —
  arXiv:2612.04831v1, submitted Dec 3, 2026 —
  https://arxiv.org/abs/2612.04831v1
- Retrieved: 2026-12-05, abstract + full HTML text. Figures below
  are the paper's own; see §5 for the caveats that travel with
  them.
- Filed at Tom's direction, from his feed. Also added Dec 5, 2026
  to the State-of-the-Art Agentic Memory Muse space
  (slug state-of-the-art-agentic-memory), alongside Mem-∞
  (arXiv:2612.05129v1) as the opposite-philosophy contrast:
  deterministic verbatim ledger vs learned hazy in-model state.

## 1. What LongMemOS is

A single-executable Rust deterministic memory operating system built
around write-path separation:

- **Zero-LLM write path.** On every ingest: zero LLM calls, zero
  learned embedding computations, zero outbound network calls.
  Incoming turns are persisted verbatim, offline, in an encrypted
  append-only local store, split at 32 KiB UTF-8 character
  boundaries, with server-assigned monotonic sequence numbers and
  UTC commit timestamps, SHA-256 digest verification, and an
  embedded lightweight graph index.
- **Conflict tracking decoupled from writes.** Prior versions are
  retained; fact/policy revisions link via explicit supersedes
  version chains separating Active records from Superseded history,
  resolved at query/consolidation time, preserving time-travel
  auditability. Optional off-path asynchronous consolidation
  (Deep-Dream) runs during off-peak windows, off the critical
  write path.
- **Multi-path deterministic retrieval.** Lexical-morphological
  matching, structural anchors from the embedded graph index,
  offline cross-lingual concept bridging, and temporal
  neighbourhood signals, with mandatory pre-filtering by authorized
  read scopes, ABAC classification ceilings, and optional as_of
  snapshot timestamps before any scoring. An optional semantic
  plugin interface is retained without altering the
  zero-dependency default path.
- **UAMP v0.2.0 protocol.** Open Data Plane (/v2/memories/*) with
  hierarchical Scope URIs, atomic idempotency, strong commit
  visibility, offline Ed25519 license domain isolation, physically
  separated from an administrative Control Plane. Integration via
  reverse proxy, MCP server adapter, or Python/TypeScript SDKs.

The design argument: write-time LLM invocation adds per-turn
inference charges, couples write availability to model endpoints,
and repeated summary rewriting drops negative constraints, exact
thresholds, and minority exceptions while obscuring verbatim
provenance. LongMemOS removes the model from the write path
entirely and pays for intelligence only at read time.

## 2. Setup

- One frozen engine binary for all evaluations, SHA-256
  6fe5dc92554adaad94128f44d566c826a95f0dedc332d929e6d3e09f3ab6baba.
- Five public benchmarks, six evaluation sets, 10,957 dataset-item
  evaluations (the 500 LongMemEval item IDs are reused across S
  and M).
- **Reader model: DeepSeek V4.1 Flash 1017** (LongMemEval logs
  record the literal vendor ID deepseek-v4-1-flash-261017;
  provider-side alias equivalence is not separately proven in the
  lock files). This is the fleet default model, which makes the
  result unusually relevant: the headline was achieved with a
  cheap reader and no write-time model at all.
- Judge: GPT-4o-2024-08-06 for 9,286 items; deterministic official
  metrics for 1,671 MemoryAgentBench items.
- Anti-leakage guardrails stated: ingestion/indexing/retrieval/
  selection exclude oracle fields; PersonaMem-v2 system persona
  headers stripped before ingestion.
- Released: 10,957-record sanitized judgment kit, offline
  verifier, UAMP v0.2.0 spec and SDKs, failure diagnostics
  (github.com/LongmemOS/longmemos-benchmarks). Blind third-party
  testing via a 72-hour credential from the author.

## 3. Results (paper's own)

- **LongMemEval-S: 95.40%** (477/500, ~115k tokens/instance).
- **LongMemEval-M: 92.40%** (462/500, same 500 IDs, ~1.5M
  tokens/instance) — a 3.00-point drop across ~13x history length,
  full canonical corpus, no oracle session injection.
- **LoCoMo: Cat 1–4 92.86%** (1,430/1,540), Cat 5 adversarial
  65.02% (290/446), **overall 86.61%** (1,720/1,986). The Cat 1–4
  scope is not comparable to other systems' full-LoCoMo numbers.
- **BEAM 1M/10M subsets: 71.22% pass** (641/900, mean rubric
  65.24%); 1M 73.86% pass, 10M 62.00% pass.
- **PersonaMem-v2 128k: 75.92% mean**, 80.36% pass, 65.42%
  scoring ≥0.9 (5,000 items). No monotonic drop at longest
  evidence distances; updated-preference items score higher than
  static ones (+5.50 points, distinct subsets).
- **MemoryAgentBench: 75.92% micro-average**, but aggregation
  matters — 66.96% four-capability item-pooled, 64.75%
  paper-grouped at R@10, 63.64% at R@5 (2,071 items).
  Single-hop conflict resolution CR-SH 91.00% (published
  references: GPT-4o full-context 60.0%, Mem0 18.0–25.0% in cited
  studies); **multi-hop conflict resolution CR-MH 10.00%** — a
  clear limitation of the frozen binary, though above the 7.0%
  historical max in one cited table and below later 28.0%/35.0%
  system reports.
- **Efficiency:** frozen binary 167 ms cold start, ~75 MB typical
  RSS, ~195 MB peak on BEAM-10M, USD 0 write-time model fee.
  Separate v2.1 enterprise tests: 40.3 ms median cold start
  Linux/WSL2, 59.3 ms Windows.
- **Reader sensitivity:** on 225 paired items with byte-identical
  retrieval prompts, DeepSeek V4.1 Flash 1017 vs Gemini 4 Carbon
  tied overall (−0.28 points), Flash ahead on PersonaMem-v2
  (+1.40), Gemini ahead on long-range understanding by +8.16
  points. No general reader-independence claim; generation
  quality still matters on synthesis-heavy tasks.

## 4. Connections

- **Deterministic-first rule.** No agent-mediated write, no
  per-turn inference charge, nothing summarised away. The same
  instinct as the hybrid memory search built Dec 5, 2026
  (BM25 + trigram exact matching beating native vector-only
  recall on exact identifiers) and the deterministic stub-provider
  tests preferred for fleet mechanisms.
- **Memory study.** Supersedes chains are the invalidation
  discipline the memory study's one-line verification policy
  supplied behaviourally (stale-information trap 40% → 15%; fresh
  memory 6/16 → 16/16), here made structural and deterministic
  rather than prompt-level. CR-SH 91.00% is consistent with that;
  CR-MH 10.00% shows where structural invalidation stops helping —
  when resolving the conflict itself needs multi-hop reasoning.
- **Omega / graph memory note.** Zep/Graphiti's validity windows
  were the winning production pattern there (verified extraction,
  temporal invalidation, hybrid retrieval, reader allowed to say
  "unknown"); LongMemOS keeps temporal invalidation and hybrid
  retrieval but replaces LLM extraction with verbatim storage and
  deterministic indexing. Against MGMem (75.89% LoCoMo,
  zero generative indexing, did not beat Mem0), LongMemOS is the
  first deterministic-write claim in Mem0's league.
- **Mem-∞ contrast (same space update).** Opposite philosophy:
  Mem-∞ (arXiv:2612.05129v1) puts memory formation inside the
  embedding model — learned associative state, low-rank coupling,
  hazy per-question embeddings, 95.0% LoCoMo with naive RAG and a
  DeepSeek-V4.1-Flash answer model. LongMemOS keeps the record
  verbatim and the state auditable; Mem-∞ learns the organizing
  process itself (explicit Bitter Lesson framing, rhyming with
  Freehand). The pair frames the open question cleanly: how much
  of memory quality is retrieval discipline over a faithful
  record, and how much is learned organization?
- **RACE / SC2SE.** RACE showed dead guidance actively hurts and
  utility must be measured, not self-reported; supersedes chains
  are the memory analogue of gated acceptance — old facts are
  marked superseded, not silently overwritten or left competing.
- **Tom's own dmf / dmf-rs.** Deterministic memory framework with
  a LongMemEval setup already on vici. LongMemOS is a comparable
  external datapoint and a candidate design reference (32 KiB
  UTF-8 partitioning, monotonic sequence + digest verification,
  scope pre-filtering, supersedes chains), not a replacement
  decision.

## 5. Caveats

- Dec 3, 2026 preprint, single author, self-reported, not
  independently replicated.
- The authors explicitly did **not** rerun external systems under
  a shared protocol and do not assert controlled head-to-head
  dominance. 95.40% LongMemEval-S sits above Mem0 platform 94.4%
  and Mastra Observational Memory 94.87% in the State-of-the-Art
  Agentic Memory space, but under a different reader (DeepSeek
  V4.1 Flash 1017), judge (GPT-4o), prompts, and aggregation —
  not a controlled win.
- "Zero-LLM write" is not zero-LLM overall: reader and judge
  costs are real and accounted separately; the saving is the
  write path and provenance, not the whole pipeline.
- Offline verification covers the published judgments and
  aggregates, not independent replay of unpublished raw prompt
  transcripts. 6.56% of published prediction lines carry
  redaction masks. Blind testing requires a credential from the
  author; engine source availability beyond benchmarks/spec is
  an open question.
- Benchmark QA is not fleet work: multi-session factual recall
  under a frozen binary does not by itself establish value for
  lane memory, handovers, or guidance stores, where the
  stale-trap and multi-hop conflict cases are the hard part —
  and CR-MH 10.00% is exactly that weakness.
- No experiment, lane, mode file, or implementation is authorised
  by this filing. Any follow-up (e.g. dmf-rs comparison run,
  stale-trap test of supersedes chains, blind credential request)
  is Tom's call.
