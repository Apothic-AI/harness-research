#!/usr/bin/env python3
"""fate86 gemini-4-neon second-round retest (2026-11-24 18:4x).

Reuses key id 497664 (name gemini-4-neon-fate86-test). The full key is read
from a 0600 temp file and only ever goes into the Authorization header; it is
never printed and never written into evidence.
"""
import json, subprocess, pathlib, re

EVID = pathlib.Path("/home/bitnom/Code/yellowstone/research/fate86-retest-evidence")
BASE = "https://usaeast.up.railway.app/v1/chat/completions"
KEY = open("/tmp/.fate86-retest-key").read().strip()
assert len(KEY) > 20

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

CODING = ("Fix the bug in this Python function so it returns the maximum of a list and does "
          "not crash on an empty list (return None for empty input):\n\n"
          "```python\ndef max_of(xs):\n    m = xs[0]\n    for x in xs:\n"
          "        if x > m: m = x\n    return m\n```\n"
          "Return only the corrected function.")

GREET = "Reply with exactly this sentence and nothing else: hello from gemini-4-neon."
COUNT = "Count from 1 to 5, comma separated, nothing else."

CALLS = [
    dict(tag="01-greeting", stream=False, max_tokens=32,
         messages=[{"role": "user", "content": GREET}]),
    dict(tag="02-coding", stream=False, max_tokens=128,
         messages=[{"role": "user", "content": CODING}]),
    dict(tag="03-stream-ttft", stream=True, max_tokens=32,
         messages=[{"role": "user", "content": COUNT}]),
    dict(tag="04-stream-repeat", stream=True, max_tokens=32,
         messages=[{"role": "user", "content": COUNT}]),
]

WFT = ('{"http_code":%{http_code},"time_namelookup":%{time_namelookup},'
       '"time_connect":%{time_connect},"time_starttransfer":%{time_starttransfer},'
       '"time_total":%{time_total},"size_download":%{size_download}}')

def parse_stream(text):
    """Return (first_content_delta_index, usage or None, joined content, raw_chunk_lines)."""
    usage, parts, n = None, [], 0
    lines = [l for l in text.splitlines() if l.startswith("data:")]
    for l in lines:
        body = l[5:].strip()
        if body == "[DONE]":
            continue
        try:
            obj = json.loads(body)
        except Exception:
            continue
        if obj.get("usage"):
            usage = obj["usage"]
        for ch in obj.get("choices", []):
            d = ch.get("delta") or {}
            if d.get("content"):
                parts.append(d["content"])
                n += 1
    return n, usage, "".join(parts)

summary = []
for c in CALLS:
    tag = c["tag"]
    payload = {"model": "gemini-4-neon", "messages": c["messages"], "max_tokens": c["max_tokens"]}
    if c["stream"]:
        payload["stream"] = True
        payload["stream_options"] = {"include_usage": True}
    hdr = EVID / (tag + ".headers.txt")
    body = EVID / (tag + ".body.txt")
    cmd = ["curl", "-sS", "--max-time", "90", "-D", str(hdr), "-o", str(body), "-w", WFT,
           "-H", "Content-Type: application/json",
           "-H", "Authorization: Bearer " + KEY,
           "-X", "POST", "--data", json.dumps(payload), BASE]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    timing = {}
    try:
        timing = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        timing = {"raw": p.stdout, "parse_error": True}
    raw = body.read_text(errors="replace")
    row = {"tag": tag, "stream": c["stream"], "max_tokens": c["max_tokens"],
           "curl_exit": p.returncode, "curl_stderr": p.stderr.strip()[:800], "timing": timing}
    if c["stream"]:
        nchunks, usage, content = parse_stream(raw)
        row["stream_chunks_with_content"] = nchunks
        row["usage"] = usage
        row["content"] = content
        row["raw_stream"] = raw[:4000]
    else:
        try:
            j = json.loads(raw)
            row["usage"] = j.get("usage")
            row["content"] = (j.get("choices") or [{}])[0].get("message", {}).get("content")
            row["finish_reason"] = (j.get("choices") or [{}])[0].get("finish_reason")
            row["response_id"] = j.get("id")
            row["response_model"] = j.get("model")
        except Exception:
            row["raw_body"] = raw[:4000]
    summary.append(row)

(EVID / "summary-retest.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))

# compact table
for r in summary:
    t = r["timing"]
    u = r.get("usage") or {}
    det = (u.get("prompt_tokens_details") or {})
    content = (r.get("content") or "").replace("\n", " | ")[:200]
    print(f'{r["tag"]:16} exit={r["curl_exit"]} http={t.get("http_code")} '
          f'wall={t.get("time_total")} ttfb={t.get("time_starttransfer")} '
          f'prompt={u.get("prompt_tokens")} compl={u.get("completion_tokens")} '
          f'cached={det.get("cached_tokens")} total={u.get("total_tokens")}')
    print(f'    content: {content}')
    if r["curl_stderr"]:
        print(f'    stderr: {r["curl_stderr"]}')