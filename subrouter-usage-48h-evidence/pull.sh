#!/usr/bin/env bash
# Reproduce the 48h SubRouter usage pull behind research/subrouter-usage-48h-by-model.md
#
# Why two log pulls: an UNFILTERED `usage logs` pull (no --type) returns one row
# per created_at and silently drops a usage row when an error row shares that
# second. In this window that lost 4 billed gpt-6.2-sol rows (5,005 quota /
# 1,345,946 tokens -- 0.13% of the window). Pulling --type 2 and --type 5
# separately loses nothing and reconciles to `usage stats` exactly.
#
# --cache-dir is a scratch dir so the log range is fetched live, not from the
# on-disk range cache (--cache-ttl 0 alone still serves cached log ranges).
set -euo pipefail
cd "$(dirname "$0")"

BIN=/home/bitnom/Code/yellowstone/src/apps/subrouterctl/subrouterctl
TO=$(date +%s)
FROM=$((TO - 172800))
printf 'FROM=%s TO=%s\n' "$FROM" "$TO" > window.txt

$BIN usage logs   --from "$FROM" --to "$TO" --limit 0 -o json --cache-ttl 0 --cache-dir /tmp/sr-usage-48h > logs-raw.json
$BIN usage logs   --from "$FROM" --to "$TO" --type 2 --limit 0 -o json --cache-ttl 0 --cache-dir /tmp/sr-t2    > logs-type2.json
$BIN usage logs   --from "$FROM" --to "$TO" --type 5 --limit 0 -o json --cache-ttl 0 --cache-dir /tmp/sr-t5    > logs-type5.json
$BIN usage stats  --from "$FROM" --to "$TO"                 -o json --cache-ttl 0 --cache-dir /tmp/sr-usage-48h > stats-raw.json

python3 aggregate.py
