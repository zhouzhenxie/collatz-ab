"""Certify every equal-h collision on all paths up to a given length.

For h<=31 a bounded slope numerator uniquely decodes signed coefficients.
Only the earliest and latest participating times must have nonzero weight.
"""

import argparse
from itertools import product


BLOCK = {"A": (81, 65, 64), "B": (243, 211, 128)}


def word_data(word):
    p, c, d = [1], [0], [1]
    for letter in word:
        a, b, m = BLOCK[letter]
        p.append(a*p[-1])
        c.append(a*c[-1]+b*d[-1])
        d.append(m*d[-1])
    modulus = d[-1]
    minimum = (-c[-1] * pow(p[-1], -1, modulus)) % modulus
    offset = [value * (modulus // period) for value, period in zip(c,d)]
    layers = []
    for i in reversed(range(1,len(d))):
        m = d[i] // d[i-1]
        layers.append((p[i], m, pow(p[i], -1, m)))
    return minimum, modulus, offset, layers


def check_word(word, h):
    minimum, modulus, offsets, layers = word_data(word)
    bound = (4*h*modulus - 1) // minimum
    remaining = []
    candidate_count = 0
    for k in range(1,bound+1):
        value = k
        negative = positive = 0
        constant = 0
        weights = []
        for j,(p,m,inverse) in enumerate(layers):
            weight = (value * inverse) & (m-1)
            if weight > h:
                weight -= m
            if weight < -h or (not j and not weight):
                break
            if weight > 0:
                positive += weight
            else:
                negative -= weight
            if positive > h or negative > h:
                break
            weights.append(weight)
            constant += weight*offsets[-1-j]
            value = (value-weight*p)//m
        else:
            if not value or abs(value)>h or value != negative-positive:
                continue
            # Once the total is zero, the larger of positive/negative
            # before inserting c_0 is the size of either final multiset.
            order = max(positive,negative)
            candidate_count += 1
            x,rem = divmod(-constant,k)
            if rem or x<minimum or (x-minimum)%modulus:
                continue
            coeff = [value] + weights[::-1]
            xs = [x]
            for letter in word:
                for bit in ("111100" if letter=="A" else "1111100"):
                    assert x%2 == int(bit)
                    x=(3*x+1)//2 if x%2 else x//2
                xs.append(x)
            assert sum(coeff)==0 and sum(a*b for a,b in zip(coeff,xs))==0
            remaining.append((order,word,xs,coeff))
    return bound,candidate_count,remaining


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("depth",type=int,default=12,nargs="?")
    parser.add_argument("--min-length",type=int,default=2)
    parser.add_argument("--h",type=int,default=24)
    args = parser.parse_args()
    if not 1<=args.h<=31:
        parser.error("this decoder requires 1<=h<=31")
    for n in range(args.min_length,args.depth+1):
        ktested = matched = hits = 0
        for letters in product("AB",repeat=n):
            word = "".join(letters)
            k,c,results = check_word(word,args.h)
            ktested += k
            matched += c
            for result in results:
                hits+=1
                print("hit",*result,flush=True)
        print(f"n={n} words={2**n} slope_numerators={ktested} balanced={matched} hits={hits}",flush=True)


if __name__=="__main__":
    main()
