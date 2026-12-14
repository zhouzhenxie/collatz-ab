"""Independent short-span check using forward ternary coefficient decoding."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import product


def word_parameters(word):
    odd = {"A": 4, "B": 5}
    start, bits = 0, 0
    for letter in reversed(word):
        p = 3 ** odd[letter]
        d = 2 ** (odd[letter] + 2)
        b = p - 2 ** odd[letter]
        bits += odd[letter] + 2
        modulus = 1 << bits
        start = (d * start - b) * pow(p, -1, modulus) % modulus

    # Directly decode the path at the smallest start. Its signed sum
    # changes by exactly K when the start increases by one full period.
    values = [start]
    steps = []
    remaining_d = modulus
    for letter in word:
        count = odd[letter]
        x = values[-1]
        for parity in [1] * count + [0, 0]:
            assert x % 2 == parity
            x = (3*x+1)//2 if parity else x//2
        values.append(x)
        p = 3 ** count
        steps.append((remaining_d, p, pow(remaining_d, -1, p)))
        remaining_d //= 2 ** (count + 2)
    return start, modulus, values, steps


def verify(word, h, show_roots=False):
    start, modulus, values, steps = word_parameters(word)
    maximum = (4*h*modulus-1)//start
    balanced, hits = 0, []
    for k in range(1, maximum+1):
        t = k
        pos = neg = s = 0
        for index, (d, p, inverse) in enumerate(steps):
            ci = t * inverse % p
            if ci > p//2:
                ci -= p
            if abs(ci) > h or (index == 0 and ci == 0):
                break
            pos += max(ci, 0)
            neg += max(-ci, 0)
            if max(pos,neg) > h:
                break
            s += ci * values[index]
            t = (t-ci*d)//p
        else:
            if t == 0 or t != neg-pos:
                continue
            balanced += 1
            # On the initial residue start+j*D the signed sum is s+j*K.
            s += t * values[-1]
            if show_roots:
                print(f"candidate word={word} K={k} initial={start-Fraction(s*modulus,k)}")
            j, rem = divmod(-s, k)
            if j >= 0 and rem == 0:
                hits.append((max(pos,neg),start+j*modulus))
    return maximum, balanced, hits


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("low", type=int)
    parser.add_argument("high", type=int)
    parser.add_argument("h", type=int)
    parser.add_argument("--show-roots",action="store_true")
    args = parser.parse_args()
    for n in range(args.low, args.high+1):
        total = balanced = number = 0
        for w in map("".join, product("AB", repeat=n)):
            k, b, found = verify(w,args.h,args.show_roots)
            total += k
            balanced += b
            number += len(found)
            for h,x in found:
                print("hit",h,w,x)
        print(f"n={n} words={2**n} slope_numerators={total} balanced={balanced} hits={number}",flush=True)
