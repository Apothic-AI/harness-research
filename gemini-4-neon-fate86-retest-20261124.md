# gemini-4-neon on fate86api — second-round retest and the fleet config pin

Date: 2026-11-24, 18:41–18:57 EST (23:41–23:57 UTC). Lane: `fate86-retest` (worker, assistant
space), reporting to `assistant-leader`. Directed by Tom on 2026-11-24 18:41 EST.
Baseline: the 09:16 round (`research/gemini-4-neon-fate86-test.md`, 5/5 calls), treated as given.

Raw evidence: `research/fate86-retest-evidence/` (listing JSON, listing comparison, curl
headers/bodies/streams, usage logs and stats, token record redacted, the retest script).
No key value appears in this report or in any evidence file; the only copy outside
SubRouter's own API is the pinned literal in `/home/bitnom/.pi/agent/models.json` (mode 0600),
which is where step 4 put it, and the temp file used to move it was shredded.

CLI: `subrouterctl` at `/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl`,
invoked read-only from outside `/home/bitnom/Code/yellowstone`; nothing written there, no git
operations.

---

## 1. Live listing vs the 09:16 round

`model list -q gemini-4-neon -o json --cache-ttl 0` → `fate86-retest-evidence/model-list-retest.json`
(10,834 bytes, 5 items, all five providers still present, same listing ids). Slug verified with
`provider show fate86` → `Provider fate86api / Slug fate86 / Id 292 / Status active / Verified no /
Uptime 98.60% / Rating 4.33`. The slug is `fate86`; no other slug was tried.

| Provider (slug) | Listing id | Prices (native) | Cache read / creation | Hit rate | Availability | avg_latency ms | median_ttft ms | Requests | Tokens |
|---|---|---|---|---|---|---|---|---|---|
| fate86api (**fate86**) | 29292 | 1.00 / 5.00 CNY | 0.05 / 0 CNY | 3.57% (was 3.30%) | 82.59% (was 82.56%) | 16007 (was 16725) | 13042 (was 12859) | 110 (was 105) | 1,435,670 (was 1,431,411) |
| OfficeCheaper (cca) | 28352 | 2.34 / 11.70 USD (tier expr) | 0 / 0 | **37.11% (was 51.69%)** | 95.16% (was 95.08%) | 15924 (was 14869) | 17292 (was 11014) | 59 (was 58) | 3,384,334 |
| GETAPI (getapi) | 29300 | 1.98 / 9.90 USD | 0.099 / 0 | unknown (-1) | 100% | 19539 (was 22250) | 15958 (was 19524) | 20 (was 17) | 1,245,982 |
| qingqing | 28593 | 2.70 / 13.50 CNY | 0.135 / 0 | unknown (-1) | 0 | 0 | 0 | 0 | 0 |
| zhuang | 28609 | 2.70 / 13.50 CNY | 0.135 / 0 | unknown (-1) | 0 | 0 | 0 | 0 | 0 |

What moved, and what it means:

- **fate86 pricing and cache fields are byte-identical** to the 09:16 round: 1/5 CNY, cache read
  0.05 CNY/M, cache creation 0 in the listing, `billing_mode: ratio`. The contract has not changed.
- **fate86 counters moved by exactly this lane's round-1 traffic**: +5 requests and +4,259 tokens
  (round 1 sent 4,137 prompt + 122 completion = 4,259). So apart from our own five calls, fate86
  has served **no other traffic** since 09:16 — total_requests 105 → 110 and nothing else. Its
  hit rate (3.30% → 3.57%) is my round-1 calls being added to the denominator, not a new cache
  regime.
- **fate86 latency stats barely moved**: avg 16.7 s → 16.0 s, median TTFT 12.86 s → 13.04 s.
- **OfficeCheaper's measured hit rate fell 51.69% → 37.11%**, and its median TTFT nearly doubled
  (11.0 s → 17.3 s) on one extra request. That weakens the only measured alternative we ranked
  against fate86.
- **GETAPI improved on latency** (avg 22.3 s → 19.5 s, TTFT 19.5 s → 16.0 s), still unknown hit rate.
- **Recent availability windows are empty for all five listings** — 0 requests in the 22:30, 23:00
  and 23:30 UTC buckets. The reported `availability` values are historical averages, not live
  health; the 09:16 "0/7 and 0/1 failures" buckets are now ~5 hours old and gone from the tail.

Programmatic field-by-field diff: `fate86-retest-evidence/listing-comparison.json`.

---

## 2. Key status — reused, not recreated

Key id **497664** (`gemini-4-neon-fate86-test`) was found live and valid, so **no replacement was
created** (budget respected: exactly zero `token create` calls this round).

| Field | Value |
|---|---|
| id | 497664 |
| name | `gemini-4-neon-fate86-test` |
| type | fixed |
| group | `provider:fate86` |
| model_limits | `gemini-4-neon` (limits enabled) |
| status | 1 (enabled) |
| expired_time | -1 (never) |
| quota | unlimited, used_quota 0, billing_source wallet |
| prefix (redacted) | `Rtaqra…` (48 chars) |
| last accessed | 1795529208 = 2026-11-24 09:13 UTC (round 1) |

`token list -o json` prints full key values, so the list was consumed inside a Python process that
emitted only the one redacted record (`token-record-retest.json`) — no listing output is pasted
anywhere, and no full key was written to any evidence file (verified by scanning the whole
`research/` tree for the key string: no hits).

---

## 3. Curl results — 4 calls, 4 × HTTP 200, zero errors

Endpoint `https://usaeast.up.railway.app/v1/chat/completions`, model `gemini-4-neon`,
`--max-time 90`, `max_tokens` ≤ 128. Calls 1–3 reuse round 1's exact prompts so the two rounds are
comparable; call 4 repeats call 3 verbatim six seconds later (second latency sample plus a cache
probe on an identical request inside any plausible TTL).

| # | Probe | HTTP | Wall s | TTFT s | prompt_tok | completion_tok (reasoning) | cached_tok | Quota units | Answer |
|---|---|---|---|---|---|---|---|---|---|
| 1 | short greeting | 200 | 7.291 | 7.291 (non-stream TTFB) | 51 | 213 (204) | 0 | 82 | Exact: `hello from gemini-4-neon.` |
| 2 | coding / empty-list bug | 200 | 7.372 | 7.372 (non-stream) | 113 | 431 (375) | 0 | 167 | Correct: adds `if not xs: return None`, returns max |
| 3 | streaming TTFT probe | 200 | 8.472 | **8.140 (true TTFT)** | 48 | 236 (222) | 0 | 90 | Correct: `1, 2, 3, 4, 5` |
| 4 | same request again (repeat) | 200 | 5.731 | **5.509 (true TTFT)** | 48 | 187 (173) | 0 | 72 | Correct: `1, 2, 3, 4, 5` |

Latency: **mean 7.22 s, median 7.33 s, min 5.73 s, max 8.47 s**; streaming TTFT 8.14 s and 5.51 s.
Success rate **4/4**, curl exit 0 on every call, no non-2xx, no truncation, `finish_reason: stop`.
**Errors: none** — nothing to quote verbatim.

### Billing reconciliation

`usage logs --key-name gemini-4-neon-fate86-test` returned exactly 4 rows for these calls
(`usage-logs-retest.json`), and `usage stats` returned `{"quota": 411, "token": 1327}` = 260 prompt
+ 1,067 completion. Reconciled against fate86's contract as recorded in the billing rows
(input 1 CNY/M = $0.14705882/M, output 5 CNY/M = $0.7352941/M, 500,000 units/USD):

| Log id | Call | prompt × in + completion × out | Computed | Recorded |
|---|---|---|---|---|
| 84 | 1 | 51 × 0.14706/M + 213 × 0.73529/M | $0.00016412 → 82.1 u | 82 |
| 140 | 2 | 113 × 0.14706/M + 431 × 0.73529/M | $0.00033353 → 166.8 u | 167 |
| 195 | 3 | 48 × 0.14706/M + 236 × 0.73529/M | $0.00018059 → 90.3 u | 90 |
| 226 | 4 | 48 × 0.14706/M + 187 × 0.73529/M | $0.00014456 → 72.3 u | 72 |
| **Total** | | | **$0.000822** | **411 u** |

Every row matches the contract to within rounding. So billing is price-visible and correct; the
cost is read from records, not estimated.

### What changed against the 09:16 round — the important finding

Identical prompts, compared:

| Prompt | prompt_tok 09:16 → now | completion_tok | reasoning_tok | Visible answer | Charge |
|---|---|---|---|---|---|
| greeting | 19 → **51** | 9 → **213** | 0 → **204** | identical (9 words) | 5 → **82 u (16.4×)** |
| coding | 80 → **113** | 51 → **431** | 0 → **375** | equivalent fix | 25 → **167 u** |
| stream probe | 15 → **48** | 13 → **236** | 0 → **222** | identical | 6 → **90 u** |

Two systematic shifts, both visible in the response `usage` object:

1. **A ~33-token prefix is now counted in `prompt_tokens` on every request** (+32, +33, +33 on
   three different prompt sizes). Round 1's identical strings counted 19/80/15; the same strings
   now count 51/113/48. Something upstream (a provider-side system preamble or a different
   tokenizer/backend) now bills about 33 extra input tokens per call. `cached_tokens` stays 0, so
   it is not being served from cache.
2. **Reasoning tokens are now produced and billed at output price**: `completion_tokens_details
   .reasoning_tokens` went from 0/0/0 to 204/375/222, making `completion_tokens` roughly 22× the
   visible answer. That, not a price change, is what turned a 5-unit greeting into an 82-unit one.

### Cache behaviour

- Call 4 repeated call 3's request body verbatim 6 s later. `prompt_tokens_details.cached_tokens`
  was **0** again, exactly as in round 1's 2,012-token-prefix probe. No cache hit.
- Billing rows now report `cache_tokens: null` rather than `0` — nothing cached either way.
- The listing still advertises `cache_creation_price: 0` while the billing contract charges cache
  creation at full input price. Untested here because nothing was cached; the risk from round 1
  stands for cache-heavy workloads.

---

## 4. The config pin — `/home/bitnom/.pi/agent/models.json`

### Backup and hashes

```
cp -p models.json models.json.bak-20261124-retest
original  sha256 e523d4975149f7cf586379d559d899e11ce24eba476519558f0fbf762df3d2ac  (77,915 B, 0600)
pinned    sha256 735eb94691602a2200cb6742f1832cb3b1776361d889fe49dd8658a9e418c7cc  (78,883 B, 0600)
```
`~/.pi` is not a git repository (git reports "not a repository" at the mount boundary), so the
backup file is the rollback and nothing is tracked.

### What the file's structure actually is

- `subrouter-gemini` holds **one provider-level credential**, by indirection:
  `"apiKey": "!cat /home/bitnom/.pi/agent/secrets/subrouter-gemini"`. That secret is an `sk-` relay
  key (51 chars) — **not** one of the SubRouter tokens in `token list` (I matched every secret in
  `tokens/` against the token table by sha256; the relay keys do not match any token). It routes
  through the account's normal smart routing.
- The provider lists **two models**: `gemini-4-neon` and `gemini-4-hydrogen`. Both are in the
  fleet's `enabledModels` scope via the glob `subrouter-gemini/*` in
  `/home/bitnom/.pi/agent/settings.json`, so hydrogen is a live, selectable fleet model.
- The schema (`dist/core/model-config.js`) allows `apiKey` **only at provider level**. Model
  entries accept `id/name/api/baseUrl/baseUrl/reasoning/input/cost/cache/contextWindow/maxTokens/
  samplingParams/headers/compat` — no credential field, and `modelOverrides` has none either.
  Model-level `headers` are merged *under* the provider's resolved `Authorization: Bearer
  <apiKey>`, so smuggling a second key through a header is not a supported path.

### The conflict, and the structure chosen

A fixed token with `model_limits: gemini-4-neon` cannot serve `gemini-4-hydrogen`. Pointing
`subrouter-gemini`'s `apiKey` at that token would therefore break a model that is **enabled
fleet-wide** — a fleet-wide regression traded for one cheap route. So I did not touch
`subrouter-gemini`. The least-breaking structure the schema supports is an additional provider
entry alongside it, carrying the fixed key and only the one model it may serve:

**Added provider `subrouter-gemini-fate86`** — same `baseUrl` (`https://usaeast.up.railway.app/v1`),
same `api` (`openai-completions`), same `compat`, `apiKey` = the fixed token, `models` = the single
`gemini-4-neon` entry with the existing metadata. 37 lines added, 0 removed, 0 modified.

```diff
--- models.json.bak-20261124-retest
+++ models.json
@@ -1368,6 +1368,43 @@
         }
       ]
     },
+    "subrouter-gemini-fate86": {
+      "compat": {
+        "sendSessionAffinityHeaders": true,
+        "supportsReasoningEffort": true
+      },
+      "baseUrl": "https://usaeast.up.railway.app/v1",
+      "api": "openai-completions",
+      "apiKey": "Rtaqra<REDACTED-42more-chars>",
+      "models": [
+        {
+          "id": "gemini-4-neon",
+          "name": "Gemini 4 Neon",
+          "reasoning": true,
+          "thinkingLevelMap": {
+            "off": null, "minimal": null, "low": "low",
+            "medium": "medium", "high": "high", "xhigh": null, "max": null
+          },
+          "input": ["text", "image"],
+          "contextWindow": 1048576,
+          "maxTokens": 65536,
+          "cost": { "input": 3, "output": 15, "cacheRead": 0.15, "cacheWrite": 0 }
+        }
+      ]
+    },
     "openrouter": {
```
(the diff was produced as text, with `thinkingLevelMap`/`input`/`cost` shown compacted here for
readability — the file keeps the original multi-line formatting, and the write was validated by
confirming the file re-serialises **byte-identically** before any change was made, so nothing but
this block moved.)

Mechanics: read → parse with ordered dicts → confirm round-trip == original bytes → insert the
block after `subrouter-gemini` → write → re-parse. Verified after the write: `json.load` succeeds,
17 providers, `subrouter-gemini-fate86.models == ["gemini-4-neon"]`,
`subrouter-gemini.models == ["gemini-4-neon","gemini-4-hydrogen"]`, and
`subrouter-gemini.apiKey` is still the untouched `!cat …/secrets/subrouter-gemini`.

### Trade-off, stated plainly

- **Nothing was broken.** `subrouter-gemini/gemini-4-neon` and `subrouter-gemini/gemini-4-hydrogen`
  keep their relay key and their smart routing; the only change is one added provider block.
- **The pin is a distinct route, not a replacement.** The pinned path is
  `subrouter-gemini-fate86/gemini-4-neon`. Selecting `subrouter-gemini/gemini-4-neon` still goes
  through the account relay key and may land on any healthy provider — it is *not* the fate86
  fixed token. If Tom wants the pinned route to be what `subrouter-gemini` itself means for neon,
  that requires either extending token 497664's `model_limits` to include `gemini-4-hydrogen`
  (accepting fate86-only routing for hydrogen, at 82.6% availability) or retiring hydrogen from
  that provider. Both are fleet decisions above this lane's brief.
- **Picker visibility**: `settings.json` `enabledModels` contains `subrouter-gemini/*`, which does
  not match `subrouter-gemini-fate86/*`. The new provider is therefore reachable with
  `--model` / `--list-models` (verified) but is **not in the fleet's Ctrl+P model scope** until a
  one-line glob `subrouter-gemini-fate86/*` is added to `enabledModels`. I did not edit
  `settings.json` — the brief allows exactly one config file outside the assistant space.
- **Key at rest**: because a new `secrets/` file was out of bounds, the token is a literal in
  `models.json` (mode 0600, untracked). If the operator prefers the file's existing pattern,
  moving it to `secrets/subrouter-gemini-fate86` and rewriting the line as
  `"apiKey": "!cat /home/bitnom/.pi/agent/secrets/subrouter-gemini-fate86"` is a mechanical swap.
  The temp file that carried the key from `subrouterctl` to the config was shredded.

### Rollback

```bash
# full revert (removes the added provider entirely)
cp -p /home/bitnom/.pi/agent/models.json.bak-20261124-retest /home/bitnom/.pi/agent/models.json
# expected sha256 after rollback: e523d4975149f7cf586379d559d899e11ce24eba476519558f0fbf762df3d2ac
```

**Updated 2026-11-24 19:12 — do not roll back to `models.json.bak-20261124-retest` as a way to undo the credential change.** That backup predates the post-review fix described in §7 and stores the token inline. Its only correct use is a full revert that removes the provider altogether. To undo *only* the credential-location change, use `models.json.bak-inline-fix-20261125T0008Z`, which is the pre-fix snapshot and therefore also contains an inline token — that is why it exists and why it should not be restored without understanding that.
No restart needed: `/model` reloads `models.json`, and the rollback leaves the running fleet
unaffected (it removes only an additive provider entry).

### Regression check — one pre-existing model, exercised live

1. **File evidence**: 0 deleted and 0 modified lines (diff counts: 37 `>`, 0 `<`), and
   `subrouter-gemini`'s credential path is byte-identical, so hydrogen's auth cannot have changed.
2. **Harness evidence**: `pi --list-models` lists all three entries —
   `subrouter-gemini gemini-4-hydrogen`, `subrouter-gemini gemini-4-neon`,
   `subrouter-gemini-fate86 gemini-4-neon` — so the file parses through Pi's own loader.
3. **Live call**: `POST` with `gemini-4-hydrogen` and the existing relay key (the key now configured
   for `subrouter-gemini`) → **HTTP 200**, `hydrogen ok`, 7 prompt / 2 completion tokens,
   `cached_tokens: 0`, TTFB 4.376 s (`06-hydrogen-regression.*`). No 401/403, no model-limit
   error. Hydrogen was working before and is working after.

---

## 5. Pi tests through the pinned provider

Scratch dir `/tmp/pi-fate86-retest`, `pi -p --no-session --model subrouter-gemini-fate86/gemini-4-neon`,
three runs (the whole `pi` budget). Default thinking level `medium` (fleet setting), same as any
fleet lane would get.

| Run | Prompt | Exit | Model recognised | Output | Tokens (from billing) |
|---|---|---|---|---|---|
| 1 | "Reply with exactly: hello from pi via fate86" | 0 | yes | `hello from pi via fate86` | 1 call, ~13.8k prompt / 45 completion |
| 2 | max-of-list function, code only | 0 | yes | correct `def max_or_none(xs): return max(xs) if xs else None` | 1 call, 14.1k / 36 |
| 3 | "read notes.txt with the read tool, reply with its contents" | 0 | yes | `alpha` `beta` — the tool ran | 2 calls (tool round trip), ~27.6k / 182 |

- **Model recognised**: yes, no unknown-model or auth error; the only stderr line on every run was
  a pre-existing unrelated warning: `Warning: No models match pattern "openrouter/xiaomi/mimo-v2.5-pro"`.
- **The pin authenticated**: `usage logs` for key 497664 shows the four API calls at the runs'
  timestamps (logs 970, 133, 305, 362), each ~13.8k prompt tokens billed at fate86's contract. That
  is end-to-end proof the requests went out on the fixed fate86 token, not the relay key.
- **Cost visible in pi**: none. `pi -p` prints no usage/cost line, so the numbers above come from
  SubRouter billing, not from pi. pi's own cost display, where it appears, is driven by the copied
  `cost` block (3/15 USD/M — official Gemini prices), which overstates fate86's real
  $0.147/$0.735 per M. Pre-existing inaccuracy, now inherited by the new entry.
- **Total pi spend**: 4,261 quota units ≈ **$0.0085** (13.8k prompt tokens per run is the harness
  system prompt, and it dominates the charge — reasoning tokens are a side dish at this size).
- **No side effects**: `settings.json` sha256 identical before and after (6e3e2f56…89a3);
  `models.json` hash unchanged after the runs.

---

## 6. Recommendation — **use**, with a reasoning-token caveat

**Use** fate86 for `gemini-4-neon`, on the pinned route `subrouter-gemini-fate86/gemini-4-neon`
(or by selecting fate86 through `subrouterctl`). Evidence:

- 4/4 HTTP 200, zero retries, zero errors, all four answers correct including the streaming and
  repeated-cache probes; round 1 was also 5/5. Nine calls across two rounds, no failure.
- Cheapest settled listing on both sides: input $0.14245/M effective (3.57% hit rate), output
  $0.73529/M. OfficeCheaper's measured hit rate dropped to 37.11%, which *widens* fate86's lead on
  effective input cost; GETAPI, qingqing and zhuang still cannot be ranked (hit rate unknown, and
  qingqing/zhuang have zero requests).
- Billing is per-call visible and arithmetically reconciles with the contract; this round's four
  calls cost $0.000822, and the pin was proven to carry traffic by the pi runs' billing rows.
- Streaming TTFT 5.5–8.1 s is still better than the listed median TTFT of 13.0 s.

Caveats that a consumer of this must budget for:

- **Reasoning tokens are now billed on every call** (204/375/222 in three calls, 0 in round 1 at
  09:16), at output price. For short prompts that is a 16× cost increase against the first round:
  a greeting now costs 82 quota units instead of 5. Per-token pricing did not change; the shape of
  the bill did.
- **A ~33-token prompt prefix is now counted on every request**, plus zero cache hits even on an
  identical request 6 s later. fate86 does not reward repetition today.
- **Availability is 82.6%** and the recent 30-minute buckets are empty (no traffic at all), so
  there is no fresh health signal — only history. One 35 s tail was seen in round 1; this round's
  worst was 8.5 s.
- The pin routes through a provider with no cross-provider failover (fixed keys do not fail over).

**What would change my mind**: two or more failures in a five-call sample; TTFT consistently above
15 s; availability dropping below ~70%; or a task-level cost comparison showing that
reasoning-token overhead makes per-task cost higher than OfficeCheaper even at its 37% hit rate —
that needs a same-task benchmark, not a per-token ranking. **Retest** before trusting prompt-cache
savings on this provider.

---

## 7. Post-review correction (overlord, 2026-11-24 19:12)

The token this report describes as an inline literal in `models.json` is no longer inline. Overlord found the defect while verifying the change and fixed it: the value now lives at `/home/bitnom/.pi/agent/secrets/subrouter-gemini-fate86` (mode 0600, 48 bytes) and the provider reads it through `"apiKey": "!cat /home/bitnom/.pi/agent/secrets/subrouter-gemini-fate86"`, which is the pattern the other 16 providers already used.

The reason it mattered, and the reason it was easy to miss: `~/.pi/agent/models.json` has a **tracked mirror** at `home/.pi/agent/models.json` in the yellowstone repository, and that mirror currently holds eight providers with zero inline credentials. Had the mirror been refreshed while this block still carried a literal token, a live SubRouter key would have entered git history. The file's invariant — no inline credentials, always `!cat` indirection through `secrets/` — was uniform across every provider until this write broke it.

State after the fix, verified by re-reading the file rather than by report: sha256 `434cdfdd2e44…`, 78,894 bytes, 17 providers, **zero** inline credentials, `subrouter-gemini-fate86.apiKey` is the `!cat` form, the secrets file exists at mode 0600 with 48 bytes, and the pre-fix snapshot is preserved as `models.json.bak-inline-fix-20261125T0008Z`. The provider still resolves and lists.

Lesson carried into future briefs: any write to `models.json` must name the credential indirection explicitly, because the mirror makes an inline secret a git-history event rather than a local one.

## Evidence index

```
research/fate86-retest-evidence/
  model-list-retest.json            # model list -q gemini-4-neon -o json --cache-ttl 0 (live)
  listing-comparison.json           # field-by-field diff vs fate86-evidence/model-list.json
  token-record-retest.json          # key 497664 record, key field replaced by 6-char prefix
  run_retest.py                     # the 4-call curl harness (reads key from a 0600 temp file)
  summary-retest.json               # per-call timing/usage/content
  01-greeting.{headers,body}.txt
  02-coding.{headers,body}.txt
  03-stream-ttft.{headers,body}.txt
  04-stream-repeat.{headers,body}.txt
  06-hydrogen-regression.{headers,body,payload,curlerr}.txt/json
  usage-logs-retest.json            # 4 billing rows for the curl calls
  usage-stats-retest.json           # {"quota":411,"token":1327}
  usage-logs-after-pi.json          # 4 more rows = the three pi runs (tool run = 2 calls)
  usage-stats-after-pi.json         # {"quota":4672,"token":57302} for the 20 min window
```

Budgets used: 5 curl calls of 6 (4 probes + 1 hydrogen regression), 3 pi runs of 3, one config
file edited, no `token create` (key reused). No writes in `/home/bitnom/Code/yellowstone`, no git
operations anywhere, no lane reloaded or prompted.