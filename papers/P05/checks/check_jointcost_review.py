"""Finite checks of complement-aware parsings and Hamming interval counting.

These tests do not establish an effective threshold in the arithmetic result.
"""
from itertools import product
from functools import lru_cache

if not __debug__:
    raise SystemExit('Assertions must stay enabled.')


@lru_cache(None)
def value(word, p):
    v = 0
    for d in word:
        v = p*v+d
    return v


def inside(a, b):
    return ((1 << (b-a))-1) << a


def verify(word, p):
    n = len(word)
    # epsilon=1/2, delta=1/3, with exact integer rounding.
    long = (n+1)//2
    targets = {}
    total_complement = 0
    count = [0]*3
    cover = [0]*3
    for j in range(1, n):
        best = [n]*(n-j)
        for i in range(j):
            costs = [0, 0]
            for t in range(n-j):
                x, y = word[i+t], word[j+t]
                costs[0] += x != y
                costs[1] += x+y != p-1
                best[t] = min(best[t], *costs)
                if not min(costs) and t+1 >= long:
                    targets[j,j+t+1] = (j-i, int(costs[0] != 0))
                if min(costs)>2:
                    break
        for t in range(long-1, n-j):
            for radius in range(best[t],3):
                count[radius] += 1
                cover[radius] |= inside(j,j+t+1)
    for num, mask in zip(count, cover):
        c = mask.bit_count()
        assert num <= c*(c+1)//2

    # Produce an inclusion-minimal cover of all long exact targets.
    chosen = dict(targets)
    for iv in targets:
        rest = 0
        for slot in chosen:
            if slot != iv:
                rest |= inside(*slot)
        if rest == cover[0]:
            del chosen[iv]
    assert len(chosen) <= 4
    cuts = {0,n}
    refs = []
    retained = 0
    for (a,b), (q,comp) in chosen.items():
        power = (n+3*q-1)//(3*q)
        d = power*q
        start = a+d-q
        flip = (power*comp)%2
        total_complement += flip
        assert 3*d >= n and 3*(d-q)<n and start < b
        assert start >= d
        cuts.update((start,b))
        refs.append((start,b,d,flip))
        retained |= inside(start,b)
    assert 3*(cover[0] ^ retained).bit_count() <= n*len(chosen)
    for a in range(n+1):
        if a in cuts:
            cuts.update(a+d for _,_,d,_ in refs if a+d<=n)
    cuts = sorted(cuts)
    images = []
    dictionary_cuts = set(cuts)
    for a,b in zip(cuts,cuts[1:]):
        x, y, sign, steps = a,b,0,0
        while True:
            mask = inside(x,y)
            if not mask & retained:
                break
            assert mask & retained == mask
            d, flip = next((d,f) for u,v,d,f in refs if u<=x and y<=v)
            sign ^= flip
            x -= d
            y -= d
            steps += 1
            assert steps <= 3
            assert all(not x<e<y for e in cuts)
        dictionary_cuts.update((x,y))
        images.append((x,y,sign))
    dictionary_cuts = sorted(dictionary_cuts)
    dictionary = {(a,b):value(word[a:b],p)
                  for a,b in zip(dictionary_cuts,dictionary_cuts[1:])
                  if not inside(a,b) & retained}
    assert sum(b-a for a,b in dictionary) == n-retained.bit_count()
    rebuilt = 0
    for x,y,flip in images:
        for (a,b), val in dictionary.items():
            if x<=a and b<=y:
                shift = p**(b-a)
                rebuilt = rebuilt*shift + (shift-1-val if flip else val)
    assert rebuilt == value(word,p)
    return total_complement


if __name__ == '__main__':
    for p, maxlen in [(2,10), (3,7)]:
        checked = nontrivial = 0
        for n in range(1,maxlen+1):
            for digits in product(range(p), repeat=n):
                nontrivial += verify(digits,p)
                checked += 1
        print(f'Base {p}, {checked} words, {nontrivial} shortened complement targets, radii 0,1,2.')
