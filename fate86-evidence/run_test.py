#!/usr/bin/env python3
"""fate86 gemini-4-neon live test.

Creates one fixed key (fate86 + gemini-4-neon), runs 5 curl calls, writes
redacted evidence. The full key exists only in process memory and the
Authorization header; it is never printed or written to disk.
"""
import json, subprocess, sys, pathlib

SR = "/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl"
EVID = pathlib.Path("/home/bitnom/Code/yellowstone/research/fate86-evidence")
EVID.mkdir(parents=True, exist_ok=True)
BASE = "https://usaeast.up.railway.app/v1/chat/completions"
NAME = "gemini-4-neon-fate86-test"

def redact(k):
    return (k[:6] + "…<redacted:%d chars>" % len(k)) if k else None

def find_all(obj, key):
    out = []
    if isinstance(obj, dict):
        if key in obj:
            out.append(obj[key])
        for v in obj.values():
            out.extend(find_all(v, key))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(find_all(v, key))
    return out

# 1. create the fixed key --------------------------------------------------
r = subprocess.run([SR, "token", "create", "--type", "fixed", "--name", NAME,
                    "--provider", "fate86", "--models", "gemini-4-neon",
                    "-o", "json", "-y"],
                   capture_output=True, text=True, timeout=60)
print("create exit:", r.returncode)
if r.stderr.strip():
    print("create stderr:", r.stderr.strip()[:600])
try:
    created = json.loads(r.stdout)
except Exception:
    print("create stdout (first 1000 chars):", r.stdout[:1000])
    sys.exit(1)

# 2. canonical record + key from token list (list mode exposes the key) ----
r2 = subprocess.run([SR, "token", "list", "-o", "json", "--cache-ttl", "0", "--show-secrets"],
                    capture_output=True, text=True, timeout=60)
records = json.loads(r2.stdout)
rec = next((t for t in records if t.get("name") == NAME), None)
if rec is None:
    print("token not found in list; created payload:", json.dumps(created)[:600])
    sys.exit(1)
KEY = rec["key"]
assert isinstance(KEY, str) and len(KEY) > 20

record_redacted = {k: rec.get(k) for k in
                   ("id", "name", "status", "created_time", "group",
                    "model_limits_enabled", "model_limits", "remain_quota",
                    "unlimited_quota", "used_quota", "subrouter_providers",
                    "subrouter_route_preference", "cross_group_retry",
                    "load_balance_enabled", "include_cache_hit_rate")}
record_redacted["key_prefix"] = redact(KEY)
(EVID / "token-record.json").write_text(json.dumps(record_redacted, indent=2))
print("token id=%s name=%s key_prefix=%s" % (rec.get("id"), rec.get("name"), redact(KEY)))

# 3. curl calls ------------------------------------------------------------
LONG_PREFIX = ("The following is an excerpt from the internal operations handbook of the "
               "Northwind Analytics Bureau, section 14, covering archival procedures.\n\n"
               + "\n".join(
                   "Paragraph %d: Records are stored in sealed containers indexed by the "
                   "cutting sequence of the intake ledger. The duty archivist must verify the "
                   "container seal against the ledger entry before shelving, and must record "
                   "any discrepancy in the exception log within one business day. The procedural "
                   "codename for the archival subsystem is KESTREL-9, and the current retention "
                   "horizon for ordinary ledgers is twenty-six months from the closing date. "
                   "Requests for early retrieval require a countersignature from the bureau "
                   "registrar." % i for i in range(1, 21)))

CALLS = [
    dict(tag="01-greeting", stream=False, max_tokens=32,
         messages=[{"role": "user",
                    "content": "Reply with exactly this sentence and nothing else: hello from gemini-4-neon."}]),
    dict(tag="02-coding", stream=False, max_tokens=128,
         messages=[{"role": "user", "content": (
             "Fix the bug in this Python function so it returns the maximum of a list and does "
             "not crash on an empty list (return None for empty input):\n\n"
             "```python\ndef max_of(xs):\n    m = xs[0]\n    for x in xs:\n"
             "        if x > m: m = x\n    return m\n```\n"
             "Return only the corrected function.")}]),
    dict(tag="03-cache-a", stream=False, max_tokens=48,
         messages=[{"role": "user", "content": LONG_PREFIX + "\n\nQuestion: what is the procedural codename of the archival subsystem?"}]),
    dict(tag="04-cache-b", stream=False, max_tokens=48,
         messages=[{"role": "user", "content": LONG_PREFIX + "\n\nQuestion: what is the retention horizon for ordinary ledgers?"}]),
    dict(tag="05-stream-ttft", stream=True, max_tokens=32,
         messages=[{"role": "user", "content": "Count from 1 to 5, comma separated, nothing else."}]),
]

BUDGET = 5
assert len(CALLS) == BUDGET, "budget must stay at 5 requests"

summary = []
for i, c in enumerate(CALLS, 1):
    tag = c["tag"]
    payload = {"model": "gemini-4-neon", "messages": c["messages"], "max_tokens": c["max_tokens"]}
    if c["stream"]:
        payload["stream"] = True
        payload["stream_options"] = {"include_usage": True}
    hdr = EVID / (tag + ".headers.txt")
    body = EVID / (tag + ".body.txt")
    wfmt = ('{"http_code":%{http_code},"time_namelookup":%{time_namelookup},'
            '"time_connect":%{time_connect},"time_starttransfer":%{time_starttransfer},'
            '"time_total":%{time_total},"size_download":%{size_download}}')
    cmd = ["curl", "-sS", "--max-time", "90", "-D", str(hdr), "-o", str(body),
           "-w", wfmt,
           "-H", "Content-Type: application/json",
           "-H", "Authorization: Bearer " + KEY,
           "-X", "POST", "--data", json.dumps(payload), BASE]
    t0 = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    timing = {}
    try:
        timing = json.loads(t0.stdout)
    except Exception:
        pass
    call = {"tag": tag, "request_index": i, "curl_exit": t0.returncode,
            "curl_stderr": t0.stderr.strip()[:400], "timing": timing}
    raw = body.read_text(errors="replace") if body.exists() else ""
    if c["stream"]:
        content, usage = [], None
        for line in raw.splitlines():
            if line.startswith("data: ") and line[6:].strip() != "[DONE]":
                try:
                    ev = json.loads(line[6:])
                except Exception:
                    continue
                for ch in ev.get("choices", []):
                    d = ch.get("delta", {}).get("content")
                    if d:
                        content.append(d)
                if ev.get("usage"):
                    usage = ev["usage"]
        call["content"] = "".join(content)[:400]
        call["usage"] = usage
        call["sse_bytes"] = len(raw)
    else:
        try:
            b = json.loads(raw)
            call["content"] = (b.get("choices", [{}])[0].get("message", {}).get("content") or "")[:600]
            call["usage"] = b.get("usage")
            call["error"] = b.get("error")
        except Exception:
            call["error"] = {"unparsed_body": raw[:800]}
    if body.exists() and body.stat().st_size < 20000:
        pass  # keep file as-is
    summary.append(call)
    print(json.dumps({"tag": tag, "http": timing.get("http_code"),
                      "ttfb_s": timing.get("time_starttransfer"),
                      "total_s": timing.get("time_total"),
                      "curl_exit": t0.returncode,
                      "usage": call.get("usage"),
                      "content_head": (call.get("content") or "")[:120].replace("\n", " ")}, ensure_ascii=False))

(EVID / "summary.json").write_text(json.dumps(summary, indent=2))
print("evidence written to", EVID)
