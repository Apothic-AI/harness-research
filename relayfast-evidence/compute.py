#!/usr/bin/env python3
"""Derive relay.fast implied rates vs SubRouter measured rates.
Read-only analysis; writes derived JSON into this directory only.
Datasets:
  relay           -> relayfast-usage-input.txt (8 billed rows, 11:41:27-12:09:58)
  SR burst        -> subrouter-logs-burst-raw.json (12:15:00-12:46:xx today)
  SR day          -> subrouter-logs-today-raw.json (00:00-now today)
  SR first sample -> subrouter-usage-logs-raw.json (8 rows, 12:22:14-12:27:30)
SubRouter log rows are used as returned (no dedupe: `id` is NOT unique across
distinct requests; two rows share id 284).
"""
import json, re, datetime, os, collections

D = os.path.dirname(os.path.abspath(__file__))
QUOTA_PER_USD = 500000.0  # subrouterctl default; validated below against provider prices

# ---------- relay.fast log ----------
relay = []
with open(os.path.join(D, "relayfast-usage-input.txt")) as f:
    for line in f:
        m = re.match(r"(\d\d:\d\d:\d\d)\s*\|\s*(Usage|Error)\s*\|\s*([\d,]+)\s*/\s*([\d,]+)\s*\|\s*(?:Cache↓\s*([\d,]+)|\(none\))\s*\|\s*\$([\d.]+)", line.strip())
        if not m:
            continue
        ts, kind, p, c, k, cost = m.groups()
        if kind != "Usage":
            continue
        relay.append({"ts": ts, "prompt": int(p.replace(",", "")), "completion": int(c.replace(",", "")),
                      "cache": int(k.replace(",", "")) if k else 0, "cost": float(cost)})
assert len(relay) == 8, len(relay)
R_p = sum(r["prompt"] for r in relay); R_c = sum(r["completion"] for r in relay)
R_k = sum(r["cache"] for r in relay); R_cost = sum(r["cost"] for r in relay)
R_nc = R_p - R_k

# ---------- least squares fit: cost = nc*P + c*C + k*K ----------
X = [[r["prompt"] - r["cache"], r["completion"], r["cache"]] for r in relay]
y = [r["cost"] for r in relay]
A = [[sum(X[i][a] * X[i][b] * 1.0 for i in range(len(X))) for b in range(3)] for a in range(3)]
b = [sum(X[i][a] * y[i] for i in range(len(X))) for a in range(3)]

def solve3(A, b):
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        for r in range(3):
            if r != col:
                f = M[r][col] / M[col][col]
                M[r] = [M[r][k] - f * M[col][k] for k in range(4)]
    return [M[i][3] / M[i][i] for i in range(3)]

P_ls, C_ls, K_ls = solve3(A, b)
P_e, C_e, K_e = 0.015e-6, 0.06e-6, 0.0003e-6
relay_rows = []
for r in relay:
    pred = (r["prompt"] - r["cache"]) * P_e + r["completion"] * C_e + r["cache"] * K_e
    resid = r["cost"] - ((r["prompt"] - r["cache"]) * P_e + r["completion"] * C_e)
    relay_rows.append({**r, "pred_candidate": pred, "delta": r["cost"] - pred,
                       "implied_cache_rate_$M": (resid / r["cache"] * 1e6) if r["cache"] else None,
                       "cache_share_pct": r["cache"] / r["prompt"] * 100})
max_delta = max(abs(r["delta"]) for r in relay_rows)

relay_fit = {
    "rows": relay_rows,
    "totals": {"prompt": R_p, "cache": R_k, "noncache": R_nc, "completion": R_c, "cost": R_cost},
    "lsq_$M": {"input": P_ls * 1e6, "completion": C_ls * 1e6, "cache_read": K_ls * 1e6},
    "candidate_$M": {"input": 0.015, "completion": 0.06, "cache_read": 0.0003},
    "max_abs_delta_candidate": max_delta,
    "billed_buckets_usd": {"input_noncache": R_nc * P_e, "cache_read": R_k * K_e, "completion": R_c * C_e},
    "effective_$M": {"prompt_side_with_cache": (R_nc * P_e + R_k * K_e) / R_p * 1e6,
                     "completion": C_e * 1e6,
                     "all_tokens_blended": R_cost / (R_p + R_c) * 1e6},
    "per_request": R_cost / len(relay),
    "cache_share_pct": R_k / R_p * 100,
    "cache_share_range_pct": [min(r["cache_share_pct"] for r in relay_rows), max(r["cache_share_pct"] for r in relay_rows)],
}

# ---------- SubRouter datasets ----------
def load(name):
    return json.load(open(os.path.join(D, name)))

def summarize(rows, stats_file=None):
    rows = [r for r in rows if r["type"] == 2]  # usage rows only; type 5 = non-usage log
    for r in rows:
        o = r["other"]
        r["_o"] = o
        r["_k"] = o.get("cache_tokens") or 0
    providers = collections.Counter((r["_o"].get("provider_name"), r["_o"].get("provider_slug")) for r in rows)
    combos = collections.Counter((r["_o"].get("model_ratio"), r["_o"].get("completion_ratio"), r["_o"].get("cache_ratio")) for r in rows)
    q = sum(r["quota"] for r in rows); p = sum(r["prompt_tokens"] for r in rows)
    c = sum(r["completion_tokens"] for r in rows); k = sum(r["_k"] for r in rows)
    mr, cra, kr = rows[0]["_o"]["model_ratio"], rows[0]["_o"]["completion_ratio"], rows[0]["_o"]["cache_ratio"]
    dec = {"noncache_prompt": (p - k) * mr, "completion": c * mr * cra, "cache_read": k * mr * kr}
    out = {
        "rows": len(rows), "quota": q, "usd": q / QUOTA_PER_USD,
        "totals": {"prompt": p, "noncache": p - k, "cache": k, "completion": c},
        "providers": {f"{a}/{b}": n for (a, b), n in providers.items()},
        "rate_combos": {str(k2): n for k2, n in combos.items()},
        "marginal_$M": {"input": mr / QUOTA_PER_USD * 1e6, "completion": mr * cra / QUOTA_PER_USD * 1e6,
                        "cache_read": mr * kr / QUOTA_PER_USD * 1e6,
                        "cache_creation_5m": mr / QUOTA_PER_USD * 1e6,
                        "cache_creation_1h": 2 * mr / QUOTA_PER_USD * 1e6},
        "billed_buckets_usd": {kk: vv / QUOTA_PER_USD for kk, vv in dec.items()},
        "quota_reconciliation_error": sum(dec.values()) - q,
        "effective_$M": {"prompt_side_with_cache": (dec["noncache_prompt"] + dec["cache_read"]) / QUOTA_PER_USD / p * 1e6,
                         "noncache_prompt": dec["noncache_prompt"] / QUOTA_PER_USD / (p - k) * 1e6,
                         "completion": dec["completion"] / QUOTA_PER_USD / c * 1e6,
                         "all_tokens_blended": q / QUOTA_PER_USD / (p + c) * 1e6},
        "per_request_usd": q / QUOTA_PER_USD / len(rows),
        "cache_share_pct": k / p * 100,
        "cache_share_range_pct": [min(r["_k"] / r["prompt_tokens"] * 100 for r in rows),
                                  max(r["_k"] / r["prompt_tokens"] * 100 for r in rows)],
        "span": [datetime.datetime.fromtimestamp(min(r["created_at"] for r in rows)).strftime("%H:%M:%S"),
                 datetime.datetime.fromtimestamp(max(r["created_at"] for r in rows)).strftime("%H:%M:%S")],
    }
    if stats_file:
        st = json.load(open(os.path.join(D, stats_file)))
        out["stats"] = st
        out["stats_vs_rows"] = {"quota_diff": st["quota"] - q,
                                "token_diff": st["token"] - (p + c)}
    return out

burst = summarize(load("subrouter-logs-burst-raw.json"), "subrouter-stats-burst-raw.json")
day = summarize(load("subrouter-logs-today-raw.json"), "subrouter-stats-today-raw.json")
first8 = summarize(load("subrouter-usage-logs-raw.json"))

# ---------- cross pricing (burst as the SubRouter sample) ----------
S = burst
def sr_cost(tokens, rates):
    return tokens["noncache"] * rates["input"] / 1e6 + tokens["completion"] * rates["completion"] / 1e6 + tokens["cache"] * rates["cache_read"] / 1e6

rf_rates = {"input": 0.015, "completion": 0.06, "cache_read": 0.0003}
sr_rates = {"input": S["marginal_$M"]["input"], "completion": S["marginal_$M"]["completion"], "cache_read": S["marginal_$M"]["cache_read"]}
R_tokens = {"noncache": R_nc, "completion": R_c, "cache": R_k}
rf_at_sr = sr_cost(R_tokens, sr_rates)
sr_at_rf = sr_cost(S["totals"], rf_rates)
compare = {
    "relay_actual_usd": R_cost,
    "relay_workload_at_subrouter_rates_usd": rf_at_sr,
    "relay_saving_if_on_subrouter_usd": R_cost - rf_at_sr,
    "relay_saving_pct": (R_cost - rf_at_sr) / R_cost * 100,
    "subrouter_burst_actual_usd": S["usd"],
    "subrouter_workload_at_relay_rates_usd": sr_at_rf,
    "subrouter_extra_if_on_relay_usd": sr_at_rf - S["usd"],
    "subrouter_extra_pct": (sr_at_rf - S["usd"]) / S["usd"] * 100,
    "rate_ratio_subrouter_over_relay": {k2: S["marginal_$M"][k2] / rf_rates[k2] for k2 in rf_rates},
}

# ---------- traffic identity ----------
relay_ts = {r["ts"] for r in relay}
sr_ts = {datetime.datetime.fromtimestamp(r["created_at"]).strftime("%H:%M:%S") for r in load("subrouter-logs-today-raw.json") if r["type"] == 2}
lo = datetime.datetime(2026, 11, 25, 11, 35).timestamp(); hi = datetime.datetime(2026, 11, 25, 12, 15).timestamp()
in_window = [r for r in load("subrouter-logs-today-raw.json") if lo <= r["created_at"] <= hi]
allmodels = load("allmodels-logs-1135-1215-raw.json")
pairs = []
for a in relay:
    for r in load("subrouter-logs-today-raw.json"):
        if r["type"] == 2 and a["prompt"] == r["prompt_tokens"] and a["completion"] == r["completion_tokens"]:
            pairs.append([a["ts"], datetime.datetime.fromtimestamp(r["created_at"]).strftime("%H:%M:%S")])
identity = {
    "relay_rows": len(relay), "relay_span": [min(relay_ts), max(relay_ts)],
    "subrouter_day_usage_rows": day["rows"], "subrouter_day_span": [min(sr_ts), max(sr_ts)],
    "subrouter_day_times": sorted(sr_ts),
    "subrouter_rows_in_relay_window_model_filtered": len(in_window),
    "subrouter_rows_in_relay_window_all_models": len(allmodels),
    "same_timestamps": sorted(relay_ts & sr_ts),
    "same_prompt_completion_pairs": pairs,
}

out = {"relay": relay_fit, "subrouter_burst": burst, "subrouter_day": day,
       "subrouter_first8": first8, "compare": compare, "identity": identity}
json.dump(out, open(os.path.join(D, "derived-analysis.json"), "w"), indent=1)

# ---------- print report ----------
print("=== RELAY.FAST (8 billed rows, 11:41:27-12:09:58) ===")
print(f"totals: prompt={R_p} cache={R_k} noncache={R_nc} completion={R_c} cost=${R_cost:.6f}")
print(f"LSQ implied $/M: input={P_ls*1e6:.6f} completion={C_ls*1e6:.6f} cache_read={K_ls*1e6:.8f}")
print(f"candidate $/M:   input=0.015 completion=0.06 cache_read=0.0003 -> max|delta| per row = ${max_delta:.8f}")
print(f"billed buckets: {json.dumps(relay_fit['billed_buckets_usd'], indent=1)}")
print(f"effective $/M: {json.dumps(relay_fit['effective_$M'], indent=1)}")
print(f"per request ${relay_fit['per_request']:.7f}; cache share {relay_fit['cache_share_pct']:.1f}% (row range {relay_fit['cache_share_range_pct']})")
print("implied cache-read price per row (residual/cache at 0.015 & 0.06 $/M):")
for r in relay_rows:
    ik = f'{r["implied_cache_rate_$M"]:.6f}' if r["implied_cache_rate_$M"] is not None else "n/a"
    print(f'  {r["ts"]} cache={r["cache"]:>7} cost=${r["cost"]:.6f} delta=${r["delta"]:+.7f} impliedK={ik} $/M')
print()
print("=== SUBROUTER burst (12:15:00-now) ===")
print(json.dumps({k: v for k, v in burst.items() if k not in ("rows",)}, indent=1, default=str)[:4000])
print()
print("=== SUBROUTER day ===")
print(json.dumps({k: v for k, v in day.items() if k not in ("rows", "subrouter_day_times")}, indent=1, default=str)[:2500])
print()
print("=== SUBROUTER first 8-row sample (12:22:14-12:27:30) ===")
print(json.dumps({k: v for k, v in first8.items() if k not in ("rows",)}, indent=1, default=str)[:2000])
print()
print("=== CROSS PRICING (burst) ===")
print(json.dumps(compare, indent=1))
print()
print("=== WORKED EXAMPLES (residual method at input 0.015, completion 0.06 $/M) ===")
for r in relay_rows:
    if r["ts"] not in ("11:50:38", "12:09:58"):
        continue
    nc = r["prompt"] - r["cache"]
    inp = nc * 0.015 / 1e6; comp = r["completion"] * 0.06 / 1e6
    resid = r["cost"] - inp - comp
    print(f'{r["ts"]}: prompt={r["prompt"]} cache={r["cache"]} noncache={nc} completion={r["completion"]}')
    print(f'  noncache {nc} x 0.015/M = ${inp:.8f}; completion {r["completion"]} x 0.06/M = ${comp:.8f}')
    print(f'  residual ${r["cost"]:.6f} - ${inp+comp:.8f} = ${resid:.8f} / {r["cache"]} cache tok = ${resid/r["cache"]*1e6:.6f}/M')
print()
print("=== IDENTITY ===")
print(json.dumps(identity, indent=1))
