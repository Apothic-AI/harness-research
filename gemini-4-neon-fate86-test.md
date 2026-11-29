# gemini-4-neon on fate86api — live test and effective-cost ranking of all five listings

Date: 2026-11-24. Lane: `fate86-test` (worker, assistant space). Scope: curl-only test of
`gemini-4-neon` through provider **fate86** (`fate86api`, provider_id 292), plus an
effective-cost ranking of the five providers that list this model on SubRouter. No pi, no
deployment, no provider switching, no writes to `/home/bitnom/Code/yellowstone`.

Raw evidence: `research/fate86-evidence/` (curl headers and bodies, `model list` JSON, usage
logs, token record, price-sheet extract).

---

## 1. What was tested

| Item | Value |
|---|---|
| Provider | fate86 — display name `fate86api`, provider_id 292, slug `fate86`, status active, verified **no**, uptime 98.56% |
| Model | `gemini-4-neon` (listing id 29292), `billing_mode` ratio, context_length 0 in the listing |
| Endpoint used | `https://usaeast.up.railway.app/v1/chat/completions` (responses served by `railway-hikari` behind Cloudflare) |
| Key | id **497664**, name **gemini-4-neon-fate86-test**, type fixed, group `provider:fate86`, `model_limits: gemini-4-neon`, unlimited quota, billing_source `wallet` |
| Key prefix (redacted) | `Rtaqra…` (48-char key; the full value was only ever used in the `Authorization` header and is not written anywhere) |

CLI version: `subrouterctl version 4c6902800` (binary at
`/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl`, not in PATH).

Exact commands:

```bash
SR=/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl

# live model data, cache off
$SR model list -q gemini-4-neon -o json --cache-ttl 0

# provider slug verification before creating anything
$SR provider list
$SR provider show fate86

# one fixed key, one provider, one model
$SR token create --type fixed --name "gemini-4-neon-fate86-test" \
    --provider fate86 --models gemini-4-neon -o json -y

# five curl calls, 90 s cap each, max_tokens <= 128
curl -sS --max-time 90 -D <headers> -o <body> -w '<timing json>' \
  -H "Content-Type: application/json" -H "Authorization: Bearer $KEY" \
  -X POST --data @<payload.json> https://usaeast.up.railway.app/v1/chat/completions

# billing evidence (read-only)
$SR usage logs --key-name gemini-4-neon-fate86-test --from 24h --cache-ttl 0 --limit 20 -o json
$SR usage stats --key-name gemini-4-neon-fate86-test --from 24h --cache-ttl 0 -o json
$SR token list -o json --cache-ttl 0
```

`provider show fate86` resolved to `Provider fate86api / Slug fate86 / Id 292`, so the slug
guessed from the display name was correct and no other slug was tried.

---

## 2. Per-call results

Five requests total, the full budget. Calls 1–4 are non-streaming, so their curl
`time_starttransfer` is the first byte of a complete response and equals total latency — it is
**not** a TTFT. Call 5 streamed, so its `time_starttransfer` is a true time-to-first-token, and
the platform's own `frt` for that call (4609 ms) corroborates it.

| # | Probe | HTTP | Wall s | TTFB s | Prompt tok | Completion tok | Cached tok (`prompt_tokens_details.cached_tokens`) | Billed quota units | Platform `frt` ms | Answer sanity |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | short greeting | 200 | 6.93 | 6.93 (non-stream) | 19 | 9 | 0 | 5 | n/a (-1000) | Exact requested sentence: `hello from gemini-4-neon.` |
| 2 | coding / bug fix | 200 | 6.58 | 6.58 (non-stream) | 80 | 51 | 0 | 25 | n/a (-1000) | Correct: added `if not xs: return None` guard, kept `max_of` correct |
| 3 | cache probe A (2,012-token identical prefix) | 200 | 35.39 | 35.39 (non-stream) | 2012 | 22 | **0** | 156 | n/a (-1000) | Correct: codename `KESTREL-9` from the supplied passage |
| 4 | cache probe B (same prefix, different question) | 200 | 5.08 | 5.08 (non-stream) | 2011 | 27 | **0** | 158 | n/a (-1000) | Correct: retention `twenty-six months` from the supplied passage |
| 5 | streaming TTFT probe | 200 | 5.54 | **5.33 (true TTFT)** | 15 | 13 | 0 | 6 | 4609 | Correct: `1, 2, 3, 4, 5` |

Latency: **mean 11.90 s, median 6.58 s, min 5.08 s, max 35.39 s**. The listed provider stats at
test time were `avg_latency` 16,725 ms and `median_ttft` 12,859 ms; our streaming TTFT (5.33 s)
was better than the listed median, while call 3 (35.4 s) was the one tail outlier.

Success rate: **5/5 = 100%**, zero retries, all curl exits 0.

Errors: **none**. No non-2xx status, no timeout, no error body, no truncation flag.

Cache finding: calls 3 and 4 carried an identical 2,012-token prefix and differed only in the
final question. Both responses report `cached_tokens: 0`, and both billing rows report
`cache_tokens: 0` with `cache_ratio: 0.05` unused. **No cache hit was served.** The 35.4 s vs
5.1 s gap between them is latency variance, not caching — the usage records agree that nothing
was cached. A cache write is charged at full input price under the live contract (see §3), so
fate86's effective cost for repeated prompts is not currently lower in practice.

---

## 3. Billing evidence

Billing **is** visible per request, and it reconciles with the published contract.

`usage logs` returned exactly five rows (one per call), with `token_name:
gemini-4-neon-fate86-test`, `token_id: 497664`, `group: provider:fate86`:

| Log id | Call | quota | USD at default 500000 units/USD | prompt | completion | cache_tokens | use_time s |
|---|---|---|---|---|---|---|---|
| 676 | 1 | 5 | $0.000010 | 19 | 9 | 0 | 6 |
| 712 | 2 | 25 | $0.000050 | 80 | 51 | 0 | 6 |
| 937 | 3 | 156 | $0.000312 | 2012 | 22 | 0 | 35 |
| 972 | 4 | 158 | $0.000316 | 2011 | 27 | 0 | 4 |
| 1007 | 5 | 6 | $0.000012 | 15 | 13 | 0 | 5 |
| **Total** | | **350** | **$0.000700** | 4137 | 122 | 0 | |

`usage stats` agrees: `{ "quota": 350, "token": 4259 }` (4137 prompt + 122 completion).

The arithmetic checks out against the contract recorded in each row: provider input price
$0.14705882/M (1 CNY/M), output $0.7352941/M (5 CNY/M). Call 3:
`2012 × 0.14705882e-6 + 22 × 0.7352941e-6 = $0.0003123 → 156 units`. Call 4:
`2011 × 0.14705882e-6 + 27 × 0.7352941e-6 = $0.0003159 → 158 units`. So the cost is read from
billing records, not estimated.

Two billing caveats, stated plainly:

- The token record's own `used_quota` reads **0** because the key is unlimited and
  `billing_source` is `wallet`. Token-level quota is not the billing view here; `usage logs` is.
- Cache read is priced at `provider_cache_read_price` $0.00735294/M (0.05 CNY/M), but
  `provider_cache_creation_price` is **$0.14705882/M (1 CNY/M — full input price)** in the live
  billing contract, while the `model list` JSON reports `cache_creation_price: 0`. Nothing was
  charged for cache writes in this test because no cache was created, but a cache-heavy workload
  would pay the full-input write price on fate86 per the billing record.

---

## 4. Effective cost — all five listings

Inputs: `model list -q gemini-4-neon -o json --cache-ttl 0` on 2026-11-24 (cache disabled).
OfficeCheaper's tier price is not in that JSON (`billing_mode: tiered_expr`, input/output 0), so it
was taken from the public price sheet (`subrouterctl model pricing`), entry
`provider:cca / gemini-4-neon`:

```
billing_expr: tier("context_1", c * 11.7 + cr * 0.117 + p * 2.34)
input_price 2.34 USD/M, output_price 11.7 USD/M, cache read 0.117 USD/M, context 1,048,576
```

Formula used:

```
effective_input = (1 - hit_rate) × input_price + hit_rate × cache_read_price + cache_write_amortised
```

**Assumptions, explicit:**

- `cache_write_amortised = 0` in the table: every listing reports `cache_creation_price: 0`.
  The live fate86 billing contract and the GETAPI price-sheet entry both show cache creation at
  full input price, so this term is a real omission whose size depends on reuse count — which
  this test did not measure (no cache was created in five calls).
- CNY→USD at **6.8 CNY/USD**, taken from the platform itself, not an outside quote: the price
  sheet and billing records convert 1 CNY/M to $0.14705882/M and 5 CNY/M to $0.7352941/M.
- Hit rates are the listings' `cache_hit_rate` values; `-1` means unknown and is treated as
  unknown, not zero.

| Provider | Slug | CCY | Input /M | Output /M | Cache read /M | Cache write /M (listed) | Hit rate | Effective input /M (native) | Effective input /M (USD) |
|---|---|---|---|---|---|---|---|---|---|
| fate86api | fate86 | CNY | 1.00 | 5.00 | 0.05 | 0 | **3.30%** | **0.9686 CNY** | **$0.14245** |
| OfficeCheaper | cca | USD | 2.34 (tier expr) | 11.70 (tier expr) | 0.117 (tier expr) | 0 | **51.69%** | $1.19104 | $1.19104 |
| GETAPI | getapi | USD | 1.98 | 9.90 | 0.099 | 0 (sheet: 1.98) | **unknown (-1)** | [0.099 … 1.98] | [0.099 … 1.98] |
| qingqing | qingqing | CNY | 2.70 | 13.50 | 0.135 | 0 | **unknown (-1)** | [0.135 … 2.70] CNY | [$0.01985 … $0.39706] |
| zhuang | zhuang | CNY | 2.70 | 13.50 | 0.135 | 0 | **unknown (-1)** | [0.135 … 2.70] CNY | [$0.01985 … $0.39706] |

Worked numbers:

- **fate86**: `(1 − 0.0330) × 1 + 0.0330 × 0.05 = 0.96700 + 0.00165 = 0.96865 CNY/M` →
  $0.14245/M. This matches the supplied ground truth of ≈0.97 CNY.
- **OfficeCheaper**: `(1 − 0.51685) × 2.34 + 0.51685 × 0.117 = 1.13056 + 0.06047 = $1.19104/M`.
  (JSON hit rate is 51.69%; the supplied 50.8% is consistent.)
- **GETAPI / qingqing / zhuang**: hit rate unknown, so effective input can only be bounded —
  at 0% hits it equals the input price, at 100% hits it equals the cache-read price. The bounds
  are wide enough to straddle the two settled providers.

Ranking by effective input cost, with the unsettled part named:

1. **fate86api — $0.14245/M** (settled; hit rate 3.30%)
2. **OfficeCheaper — $1.19104/M** (settled; hit rate 51.69%)
3. **Cannot settle:** GETAPI ($0.099–$1.98/M), qingqing and zhuang ($0.01985–$0.39706/M).
   qingqing and zhuang have `total_requests: 0`, `total_tokens: 0`, availability 0 and hit
   rate -1 — there is no traffic evidence at all. Their floor beats fate86 only if they hit
   near 100% cache, which nothing observed supports.

Output price, for completeness (every provider prices output at 5× its input):
fate86 **$0.73529/M** < qingqing/zhuang $1.98529/M < GETAPI $9.90/M < OfficeCheaper $11.70/M.
fate86 is cheapest on both sides, so its total-cost advantage does not rest on the input mix.

Sensitivity, labelled hypothetical: if every provider hit cache at OfficeCheaper's observed
51.69%, the order would be fate86 $0.0749/M < qingqing/zhuang $0.2021/M < GETAPI $1.0078/M <
OfficeCheaper $1.1910/M. This is not evidence about those three providers — it only shows that
"unknown hit rate" must not be read as "expensive". The ranking cannot be settled for them
without traffic data.

---

## 5. Recommendation

**Use** fate86 for this model on cheap, non-cached traffic. **Retest** before relying on prompt
caching or on a low latency tail.

Evidence for use:

- 5/5 HTTP 200, zero retries, all answers correct (exact greeting, correct empty-list fix, both
  passage questions answered right).
- Billing visible per call and arithmetically consistent with the published contract; five calls
  cost 350 quota units ≈ **$0.0007**.
- Effective input **$0.14245/M**, 8.4× cheaper than the only other provider with a measured hit
  rate (OfficeCheaper $1.19104/M), and cheapest output too ($0.73529/M).
- Streaming TTFT **5.33 s** (platform `frt` 4609 ms), better than the listed median TTFT of
  12.86 s.

Evidence for caution (all attached to the recommendation):

- Listed availability is **82.56%**, and the most recent 30-minute buckets before the test read
  0/7 and 0/1 successes. Our 5/5 sample is small and was taken after those failures.
- One call took **35.39 s**, 5.4× the median. If a 35 s tail is unacceptable, budget for a
  timeout or a retry policy.
- No cache hit was served on an identical 2,012-token prefix (`cached_tokens: 0` twice,
  `cache_tokens: 0` twice), and cache writes are billed at full input price on this provider.
  Do not count on cache savings.
- Next-best by effective cost is **OfficeCheaper ($1.19104/M)**, whose measured 51.69% hit rate
  makes it relatively better for cache-heavy traffic; GETAPI, qingqing and zhuang cannot be
  ranked because their hit rate is unknown.

Side observation, unrelated to the provider decision: `subrouterctl token list -o json` prints
full API keys by default (masking applies only to the table format). Keys belonging to earlier
tests (`zhuang-neon-fixed`, `qingqing-neon-fixed`) were visible in that output. No key value is
reproduced in this report.

---

## Evidence files

```
research/fate86-evidence/
  model-list.json                 # model list -q gemini-4-neon -o json --cache-ttl 0
  pricing-sheet-gemini-4-neon.txt # public price sheet extract incl. OfficeCheaper tier expr
  token-record.json               # key id/name/prefix, key value redacted
  usage-logs.json                 # 5 billing rows fetched after the calls
  summary.json                    # per-call timing/usage/content programmatic summary
  01-greeting.{headers,body}.txt
  02-coding.{headers,body}.txt
  03-cache-a.{headers,body}.txt
  04-cache-b.{headers,body}.txt
  05-stream-ttft.{headers,body}.txt
  run_test.py                     # the script that created the key and ran the five calls
```
