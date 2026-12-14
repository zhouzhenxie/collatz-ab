# Independent integer verification of the global five-sum calculation

The certificate checks every possible long-span slope signature with equal positive and negative coefficient masses of 2, 3, 4 or 5. It uses exact integer operations throughout. The short-span certificate in the adjacent directory covers every span through 16 at order 24.

## Coverage of positive paths

After cancelling common summands and trimming unused endpoint positions, write the coefficients as nonzero integers at their participating times. The coefficient of the latest participating value may be chosen positive by reversing all signs. The individual magnitudes are at most the common mass. At least two occupied times are necessary, and a mass-one relation contradicts strict increase.

For a span of at least 17 blocks the earliest participating value is at least 22265218824390426280160580303. The runner recomputes this minimum by lifting all 131,072 prefix cylinders. Over a cylinder with inputs x+tD and endpoints y+tP, the next least lift solves y+tP ≡ r (mod d) for the input residue r and denominator d of its prescribed block. The odd P is invertible. No terminal parity is imposed.

Let R_i be the slope from the earliest participating time to i. Inverting the suffix from i through the last time at zero gives a number −e_i in (−4,0]. With the same positive Y≥x_0 at all indices, one has x_i=R_iY−e_i. A relation at order at most 5 thus forces the absolute value of G=sum(c_i R_i) below 20/m_17.

For a processed suffix, y denotes its signed slope sum normalized at its earliest time. Prepending an occupied time with coefficient c across l≥1 blocks containing b letters B gives

    y_new = c + y * 3^(4l+b) / 2^(6l+b).

If p,n positive and negative units remain after this choice, the earlier coefficients divided by the slope at the new time lie between −n·64/81 and p·64/81 in total. Hence a compatible y_new must lie in [−p·64/81−20/m_17, n·64/81+20/m_17]. All signs and all integer coefficients within the remaining budgets are tried.

## Integer interval checks

The standard state scale is 2^−48. The code rounds the mass bounds outward and adds one standard unit on either side; this unit exceeds 20/m_17. Each precomputed gap slope lies between two integer mantissae times 2^(e−52), using exact floor and ceiling of its rational value. All 131,840 gap signatures through length 512 have pairwise disjoint sorted enclosures. Every omitted slope is at least (81/64)^513. A check at each relevant node aborts unless even the lower bound for that omitted slope cannot enter the allowed range.

Two integer products locate the possible interval of a candidate gap times |y|. Their rounding uses shifts and remainders. When an enclosure contains zero or is wide relative to its magnitude, the code reconstructs the suffix as an exact rational and rounds at an adapted binary scale. A zero exact partial sum is impossible since the latest signed coefficient has magnitude at most five: after clearing powers of two it is multiplied by an odd integer and every earlier term carries at least six more factors of two. Every surviving terminal range meeting the standard tolerance is tested against 20/m_17 using exact integers. As an extra arithmetic check, every 2^20-th visited node compares its interval to a fresh exact reconstruction.

Gap mantissae are at most 2^53. Computed state mantissae are at most 21·2^48 in magnitude, or at most 2^49 immediately after exact renormalization. Products fit into an unsigned 128-bit integer. The comparison routines handle exponents that would exceed the word width without shifting past it. The program aborts on unexpected sizes.

## Reproduction

Run from this directory with Python 3, its matching development headers and `python3-config`, and a C++17 compiler supporting unsigned 128-bit integers.

```sh
python3 run_certificate.py > rerun.txt
diff -u counts.txt rerun.txt
sha256sum -c FIXED_SHA256SUMS
```

The runner builds its executable in a temporary directory, recomputes m_17 and checks every latest positive weight for h=2,3,4,5. The largest search, with mass 5 and latest weight 1, visits 531,437,224 nodes. It refines 10,637 intermediate intervals, checks 7,937 terminal rational numbers and finds no eligible long-span signature. The remaining budgets also give zero. The integers in `counts.txt` and timing data in `timing.txt` are the archived reproduction records.

The clean-source run, including compilation and all 14 searches, used 42.91 seconds of user CPU and 0.24 seconds of system CPU. It took 43.17 seconds elapsed and peaked at 110,268 KiB including the compiler. GNU time reported exit status zero.
