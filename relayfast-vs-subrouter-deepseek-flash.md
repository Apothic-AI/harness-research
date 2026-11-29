# relay.fast vs SubRouter — `deepseek-v4.1-flash-1017`, priced from our own usage

*Worker `relayfast-cmp` · 2026-11-25 ~12:55 GMT-5 · Read-only: `subrouterctl` queries and reads only; nothing written under `/home/bitnom/Code/yellowstone`, no git operations, no model calls.*

**Headline.** On every bucket, SubRouter's measured billed rate came out **13.6% below relay.fast's implied rate** — $12.96 vs $15.00 per M prompt tokens (non‑cache), $51.84 vs $60.00 per M completion tokens, $0.26 vs $0.30 per M cache‑read tokens. Priced across routes, relay.fast's 8 logged calls would have cost **$0.011224** on SubRouter instead of the **$0.012988** billed (‑$0.001764, ‑13.6%); the SubRouter burst would have cost **$0.018122** on relay.fast instead of **$0.015654** (+15.8%). The two logs are **different traffic**: SubRouter recorded zero requests — for any model — inside the relay.fast window.

---

## 1. relay.fast side — implied rates from the pasted log

Source: `relayfast-usage-input.txt` (the log verbatim). 8 `Usage` rows plus 1 `Error` row ("model temporarily unavailable", no cost), all 2026‑11‑25 11:41:27–12:09:58.

**Totals over the 8 billed rows**

| metric | value |
|---|---|
| prompt tokens | 1,608,883 |
| — of which cache read | 982,784 (61.1% of prompt) |
| — billable (non-cache) prompt | 626,099 |
| completion tokens | 55,059 |
| cost billed | $0.012988 |
| wall time | 2,033 s total / 254 s per request |

**Implied rate derivation.** The log does not print unit rates, so the 8 row costs were fitted with `cost = noncache·P + completion·C + cache·R`. Least squares gives P = $0.015003/M, C = $0.059967/M, R = $0.00029818/M — within rounding of the exact round schedule **P = $0.015/M, C = $0.06/M, R = $0.0003/M**, which reconciles every row to a maximum absolute error of **$0.00000093** (≈0.06% of the largest row). No per-request fee is needed to explain any row.

**relay.fast effective-rate table**

| bucket | tokens | implied $/M | billed $ |
|---|---|---|---|
| non-cache prompt | 626,099 | **0.01500** | 0.009391 |
| cache read | 982,784 | **0.00030** | 0.000295 |
| completion | 55,059 | **0.06000** | 0.003304 |
| prompt-side, cache included | 1,608,883 | **0.00602** | 0.009686 |
| all tokens, blended | 1,663,942 | 0.00781 | 0.012988 |
| per request | — | — | 0.0016235 |

**Per-row fit** (predicted = noncache×0.015/M + completion×0.06/M + cache×0.0003/M):

| time | prompt | cache | completion | cost $ | predicted $ | Δ $ |
|---|---|---|---|---|---|---|
| 12:09:58 | 184,622 | 180,224 | 10,010 | 0.000720 | 0.0007206 | −0.0000006 |
| 12:04:17 | 293,904 | 172,032 | 2,248 | 0.002014 | 0.0020146 | −0.0000006 |
| 12:01:18 | 282,366 | 157,696 | 9,315 | 0.002476 | 0.0024763 | −0.0000003 |
| 11:56:23 | 92,815 | 0 | 8,640 | 0.001910 | 0.0019106 | −0.0000006 |
| 11:50:38 | 172,527 | 163,840 | 6,114 | 0.000546 | 0.0005463 | −0.0000003 |
| 11:47:21 | 273,154 | 28,416 | 7,658 | 0.004140 | 0.0041391 | +0.0000009 |
| 11:43:20 | 159,266 | 143,360 | 4,641 | 0.000560 | 0.0005601 | −0.0000001 |
| 11:41:27 | 150,229 | 137,216 | 6,433 | 0.000622 | 0.0006223 | −0.0000003 |

**Worked examples (the two largest-cache rows)** — residual method at P = $0.015/M, C = $0.06/M:

- **11:50:38** — prompt 172,527, cache 163,840 (95.0% cached), completion 6,114, cost $0.000546.
  non-cache 8,687 × $0.015/M = $0.00013030; completion 6,114 × $0.06/M = $0.00036684; sum $0.00049714.
  Residual $0.00004886 ÷ 163,840 cache tokens = **$0.000298/M implied cache-read price**.
- **12:09:58** — prompt 184,622, cache 180,224 (97.6% cached), completion 10,010, cost $0.000720.
  non-cache 4,398 × $0.015/M = $0.00006597; completion 10,010 × $0.06/M = $0.00060060; sum $0.00066657.
  Residual $0.00005343 ÷ 180,224 cache tokens = **$0.000296/M implied cache-read price**.

Both land on ≈$0.0003/M, and all eight rows' implied cache-read values fall in $0.000296–0.000300/M (the outlier row with only 28k cache tokens reads $0.000333/M because its $0.000004 rounding swamps the small cache volume).

## 2. SubRouter side — what we were actually billed

Source: `subrouterctl` (full path `/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl`), live reads with `--cache-ttl 0`.

**The same window is empty.** Queries for `deepseek-v4.1-flash-1017` — and, separately, for *all* models — over 11:35–12:15 local returned **0 rows**. SubRouter simply was not serving this traffic in the relay.fast window; the nearest usage is a burst starting 12:22:14. The primary sample below is therefore that burst (12:22:14–12:46:35, 28 usage rows, complete as of 12:46:40); full-day and first-sample figures are given for robustness.

**Marginal billed rates** (identical for all 28 burst rows and all 39 rows today — one provider, one rate combo):

| bucket | rate |
|---|---|
| prompt, non-cache | **$0.01296 / M** |
| completion | **$0.05184 / M** |
| cache read | **$0.00026 / M** |
| cache creation, 5 min | $0.01296 / M |
| cache creation, 1 h | $0.02592 / M |

Provider: **Guansji API** (slug `stableai`, group `provider:stableai`) — 28/28 burst rows, 39/39 day rows; no failover to other providers occurred. No separate cache-creation charge appears in the billed rows; non-cache prompt is billed at the input rate.

*Conversion check:* the tool's `/home/bitnom/...` default 500,000 quota units per USD reproduces the rows' own provider prices exactly — 0.00648 quota/token ÷ 500,000 = $1.296e-8/token = $0.01296/M input; ×4 completion ratio = $0.05184/M; ×0.0200617 cache ratio = $0.00026/M.

**SubRouter effective-rate table**

| sample | rows | quota | cost $ | prompt | cache | completion | $/M prompt-side (cache incl.) | $/M completion | $/request | $/M all tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| burst 12:22–12:46 | 28 | 7,827 | 0.015654 | 1,967,286 | 1,107,456 (56.3%) | 81,543 | **0.005811** | **0.05184** | **0.000559** | 0.007640 |
| day 01:50–12:46 | 39 | 10,352 | 0.020704 | 2,571,402 | 1,434,496 (55.8%) | 108,028 | **0.005875** | **0.05184** | **0.000531** | 0.007727 |
| first 8-row sample | 8 | 3,309 | 0.006618 | 743,649 | 276,096 (37.1%) | 9,411 | **0.008245** | **0.05184** | **0.000827** | 0.008788 |

Burst billed-bucket split: prompt (non-cache) $0.011143, completion $0.004227, cache read $0.000288. Row sums reconcile with `usage stats` exactly (quota 7,827 / tokens 2,048,829 for the burst; 10,352 / 2,679,430 for the day); only the integer-quota rounding differs, by ~2 quota units total. Wall time: 2,230 s over 28 requests (79.6 s average).

## 3. The comparison

**Unit difference** — SubRouter's measured billed rate vs relay.fast's implied rate:

| bucket | relay.fast $/M | SubRouter $/M | difference | relative |
|---|---|---|---|---|
| prompt, non-cache | 0.01500 | 0.01296 | −0.00204 | −13.6% |
| completion | 0.06000 | 0.05184 | −0.00816 | −13.6% |
| cache read | 0.00030 | 0.00026 | −0.00004 | −13.3% |

SubRouter/RF rate ratio is 0.864 on prompt and completion, 0.867 on cache read. Both routes price a cache read at ≈2% of their input rate ($0.0003/$0.015 = 2.00%; $0.00026/$0.01296 = 2.01%).

**Cross-priced workloads** (the apples-to-apples comparison — per-request averages are confounded because the two windows have different sizes):

| workload | billed on its own route | priced on the other route | difference |
|---|---|---|---|
| relay.fast's 8 calls (1.61 M prompt, 55 k completion) | $0.012988 | $0.011224 on SubRouter | **−$0.001764 (−13.6%)** |
| SubRouter's 28-call burst (1.97 M prompt, 82 k completion) | $0.015654 | $0.018122 on relay.fast | **+$0.002468 (+15.8%)** |

## 4. The `0.1x` multiplier

The log header labels the model `deepseek-v4.1-flash-1017 (deepseek-standard · 0.1x)` and never defines the multiplier or a base price.

What the arithmetic shows: the pasted dollar amounts reconcile to **$0.015 / $0.06 / $0.0003 per M** (input / completion / cache read) — exactly **one tenth of $0.15 / $0.60 / $0.003 per M**. So `0.1x` is consistent with a 10% factor applied to a base "standard" rate card of $0.15/$0.60/$0.003, and **the pasted costs already include it**: the amounts match the tenth-rate schedule, not the base schedule (un-discounted, these same tokens would have cost $0.1299, i.e. 10× the $0.012988 billed).

What cannot be verified from the log: the definition of the base card itself. The $0.15/$0.60 shape does appear as "official" USD pricing on two SubRouter listings for this exact model (7Code, XCGX AI), which makes the inference plausible but does not prove relay.fast's definition. If the operator needs the base card confirmed, it must come from relay.fast's own pricing page or invoice — it is not in the log.

## 5. Cache behaviour

- relay.fast: 982,784 cache-read tokens = **61.1%** of prompt tokens overall; per-row share 0%–97.6%; six of eight rows are 56–98% cached.
- SubRouter: 1,107,456 cache-read tokens = **56.3%** of prompt tokens in the burst (55.8% across the day); per-row share 0%–98.7%; many rows are >90% cached (e.g. 216,064/218,959 = 98.7%).
- So yes — SubRouter's rows show **comparable cache use**: the same heavy prefix-cache pattern on individual requests. The aggregate share difference (61% vs 56%) is workload shape, not route behaviour.
- Cache-read price difference: $0.00030 vs $0.00026 per M (−13.3%). On relay.fast's cache volume that is $0.000039 — negligible. Nothing in either dataset suggests one route charges materially more for cache.

## 6. Traffic identity

**The pasted relay.fast rows cannot be matched to SubRouter rows — they are different traffic.** Evidence:

- SubRouter returned **0 rows for this model in 11:35–12:15**, and **0 rows for any model** in that window.
- Today's SubRouter rows for this model are two separate clusters: 01:50:38–02:01:56 (10 rows) and 12:22:14–12:46:35 (28 rows). relay.fast's rows sit at 11:41:27–12:09:58 — between the clusters, with nothing on SubRouter.
- No timestamp is shared; no (prompt, completion) token pair occurs on both sides.
- The symmetry that both sides had 8 rows in my first look was a fetch-time artifact — the SubRouter burst has 28 rows and was still growing while I worked. Do not treat the two as the same calls; the rate comparison stands on its own, but neither log is a sample of the other.

## 7. Numbers that could not be established

1. **The base rate card behind `0.1x`** — inferred as $0.15/$0.60/$0.003 per M from the arithmetic; not stated anywhere in the log.
2. **relay.fast's upstream provider** — the log says nothing about who served the requests (SubRouter's rows say Guansji API/stableai).
3. **Any relay.fast non-token charges** (plan fee, minimums) — the log shows per-request token costs only; nothing here can rule out a subscription component.
4. **Wall-time comparability** — relay.fast 254 s/request average vs SubRouter 80 s is confounded by different prompt/completion sizes; not used in any pricing conclusion.
5. **A true "same window" SubRouter sample** — impossible by construction: SubRouter has no traffic in the relay window (section 6).

Data caveats: SubRouter's `logs` `id` field is not unique (two distinct requests share id 284 — 67,768+2,577 and 30,675+9,518 tokens); rows were counted as returned and validated against `usage stats`, which matches row sums exactly. The burst is a live snapshot; traffic continued during the analysis.

## Appendix A — SubRouter model directory listings (all 38, `model list -q deepseek-v4.1-flash-1017`)

`vs official %` is the returned `official_discount_percent` (negative = below the official reference); `hit rate` is the provider's reported cache-hit rate (`-1` = no data). Prices are per M tokens in the listing's currency. Guansji API (bolded in spirit: row 5) is the one our billed rows actually used.

| provider | cur | input | output | cache read | cache creation | hit rate % | vs official % | mode |
|---|---|---|---|---|---|---|---|---|
| OfficeCheaper | USD | 0 | 0 | 0 | 0 | -1 | 0 | tiered_expr |
| OfficeCheaper | USD | 0 | 0 | 0 | 0 | -1 | 0 | tiered_expr |
| OfficeCheaper | USD | 0 | 0 | 0 | 0 | -1 | 0 | tiered_expr |
| TokenHub | USD | 0.0119 | 0.0476 | 0.000238 | 0 | 4.45 | -96.03 | ratio |
| **Guansji API** | **USD** | **0.01296** | **0.05184** | **0.00026** | **0.01296** | **75.49** | **-95.68** | **ratio** |
| Kiyara | USD | 0.017 | 0.068 | 0.00034 | 0 | -1 | -94.33 | ratio |
| RedQueen | USD | 0.03 | 0.12 | 0.001 | 0 | 83.76 | -90 | ratio |
| XCGX AI | USD | 0.09 | 0.36 | 0.0018 | 0 | -1 | -40 | ratio |
| 星桥AI | USD | 0.1 | 0.4 | 0.002 | 0 | -1 | -66.67 | ratio |
| 7Code | USD | 0.12 | 0.48 | 0.0024 | 0 | 82.03 | -20 | ratio |
| 7Code | USD | 0.17 | 0.68 | 0.0034 | 0 | 82.03 | -43.33 | ratio |
| 星球中转站 | USD | 0.18 | 0.72 | 0.0036 | 0 | -1 | -40 | ratio |
| PandaAI | USD | 0.18 | 0.72 | 0.0036 | 0 | -1 | -40 | ratio |
| OrangeAPI | USD | 0.18 | 0.72 | 0.0036 | 0 | -1 | -40 | ratio |
| Cybersol | CNY | 0 | 0 | 0 | 0 | -1 | 0 | tiered_expr |
| Kriora | CNY | 0.0432 | 0.1728 | 0.00104 | 0.054 | 67.91 | -97.88 | ratio |
| Best | CNY | 0.0505 | 0.2019 | 0.001215 | 0.0631 | 74.51 | -97.52 | ratio |
| 000 | CNY | 0.0511 | 0.2043 | 0.00123 | 0.0639 | 74.29 | -97.5 | ratio |
| a6aa | CNY | 0.054 | 0.216 | 0.0013 | 0 | 75.71 | -97.35 | ratio |
| 满血AI | CNY | 0.075 | 0.3 | 0.0015 | 0 | -1 | -96.32 | ratio |
| fate86api | CNY | 0.08 | 0.32 | 0.0016 | 0 | 2.01 | -96.08 | ratio |
| o2oai | CNY | 0.108 | 0.432 | 0.00216 | 0 | 10.89 | -94.71 | ratio |
| 曲奇ai | CNY | 0.12 | 0.48 | 0.0024 | 0 | 10.84 | -94.12 | ratio |
| 一达极速AI | CNY | 0.12 | 0.48 | 0.0024 | 0 | 21.54 | -94.12 | ratio |
| RelAI | CNY | 0.123 | 0.492 | 0.00246 | 0 | 46.28 | -93.97 | ratio |
| x-loop | CNY | 0.13 | 0.52 | 0.0026 | 0 | 0.82 | -93.63 | ratio |
| TokenX | CNY | 0.14 | 0.56 | 0.0028 | 0 | 11.94 | -93.14 | ratio |
| LingAI | CNY | 0.15 | 0.6 | 0.003 | 0 | 74.76 | -92.65 | ratio |
| BangAi | CNY | 0.18 | 0.72 | 0.0036 | 0 | 12.26 | -91.18 | ratio |
| GETAPI | CNY | 0.18 | 0.72 | 0.0036 | 0 | 6.24 | -91.18 | ratio |
| 星AI | CNY | 0.18 | 0.72 | 0.0036 | 0 | 1.44 | -91.18 | ratio |
| Orbelis | CNY | 0.2 | 0.8 | 0.004 | 0 | 66.35 | -90.2 | ratio |
| beat-ai | CNY | 0.4 | 1.6 | 0.008 | 0 | 56.93 | -80.39 | ratio |
| 老六 | CNY | 0.595 | 2.38 | 0.0119 | 0 | -1 | -70.83 | ratio |
| PixStudio | CNY | 0.6 | 2.4 | 0.012 | 0.6 | 68.9 | -70.59 | ratio |
| LingAI | CNY | 0.92 | 3.68 | 0.23 | 0 | 96.35 | -54.9 | ratio |
| ModelPort AI | CNY | 1.02 | 4.08 | 0.0204 | 0 | -1 | -50 | ratio |
| sh00t.host | CNY | 1.02 | 4.08 | 0.0204 | 0 | -1 | -50 | ratio |

## Appendix B — SubRouter burst, per-row (12:22:14–12:46:35, 28 rows)

Cost = quota ÷ 500,000. Totals reconcile with `usage stats` exactly.

| # | time | quota | prompt | of which cache | completion | wall s | cost USD |
|---|------|-------|--------|----------------|------------|--------|----------|
| 1 | 12:22:14 | 1428 | 216377 | 6144 | 2497 | 200 | 0.002856 |
| 2 | 12:24:45 | 106 | 218959 | 216064 | 2296 | 145 | 0.000212 |
| 3 | 12:25:07 | 96 | 14710 | 2048 | 532 | 21 | 0.000192 |
| 4 | 12:25:26 | 16 | 15513 | 14336 | 249 | 18 | 0.000032 |
| 5 | 12:25:52 | 117 | 15873 | 0 | 552 | 25 | 0.000234 |
| 6 | 12:26:07 | 1399 | 221323 | 6912 | 341 | 81 | 0.002798 |
| 7 | 12:26:44 | 77 | 19401 | 15104 | 1838 | 52 | 0.000154 |
| 8 | 12:27:30 | 70 | 21493 | 15488 | 1106 | 44 | 0.000140 |
| 9 | 12:28:01 | 40 | 22640 | 19072 | 559 | 30 | 0.000080 |
| 10 | 12:28:28 | 32 | 23457 | 22272 | 811 | 26 | 0.000064 |
| 11 | 12:28:35 | 361 | 65600 | 12288 | 556 | 10 | 0.000722 |
| 12 | 12:28:46 | 199 | 24955 | 0 | 1449 | 18 | 0.000398 |
| 13 | 12:29:45 | 428 | 67768 | 12288 | 2577 | 69 | 0.000856 |
| 14 | 12:30:47 | 70 | 70914 | 67456 | 1512 | 59 | 0.000140 |
| 15 | 12:32:11 | 299 | 30675 | 23040 | 9518 | 204 | 0.000598 |
| 16 | 12:35:34 | 493 | 43060 | 20480 | 13289 | 202 | 0.000986 |
| 17 | 12:38:55 | 323 | 56531 | 28672 | 5361 | 199 | 0.000646 |
| 18 | 12:39:08 | 74 | 74059 | 71680 | 1898 | 72 | 0.000148 |
| 19 | 12:39:22 | 48 | 61928 | 56192 | 125 | 26 | 0.000096 |
| 20 | 12:39:38 | 414 | 62166 | 0 | 423 | 15 | 0.000828 |
| 21 | 12:40:12 | 37 | 63088 | 61568 | 752 | 33 | 0.000074 |
| 22 | 12:40:42 | 19 | 63881 | 62720 | 125 | 29 | 0.000038 |
| 23 | 12:42:54 | 525 | 78904 | 73728 | 18589 | 224 | 0.001050 |
| 24 | 12:43:06 | 173 | 65054 | 63488 | 5981 | 143 | 0.000346 |
| 25 | 12:44:18 | 93 | 71080 | 64640 | 1647 | 71 | 0.000186 |
| 26 | 12:44:44 | 27 | 72768 | 70656 | 148 | 25 | 0.000054 |
| 27 | 12:45:49 | 703 | 130648 | 28672 | 1496 | 79 | 0.001406 |
| 28 | 12:46:35 | 160 | 74461 | 72448 | 5316 | 110 | 0.000320 |
| | **total** | **7827** | **1967286** | **1107456** | **81543** | **2230** | **0.015654** |

## Evidence index — `research/relayfast-evidence/`

Raw inputs and derived artifacts relied on (all under this space, nothing written in yellowstone):

- `relayfast-usage-input.txt` — the pasted log, verbatim copy.
- `subrouter-logs-burst-raw.json`, `subrouter-stats-burst-raw.json` — live burst fetches (primary sample).
- `subrouter-logs-today-raw.json`, `subrouter-stats-today-raw.json` — full-day fetches.
- `subrouter-usage-logs-raw.json`, `subrouter-usage-stats-raw.json` — first (8-row) sample fetches.
- `subrouter-logs-exactwindow-raw.json`, `allmodels-logs-1135-1215-raw.json` — the empty 11:35–12:15 window checks (model-filtered and all-models).
- `subrouter-model-listings-raw.json` — all 38 directory listings.
- `compute.py`, `computation-report.txt` — analysis script and its printed report.
- `derived-analysis.json` — all derived totals/rates (relay, burst, day, first-8, comparison, identity, wall sums).
- `derived-subrouter-listings.json`, `listings-table.md` — flattened listings.
- `burst-rows-table.md` — per-row burst table.

No API keys or token secrets are stored in any of these files.
