#!/usr/bin/env python3
"""Aggregate SubRouter usage logs for a window into a per-model breakdown.

Inputs (all produced by subrouterctl, see pull.sh):
  logs-type2.json  usage rows        (usage logs --type 2 --limit 0 -o json)
  logs-type5.json  error rows        (usage logs --type 5 --limit 0 -o json)
  stats-raw.json   usage stats       (usage stats -o json) for reconciliation
  window.txt       "FROM=<epoch> TO=<epoch>"

Output: aggregates.json (machine) + stdout table (human).

Note: type=2 and type=5 are pulled separately on purpose. An unfiltered
`usage logs` pull drops a usage row when it shares created_at with an error
row (the CLI keeps one row per timestamp); the type-split pull does not.
"""
import json, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

QUOTA_PER_USD = 500_000

t2 = json.load(open("logs-type2.json"))
t5 = json.load(open("logs-type5.json"))
stats = json.load(open("stats-raw.json"))
window = dict(kv.split("=") for kv in open("window.txt").read().split())
FROM, TO = int(window["FROM"]), int(window["TO"])


def provider(r):
    o = r.get("other") or {}
    return o.get("provider_name") or o.get("provider_slug") or "unknown"


def slug(r):
    return (r.get("other") or {}).get("provider_slug") or (r.get("group") or "").split(":")[-1]


def pct(a, b):
    return 100.0 * a / b if b else 0.0


agg = defaultdict(lambda: {
    "requests": 0, "prompt_tokens": 0, "completion_tokens": 0, "cache_tokens": 0,
    "quota": 0, "use_time_sum": 0, "use_time": [], "providers": Counter(),
    "slugs": Counter(), "max_prompt": 0, "max_completion": 0, "max_use_time": 0,
})

for r in t2:
    a = agg[r["model_name"]]
    cache = (r.get("other") or {}).get("cache_tokens") or 0
    a["requests"] += 1
    a["prompt_tokens"] += r["prompt_tokens"]
    a["completion_tokens"] += r["completion_tokens"]
    a["cache_tokens"] += cache
    a["quota"] += r["quota"]
    a["use_time_sum"] += r["use_time"]
    a["use_time"].append(r["use_time"])
    a["providers"][provider(r)] += 1
    a["slugs"][slug(r)] += 1
    a["max_prompt"] = max(a["max_prompt"], r["prompt_tokens"])
    a["max_completion"] = max(a["max_completion"], r["completion_tokens"])
    a["max_use_time"] = max(a["max_use_time"], r["use_time"])

tot_quota = sum(a["quota"] for a in agg.values())
tot_tokens = sum(a["prompt_tokens"] + a["completion_tokens"] for a in agg.values())

models = []
for name, a in agg.items():
    ut = sorted(a["use_time"])
    models.append({
        "model": name,
        "requests": a["requests"],
        "prompt_tokens": a["prompt_tokens"],
        "completion_tokens": a["completion_tokens"],
        "cache_tokens": a["cache_tokens"],
        "total_tokens": a["prompt_tokens"] + a["completion_tokens"],
        "cache_share_pct": round(pct(a["cache_tokens"], a["prompt_tokens"]), 2),
        "quota": a["quota"],
        "usd": round(a["quota"] / QUOTA_PER_USD, 4),
        "spend_share_pct": round(pct(a["quota"], tot_quota), 2),
        "avg_use_time_s": round(a["use_time_sum"] / a["requests"], 1),
        "p50_use_time_s": ut[len(ut) // 2],
        "p90_use_time_s": ut[int(0.9 * (len(ut) - 1))],
        "max_use_time_s": a["max_use_time"],
        "max_prompt_tokens": a["max_prompt"],
        "max_completion_tokens": a["max_completion"],
        "provider_names": dict(a["providers"]),
        "provider_slugs": dict(a["slugs"]),
    })
models.sort(key=lambda m: m["quota"], reverse=True)

errors = Counter((r["model_name"], (r.get("other") or {}).get("status_code"),
                  (r.get("other") or {}).get("error_code")) for r in t5)
err_hours = Counter(datetime.fromtimestamp(r["created_at"], timezone.utc).strftime("%Y-%m-%dT%H")
                    for r in t5)

out = {
    "window": {"from_epoch": FROM, "to_epoch": TO,
               "from_utc": datetime.fromtimestamp(FROM, timezone.utc).isoformat(),
               "to_utc": datetime.fromtimestamp(TO, timezone.utc).isoformat(),
               "from_local": datetime.fromtimestamp(FROM).isoformat(),
               "to_local": datetime.fromtimestamp(TO).isoformat(),
               "duration_hours": round((TO - FROM) / 3600, 2)},
    "row_counts": {"usage_rows": len(t2), "error_rows": len(t5),
                   "first_row_ts": min(r["created_at"] for r in t2),
                   "last_row_ts": max(r["created_at"] for r in t2)},
    "reconciliation": {
        "rows_quota": sum(r["quota"] for r in t2), "stats_quota": stats["quota"],
        "quota_diff": stats["quota"] - sum(r["quota"] for r in t2),
        "rows_tokens": sum(r["prompt_tokens"] + r["completion_tokens"] for r in t2),
        "stats_tokens": stats["token"],
        "token_diff": stats["token"] - sum(r["prompt_tokens"] + r["completion_tokens"] for r in t2),
    },
    "totals": {
        "requests": len(t2), "quota": tot_quota, "usd": round(tot_quota / QUOTA_PER_USD, 4),
        "prompt_tokens": sum(m["prompt_tokens"] for m in models),
        "completion_tokens": sum(m["completion_tokens"] for m in models),
        "cache_tokens": sum(m["cache_tokens"] for m in models),
        "total_tokens": tot_tokens,
        "cache_share_pct": round(pct(sum(m["cache_tokens"] for m in models),
                                     sum(m["prompt_tokens"] for m in models)), 2),
        "avg_use_time_s": round(sum(r["use_time"] for r in t2) / len(t2), 1),
        "distinct_models": len(models),
        "distinct_provider_names": len({p for m in models for p in m["provider_names"]}),
        "distinct_provider_slugs": len({p for m in models for p in m["provider_slugs"]}),
    },
    "models": models,
    "concentration": {
        "top1_share_pct": models[0]["spend_share_pct"],
        "top3_share_pct": round(sum(m["spend_share_pct"] for m in models[:3]), 2),
        "roundoff_models": [m["model"] for m in models if m["requests"] <= 1],
    },
    "errors": {"total": len(t5),
               "by_model_status_error": {str(k): v for k, v in errors.items()},
               "by_hour_utc": dict(sorted(err_hours.items())),
               "quota": sum(r["quota"] for r in t5)},
}

json.dump(out, open("aggregates.json", "w"), indent=2)

print(f"window {out['window']['from_local']} .. {out['window']['to_local']}")
print(f"usage rows {len(t2)}, error rows {len(t5)}")
r = out["reconciliation"]
print(f"reconcile quota rows={r['rows_quota']} stats={r['stats_quota']} diff={r['quota_diff']}")
print(f"reconcile tokens rows={r['rows_tokens']} stats={r['stats_tokens']} diff={r['token_diff']}")
print()
print(f"{'model':32}{'req':>6}{'prompt':>14}{'compl':>9}{'cache':>13}{'cache%':>8}{'quota':>10}{'USD':>9}{'share%':>8}{'avg s':>7}")
for m in models:
    print(f"{m['model']:32}{m['requests']:>6}{m['prompt_tokens']:>14,}{m['completion_tokens']:>9,}"
          f"{m['cache_tokens']:>13,}{m['cache_share_pct']:>8}{m['quota']:>10,}{m['usd']:>9.4f}"
          f"{m['spend_share_pct']:>8}{m['avg_use_time_s']:>7}")
t = out["totals"]
print(f"{'TOTAL':32}{t['requests']:>6}{t['prompt_tokens']:>14,}{t['completion_tokens']:>9,}"
      f"{t['cache_tokens']:>13,}{t['cache_share_pct']:>8}{t['quota']:>10,}{t['usd']:>9.4f}{100.0:>8}{t['avg_use_time_s']:>7}")
print()
print("providers per model:")
for m in models:
    print(" ", m["model"], m["provider_names"], m["provider_slugs"])
