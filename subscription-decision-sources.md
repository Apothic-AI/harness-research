# Subscription-decision sources — Pawel Huryn (The Product Compass)

**Recorded:** 2026-11-24. **For:** the Gemini-vs-Claude subscription decision work (see
`/home/bitnom/Documents/Assistant/subscription-fit-analysis.md`). These are the multiplier sources; the decision memo predates
them by twelve days and should be read with them alongside.

## The two links

| Source | URL | What it is |
|---|---|---|
| Product Compass post | https://productcompass.pm/p/ai-subscription-api-value | No paywall. Title as served: "Claude Max vs ChatGPT Pro vs SuperGrok: Real API Value (2026)". Carries the method write-up and the charts. |
| Raw data repo | https://github.com/phuryn/experiments/tree/main/subscription-multipliers | The **October 2026** dataset and the reproducible method: 7 experiment folders, `README.md`, `analyze.py`, `extract_logs.py`, `subscription-multipliers.png`. |

The author is Pawel Huryn (PawelHuryn, The Product Compass) — the "Pavel" referred to in the
Gemini 4 Neon video transcribed at `youtube-n-LwSQq3xYE-transcript.txt`.

## Provenance, stated because it is easy to get wrong

The repo is the **October dataset and method**. It is **not** the source of any Google figure: its
table has no Google row, no AI Ultra, no Gemini 4 Neon. Verified directly, 2026-11-24:

```
01-supergrok  02-claude-max  03-codex  04-muse-code  05-claude-pro
06-supergrok-lite  07-supergrok-no-x
README.md  analyze.py  extract_logs.py  subscription-multipliers.png
```

The Google number circulates from a different artefact. Attribute it accordingly:

- **Google AI Ultra 25.8× on Gemini 4 Neon** — from Huryn's **Nov 20 X post** and the **v1 2026-11
  chart**, *not* from this repo. Not verified by this space: the post's served text carries no
  "Neon", "AI Ultra", "25.8" or "46.4", so the Google row lives in the chart image and the X post,
  and must be cited as such.
- **Claude Max 46.4× on Opus 5.5** — the Nov 19–20, 2026 measurement, also from the X post / v1
  chart. The repo and the post text both print **45.3×** for Claude Max 20x on Opus 5.5, measured
  Oct 1–3. Treat these as two runs, not a contradiction, and never mix the numbers from the two.

## The repo table as printed (measured Oct 1–3, 2026)

Italic multipliers are the author's own *derived* rows, not measurements.

| Subscription · model | Price/mo | Multiplier | Uncertainty | Notes |
|---|---|---|---|---|
| Muse Code Power Usage · Spark 1.3 contributor · Muse Code CLI | $50 | *137×* | ± 39 | derived, vs standard API price |
| Muse Code High Usage · Spark 1.3 contributor · Muse Code CLI | $15 | 114× | ± 33 | |
| SuperGrok + X Premium+ · Grok 4.7 · Grok Build CLI | $70 | 80× | ± 4 | X account linked; 186× against the SuperGrok price alone |
| Claude Max 20x · Opus 5.5 · Claude Code | $200 | **45.3×** | ± 1.0 | repo's Claude Max figure |
| Claude Pro · Opus 5.5 · Claude Code | $20 | 42.0× | ± 4.5 | two runs, peak and off-peak |
| SuperGrok · Grok 4.7 · Grok Build CLI | $30 | 18.0× | ± 0.3 | no X account linked |
| SuperGrok Lite · Grok 4.7 · Grok Build CLI | $10 | 15.7× | ± 0.8 | |
| Muse Code Power Usage · Spark 1.3 standard · Muse Code CLI | $50 | *11.1×* | ± 0.5 | derived |
| ChatGPT $100 plan · GPT-6.1 Sol · Codex CLI | $100 | 10.25× | ± 0.3 | |
| ChatGPT $200 plan · GPT-6.1 Sol · Codex CLI | $200 | *10.25×* | ± 0.3 | derived |
| Muse Code High Usage · Spark 1.3 standard · Muse Code CLI | $15 | 9.3× | ± 0.4 | |
| Muse Code High Usage · Spark 1.3 contributor · Muse Code CLI | $15 | 5.8× | ± 1.3 | vs its own API price |

Method, per the author: deliberately burn a slice of each plan's weekly allowance, log every model
call, price those calls at the vendor's **public API list price**; the multiplier is what a full
month of the allowance would cost on the API divided by the subscription price. Each plan was
measured on its own with other usage paused; Claude Pro, SuperGrok Lite and the no-X SuperGrok ran
on fresh accounts. Uncertainty brackets the run average, widened where individual percentage points
differed.

## What this means for the decision, and what it does not

Useful: these are measured English-language multipliers from an independent third party, so they
give a second opinion on the daily-rate question the memo answers from local billing.

Not yet usable as-is for the memo's conclusion:

- The **Gemini side has no measured multiplier here at all** — the 25.8× is an X-post figure from a
  different week. Any Gemini-vs-Claude comparison that leans on 25.8× against 45.3×/46.4× is
  comparing one chart-run to another chart-run, and the two were not measured in the same window or
  on the same workload.
- Broadly, every paid plan carries a multiplier far above 1×, which is consistent with the memo's
  finding that list-price-equivalent consumption dwarfs subscription price. It does not by itself
  settle fit, because subscription allowances are capped per week regardless of multiplier.
- **Muse Code at 137×/114× is the outlier** and is the author's own derived or differently-priced
  row (contributor pricing, vs standard API price). Do not treat it as a like-for-like rung against
  the Claude and ChatGPT plans.

## Open items

- Read the v1 2026-11 chart (or the Nov 20 X post) directly to capture the Google row and its
  uncertainty bracket, rather than citing it second-hand.
- Decide whether the comparison should normalise the Anthropic column to the Oct 1–3 run (45.3×) or
  the Nov 19–20 run (46.4×), and say which in any document that quotes it.
- The post's served text still carries the October table; if a newer chart image is what
  circulates, record its image URL and date when captured.