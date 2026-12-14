# Reproducing the sixteen-block certificate

Every positive integer A/B path of at most 16 blocks has unique equal-cardinality multiset sums through order 24. Repeated summands and an even final boundary are allowed. The supporting calculation exhausts every possible positive start of each of the 131,068 words of lengths 2 through 16. The proof reducing the infinite start classes to the search is in Appendix B of the accompanying article.

Run the complete check from this directory with standard Python, Bash and GNU time.

```sh
bash verify.sh
```

The runner checks the archived SHA-256 digests, recomputes every deterministic output and compares it byte by byte with the archived result. It preserves the original logs. The two main batches together tested 130,288,962 positive slope numerators. Exactly 20 satisfied the coefficient and balance tests. All 20 failed the final positive integer input test.

| Check | Command after `python3` | Output | User CPU | System CPU | Elapsed | Peak RSS |
|---|---|---|---:|---:|---:|---:|
| Spans 2–12 | `verify_short_spans.py 12 --h 24` | `b24.txt` | 2.69 s | 0.00 s | 2.70 s | 11,588 KiB |
| Spans 13–16 | `verify_short_spans.py 16 --min-length 13 --h 24` | `b24_span13_16.txt` | 51.51 s | 0.00 s | 51.53 s | 11,572 KiB |
| Independent spans 2–16 | `forward_ternary_bh.py 2 16 24` | `ternary16_log.txt` | 63.29 s | 0.00 s | 63.30 s | 11,612 KiB |
| Direct coefficient check | `direct_small_span.py` | `direct.txt` | 0.29 s | 0.00 s | 0.30 s | 9,476 KiB |

The archived single-process runs used Python 3.12.3 on an Intel Core i9-14900HX and exited with status zero. The two principal batches together took 54.20 seconds of user CPU and 54.23 seconds elapsed. GNU time's original measurements are included in `timing.txt`, `b24_span13_16_timing.txt`, `ternary16_timing.txt` and `direct_timing.txt`.

The independent full-span checker lifts the least starting class by prepending blocks, reconstructs signed coefficients from the earliest time using the prime 3 and checks the ordinary integer lift directly. Its result agrees at every span with the backward prime-2 decoder. All twenty candidate roots are printed in `roots.txt`; the only positive values are 29333/523 and 6341/475, both below the least start 479 of their word BA.

The positive control runs `python3 verify_short_spans.py 3 --h 25` and records its result in `b25_control.txt`. The independent check derives every affine formula by composing ordinary odd and even steps, enumerates the coefficients directly at spans two and three for all orders through 25, and checks actual input parity. Both computations recover just the relation on the BA path
`9 × 479 + 16 × 1154 = 25 × 911`.
