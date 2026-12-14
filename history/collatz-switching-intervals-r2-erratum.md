# Correction to Lemma 2.1 of *Hankel rank on disjoint intervals and additive constraints for two Collatz blocks*

12 December 2026

## Correct interval count

The dimension factor in Lemma 2.1 was transcribed as $10^{62}2^d$. The correct factor is $10^6\cdot 2^{2d}$. See the stated exponent in [Evertse and Ferretti, *Annals of Mathematics* 177 (2013), p. 517, Corollary 1.3](https://annals.math.princeton.edu/wp-content/uploads/annals-v177-n2-p04-p.pdf#page=5) and the [arXiv text of Corollary 1.3](https://arxiv.org/html/1008.2340).

For a fixed admissible system and exponent array the number of intervals beyond the initial range is at most

$$
 M(d,\delta)=10^6\cdot 2^{2d}d^{12}\delta^{-2}\log(6d/\delta).
$$

Here $d\ge2$, $0<\delta\le1$ and all logarithms are natural. The integer part in the source only lowers the bound. The initial range, the width exponent $2d\delta^{-1}\log(6d)$, and the excluded subspace are unchanged. The corrected factor divided by the old factor is $2^d/10^{56}$. This exceeds one starting at $d=187$, so the original citation did not justify the count in arbitrary dimension.

## Consequences for the paper

**Section 3.** For $0<\eta\le1$, use $\delta=\eta/64$. The elementary inequality $\log(384d/\eta)\le384d/\eta$ gives

$$
 M(d,\eta/64)\le10^6\cdot64^2\cdot384\,2^{2d}d^{13}\eta^{-3}
 \le e^{160+15d}\eta^{-3}.
$$

Indeed $2^{2d}d^{13}\le e^{15d}$. This proves the required $(C/\eta)^{Cd}$ count for an absolute constant $C$. Including the array and scale counts leaves the per-dimension bound at $e^{160+109d}\eta^{-12d-4}$, since $40d\le e^{4d}$ for $d\ge2$. Summing through $d\le5b$ and allowing the initial $20/\eta$ scales still costs at most $(10^4/\eta)^{100b}$ for $b\ge1$.

**Section 4.** Take $\delta=1/256$. Using $\log(1536d)\le8d$ gives

$$
 M(d,1/256)\le10^6\cdot256^2\cdot8\,2^{2d}d^{13}
 \le e^{157+15d}.
$$

The array bound $e^{33d}$ and the factor $12d\le e^{3d}$ accounting for scales, including the initial range, give the same $e^{157+51d}$. For $b\ge1$, summing over $2\le d\le b+1$ costs at most $b e^{157+51(b+1)}\le e^{300b}$. Even adding $b$ extra scales preserves the bound $e^{260b}$, since $2b\le e^b$.

The downstream theorem statements, numerical thresholds and finite certificates are unchanged. The existence of an infinite positive path remains open.

## Files and verification

The [revised archive](collatz-switching-intervals-r2-source.zip) supplies the formula in `intervals.tex`, the bound in `sparse.tex` and the rational checks in `check_scale_review.py`. See the [revised paper](collatz-switching-intervals-r2.pdf).

Run `sha256sum -c SHA256SUMS` and `python3 -B verify.py` in a fresh extraction. The scale test uses exact rational lower bounds for exponentials. These checks complement the mathematical argument and do not verify the external theorem itself.
