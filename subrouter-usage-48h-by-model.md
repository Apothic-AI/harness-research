# SubRouter usage, 48h by model

Window: **2026-11-23 15:08:58 EST → 2026-11-25 15:08:58 EST**
(2026-11-23T20:08:58Z → 2026-11-25T20:08:58Z, epoch 1795464538 → 1795637338, exactly 48h).

Pull: `subrouterctl usage logs --limit 0 -o json --cache-ttl 0`, split by `--type 2`
(usage) and `--type 5` (errors), paginated to exhaustion, plus `usage stats` for the
same window. Raw JSON, the aggregation script and the exact commands are in
`research/subrouter-usage-48h-evidence/` (`pull.sh`, `aggregate.py`).

## 1. Window and coverage

| Item | Value |
|---|---|
| Usage rows (`type=2`) | **3,063** |
| Error rows (`type=5`) | 54 (quota 0, tokens 0) |
| Row timestamps | 2026-11-23T20:09:21Z → 2026-11-25T20:08:58Z (inside the window) |
| Pagination | `--type 2`: 61 full pages of 50 + a final page of 13, then empty pages; the unfiltered pull likewise walked to an empty page 64. The walk reached the end of the result set, not a server cap |
| Row quota | 3,800,053 |
| `usage stats` quota | 3,800,053 → **diff 0** |
| Row tokens (prompt+completion) | 1,134,912,249 |
| `usage stats` token | 1,134,912,249 → **diff 0** |

**Completeness caveat, resolved.** The unfiltered pull (no `--type`) returned 3,113 rows
and missed the stats totals by 5,005 quota / 1,345,946 tokens (+0.13%). Cause: the CLI
collapses rows that share `created_at`, and in this window four billed `gpt-6.2-sol`
requests each have a `type=5` error row at the same second, so the unfiltered list dropped
the four billed rows (2,243 / 2,295 / 304 / 163 quota). Pulling `--type 2` and `--type 5`
separately recovers them and reconciles to the last unit. Every number below is from the
`--type 2` set, which is exact against `usage stats` for both quota and tokens.

Quota → USD: the rows' own per-token contract confirms **500,000 quota per USD**
(`model_ratio` 0.00648 quota/token against a $0.01296/M input price, and per-row
recomputation matches billed quota to within 1.5 units on every `per_token` row except
three; see anomalies). Total window spend: **$7.60**.

## 2. Per-model breakdown (sorted by spend)

| Model | Req | Prompt tok | Compl tok | Cache-read tok | Total tok | Cache % of prompt | Quota | USD | Share of spend | Avg wall | Providers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6.2-sol | 2,123 | 943,916,788 | 1,139,332 | 22,949,103 | 945,056,120 | 2.43% | 3,491,553 | 6.9831 | 91.88% | 26.0s | 特价渠道保真可测 (`fxpayback`) |
| deepseek-v4.1-flash-1017 | 926 | 188,317,051 | 1,477,508 | 150,513,792 | 189,794,559 | 79.93% | 303,477 | 0.6070 | 7.99% | 62.2s | Guansji API (`stableai`) |
| gemini-4-neon | 13 | 59,879 | 1,682 | 0 | 61,561 | 0.00% | 5,022 | 0.0100 | 0.13% | 9.3s | fate86api (`fate86`) |
| gemini-4-hydrogen | 1 | 7 | 2 | 0 | 9 | 0.00% | 1 | 0.000002 | ~0.00% | 3.0s | fate86api (`fate86`) |
| **Total** | **3,063** | **1,132,293,725** | **2,618,524** | **173,462,895** | **1,134,912,249** | **15.32%** | **3,800,053** | **7.6001** | **100%** | **36.9s** | 3 providers |

Wall time: gpt-6.2-sol p50 22s / p90 36s; deepseek p50 49s / p90 123s; gemini-4-neon
p50 7s / p90 9s. Overall average 36.9s per request.

## 3. Concentration

- Top model by spend: **gpt-6.2-sol, 91.88%** ($6.9831 of $7.6001).
- Top three combined: **100.00%** (3,800,052 of 3,800,053 quota — the only remainder is
  gemini-4-hydrogen's single unit).
- Distinct models: **4**. Distinct providers: **3** — 特价渠道保真可测/`fxpayback`,
  Guansji API/`stableai`, fate86api/`fate86`. Each model is pinned to exactly one provider;
  no model was served by more than one provider in this window.
- Round-off: **gemini-4-hydrogen is a single request** (7 prompt / 2 completion tokens,
  1 quota ≈ $0.000002) — it is a test call, not usage. gemini-4-neon at 13 requests and
  $0.01 (0.13%) is barely above round-off.

## 4. Notable facts

- **Spend leader and request leader are the same model**, but the ratio differs sharply:
  gpt-6.2-sol is 69.3% of requests and 91.9% of spend (avg $0.00329/request) while
  deepseek-v4.1-flash-1017 is 30.2% of requests and 8.0% of spend (avg $0.00066/request,
  five times cheaper per call).
- **Cache use is all on deepseek.** deepseek-v4.1-flash-1017 runs 79.93% of its prompt
  tokens from cache (150.5M of 188.3M). gpt-6.2-sol runs 2.43%, and gemini models have
  `cache_tokens: 0` on every row — their `cache_ratio` field is a *price* ratio
  (cache-read price ÷ input price), not a hit rate, and was not used for anything here.
- **gpt-6.2-sol requests are enormous.** Average prompt is 444,615 tokens, and the largest
  five requests sit near 990k prompt tokens with only ~10k cached (2026-11-23 21:57–22:00Z,
  key `g62-fxpayback-cachecheck`). That context volume, not request count, is what drives
  the bill; every one of those requests lands in the provider's `272k_plus` tier, billed at
  CNY 0.046/M input instead of 0.023/M — 1,440 of 2,123 gpt requests were in the higher tier.
- **A spend spike at the start of the window.** 2026-11-23 15:00 local (partial hour, 170
  requests) and 16:00 local (180 requests) carry 14.6% and 16.5% of the whole window's spend
  — 31.1% in two hours, against 28 hours with any usage. That is the `g62-fxpayback-cachecheck`
  burst of ~990k-token prompts; afterwards hourly spend settles to roughly $0.20–0.55.
- **Non-usage rows: 54 errors** (`type=5`, `quota 0`, zero tokens): 38 on
  deepseek-v4.1-flash-1017 (36 × HTTP 524 `empty_response`, 2 × 500 `incomplete_stream`) and
  16 on gpt-6.2-sol (499, 504, 500, 502, 400 mixes). They burned 11,915s of wall time
  (3.3h, avg 220s/request, max 505s) and cost nothing. Error rate: 54/3,117 = 1.7%.
- **One wall-time outlier:** a single gpt-6.2-sol call at 2026-11-24 23:09:24Z took 900s
  (15 min) and returned 90,172 completion tokens on a 314,695-token prompt — the largest
  completion in the window, 7.9% of all gpt-6.2-sol completion tokens, for $0.0052.
- **Nine usage rows with zero completion tokens**, all deepseek, prompt 119k–962k tokens,
  billed $0.0027–$0.0129 each for input only. Four of them (~950k prompt, 2026-11-25
  18:08–19:58Z) look like prompt-only probes or aborted streams on a large context.

## 5. Anomalies

- **`id` is not unique, at all.** The 3,063 usage rows carry only **976 distinct `id`**
  values; 2,087 rows share an `id` with another row. `request_id` is the better key but is
  not perfectly unique either: 3,117 rows carry 3,112 distinct values, the five collisions
  being the four billed-and-errored requests below plus one request_id recorded as two
  failed attempts 7s apart (2026-11-25 17:46:40Z and 17:46:47Z, both HTTP 500, quota 0).
- **Four requests are both billed and errored.** The same `request_id` appears as a billed
  `type=2` row and a `type=5` error row at the same second: 2 × `invalid_prompt` and
  2 × `incomplete_stream` on gpt-6.2-sol, together 5,005 quota ($0.0100) billed across
  rows that also carry a failure. This is also what makes the unfiltered pull lossy.
- **Three `per_token` rows bill ~211.5 quota (~$0.00042) more than the per-token
  arithmetic** — a constant, not a proportional, excess: 2026-11-25 02:13:32Z,
  02:13:02Z and 02:33:40Z on deepseek (zero completion tokens each). Either a minimum
  charge or an unexposed component; the rest of the `per_token` set matches within 1.5 quota.
- **No row is double-counted.** The usage set reconciles to `usage stats` to the unit, so
  the repeated-looking rows are genuinely separate requests (same key, same model, fresh
  tokens), not duplicates of one billable event.
- No negative quota, no missing `prompt_tokens`/`completion_tokens` in the usage set, no row
  with `cache_tokens > prompt_tokens`, no zero-token usage row.
- `gpt-6.2-sol` is the one model billed by `tiered_expr` (CNY, fixed 6.8 CNY/USD implied by
  the quota), so its price cannot be checked with the per-token formula — the quota field is
  the only reliable cost source for it.

## 6. Reproduce

```bash
cd research/subrouter-usage-48h-evidence
./pull.sh          # re-pulls the window from now-48h and re-runs the aggregation
python3 aggregate.py   # regenerates aggregates.json + the table above from the stored JSON
```
