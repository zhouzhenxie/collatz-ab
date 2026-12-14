# Finite templates for affine identities

`affine_templates.py` implements the finite identity-template corollary for a finite alphabet of rational affine maps with slopes greater than one. Given chronological observation coefficients, it lists the spacing tuples on which their linear combination has a specified bound on its slope. The default bound is zero. Each record then gives an identity valid for every starting value and its exact constant, which may be nonzero.

Run the examples from this directory with Python 3.9 or later. The scripts use the standard library.

```sh
python3 affine_templates.py --map u=2,1 --map v=2,3 --coefficients=-2,1,2,-1
python3 affine_templates.py --map u=2,1 --map v=2,3 --coefficients=-4,1
python3 -B check_templates.py
```

In the first command, `u` means $x\mapsto2x+1$ and `v` means $x\mapsto2x+3$. A JSON `null` slot allows any **nonempty** word over the specified alphabet. The first and last slots each fix a single letter. Two of the four output records are

```json
{"slope": "0", "constant": "0", "slots": [["u"], null, ["u"]]}
{"slope": "0", "constant": "-2", "slots": [["u"], null, ["v"]]}
```

For four observations $x_0,x_1,x_2,x_3$, the expression is $(x_1-2x_0)-(x_3-2x_2)$. Two occurrences of `u` give zero, regardless of the word from the second observation to the third. Using `u` first and `v` last gives $1-3=-2$.

The second command has one slot containing two letters. Its four ordered words `uu`, `uv`, `vu`, `vv` have constants 3, 5, 7, 9 respectively. The order of letters matters even when their slope products agree.

## Interface and exactness

`affine_records(maps, coefficients, bound=0)` accepts integers, rational strings and `fractions.Fraction` values. For example, `{"p": ("3/2", "-1/3")}` specifies $x\mapsto 3x/2-1/3$. Provide each nonzero coefficient in chronological order. The output record represents $Gx+K$ as a function of the earliest observation $x$, with $|G|\le U$ for the chosen bound $U$. Fixed slots are tuples of labels in application order. Any free slots can be chosen independently. The program works on the full word alphabet. An application with integer or parity constraints tests admissibility separately.

The recursion starts with the final coefficient and works backward. For outer coefficient $c$ and current bound $U$, the tail search has bound $V=U+|c|$. A tail record with slope $y\ne0$ requires enumeration of every nonempty word with slope $a\le V/|y|$. The word's offset $b$ gives the new pair $(c+ay,K+by)$. A zero tail slope gives one free slot and the pair $(c,K)$. Each stage retains precisely the records meeting its bound. Products grow by at least the smallest letter slope at each step, so each bounded word enumeration terminates.

The check evaluates word tuples independently at starting values 0 and 1, recovering their slope and intercept directly. It compares 11,828 cases with the template matcher and checks 118 additional template witnesses. Named examples also exercise long free connectors, two independently variable slots, and rejection of empty slots and foreign letters.

## Why order 144 needs no enumeration

For the A/B slopes $p_i/d_i=81/64,243/128$, let $R_i$ be the prefix slope at vertex $i$. In any integral slope relation $\sum  c_iR_i=0$, the last coefficient is divisible by the last denominator. This follows by multiplying through by the product of the denominators, since the final numerator is odd. Repeated removal of the last term gives integers $k_i$ with $c_i=d_{i-1}k_{i-1}-p_i k_i$, taking the outside carries as zero.

If the coefficients also sum to zero, then $\sum (p_i-d_i)k_i=0$. A nonzero carry sequence has both signs. At the start of a negative run, the positive coefficient contains at least 81. At the end of a positive run, the positive coefficient contains at least 64. When both occur at one vertex the contributions add. The positive coefficient mass is therefore at least 145. In particular, every nontrivial balanced coefficient list of positive mass at most 144 has an empty zero-slope template collection for A/B, as proved in the paper.
