#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS
result=$(mktemp)
trap 'rm -f "$result"' EXIT HUP INT TERM
for name in check_budget check_prefixmass; do
    python3 -B "checks/$name.py" > "$result"
    diff -u "checks/$name.txt" "$result"
    printf 'Verified %s\n' "$name"
done
