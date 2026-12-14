"""Independent direct coefficient enumeration for spans two and three.

Enumerate the relation itself, solve the ordinary affine equation for its
initial value, and decode every putative witness by single Collatz steps.
This check uses no bound on a slope numerator and no radix decoding.
"""

from itertools import product


def unit_steps(x, word):
    for letter in word:
        for bit in ("111100" if letter == "A" else "1111100"):
            if x % 2 != int(bit):
                return None
            x = (3*x+1)//2 if x%2 else x//2
    return x


def integer_coefficients(word):
    # Record the affine maps by composing the individual odd/even steps.
    expressions = [(1, 0, 1)]
    a, b, d = expressions[0]
    for letter in word:
        for bit in ("111100" if letter == "A" else "1111100"):
            if bit == "1":
                a, b = 3*a, 3*b+d
            d *= 2
        expressions.append((a,b,d))
    return [(u*(d//v), t*(d//v)) for u,t,v in expressions]


def check(word, limit):
    e = integer_coefficients(word)
    hits = []
    for positive_first in range(1,limit+1):
        for interior in product(range(-limit,limit+1),repeat=len(word)-1):
            last = -positive_first-sum(interior)
            if last == 0 or abs(last)>limit:
                continue
            c = (positive_first,)+interior+(last,)
            h = sum(x for x in c if x>0)
            if h>limit:
                continue
            k = sum(x*a for x,(a,b) in zip(c,e))
            n = -sum(x*b for x,(a,b) in zip(c,e))
            assert k != 0
            x, rem = divmod(n,k)
            if rem==0 and x>0 and unit_steps(x,word) is not None:
                hits.append((h,x,c))
    return hits


if __name__ == "__main__":
    for n in (2,3):
        for letters in product("AB",repeat=n):
            w = "".join(letters)
            hits = check(w,25)
            expected = [(25,479,(9,-25,16))] if w=="BA" else []
            assert hits==expected
            print(f"word={w} limit=25 hits={hits}")
