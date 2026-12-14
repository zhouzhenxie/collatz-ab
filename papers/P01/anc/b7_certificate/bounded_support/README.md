# At least seven distinct boundaries in a seven-term relation

The preceding largest-value result reduces the latest coefficient to one.
The two exact scripts check the remaining possibilities supported on at most
six boundaries, with equal positive and negative coefficient masses of seven.
For spans of at least seventeen blocks the required tolerance on the
earliest-normalized sum of slopes is \(28/m_{17}\). The paper's short-span
certificate covers all smaller spans.

Run the following command in this directory.

    python3 -B check.py

The integer sieve keeps only current suffix coefficients and the unplaced
positive and negative masses. It binary-searches a table of rational gap
slopes by exact cross multiplication and checks the smallest omitted slope
at every branch. Its record is integer_sieve.txt.

The other sieve enumerates the signed coefficient words first. It bounds
the earlier contribution of an observation \(j\) places back by multiplying
its coefficient by \((64/81)^j\). It enumerates increasing gap lengths
using exact fractions until the required interval is exhausted. Its record
is coefficient_words.txt. The different pruning rules give different
intermediate node counts. Both scripts exclude all candidates supported on
six or fewer boundaries.
