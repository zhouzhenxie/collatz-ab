#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
sha256sum -c SHA256SUMS
format='user_cpu_seconds=%U system_cpu_seconds=%S elapsed_seconds=%e peak_rss_kib=%M'
/usr/bin/time -f "$format" python3 verify_short_spans.py 12 --h 24 | diff - b24.txt
/usr/bin/time -f "$format" python3 verify_short_spans.py 16 --min-length 13 --h 24 | diff - b24_span13_16.txt
/usr/bin/time -f "$format" python3 forward_ternary_bh.py 2 16 24 | diff - ternary16_log.txt
cat b24.txt b24_span13_16.txt | diff - ternary16_log.txt
python3 forward_ternary_bh.py 2 5 24 --show-roots | diff - roots.txt
python3 verify_short_spans.py 3 --h 25 | diff - b25_control.txt
/usr/bin/time -f "$format" python3 direct_small_span.py | diff - direct.txt
echo 'Both 16-span decoders, every candidate root and the small-span controls agree.'
