# Three boundary values through order 144

Both programs classify all balanced zero relations with three values remaining after cancellation on a single legal positive integer `A/B` path. They include both choices for the order of the gap words and allow an even final boundary. The `B,A` path from 479 is the unique primitive solution. The first and last observations cannot be extended by a preceding or following legal block.

Run these commands in this directory with Python 3.9 or newer. Both programs use only the standard library. The `cmp` commands succeed silently when the new files match the supplied results byte for byte.

```sh
out=$(mktemp -d)
python3 -B three_points.py 144 --sieve-csv "$out/primary.csv" > "$out/primary.txt"
python3 -B audit_three_points.py --sieve-csv "$out/independent.csv" > "$out/independent.txt"
cmp primary.txt "$out/primary.txt"
cmp independent.txt "$out/independent.txt"
cmp retained.csv "$out/primary.csv"
cmp retained.csv "$out/independent.csv"
sha256sum -c SHA256SUMS
```

`retained.csv` contains all 31 candidates surviving the closed-interval sieve. Each row lists `(p,q,length_U,count_B_in_U,length_V,count_B_in_V)`, where `p/q=(z-y)/(y-x)`. Rows are sorted numerically by this tuple, with ASCII commas, no header and a final line feed. The SHA-256 digest is `887383087b634749d1fa9f92db1db8ff51a170bf15f59ad04e82250783a4a7c7`.

`three_points.py` bounds the first gap using the nearest admissible ratio strictly above each right-gap parameter. It uses exact fractions for the sieve and solves each surviving affine equation in the input. Its explicit expansion guard raises an exception if a surviving span exceeds 20. The largest surviving span in this run is two.

`audit_three_points.py` uses a coarser bound from integer rational separation, covers 32,045 first-gap types through length 415 and implements the interval test by integer cross-multiplication. The start minima come from individual parity steps. The final check directly evaluates the original dynamics on two adjacent representatives of the legal input class and solves the resulting linear equation over the integers. The script asserts the observed span-two reduction before processing the surviving cases.
