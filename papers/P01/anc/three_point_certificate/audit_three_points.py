"""Integer-arithmetic replay for the order-144 three-observation classification."""
from bisect import bisect_left, bisect_right
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
from math import gcd
from pathlib import Path


BLOCK = {'A': '111100', 'B': '1111100'}


def step(x, w):
    for bit in ''.join(BLOCK[t] for t in w):
        if x % 2 != int(bit):
            return None
        x = (3*x+1)//2 if x % 2 else x//2
    return x


def initial_cylinder(w):
    x, period = 0, 1
    value, shift = x, period
    for bit in ''.join(BLOCK[t] for t in w):
        if value % 2 != int(bit):
            x += period
            value += shift
        if bit == '1':
            value = 3*value+1
            shift *= 3
        value //= 2
        period *= 2
    return x, period


def min_starts():
    return [0] + [min(initial_cylinder(w)[0] for w in product('AB', repeat=n))
                  for n in range(1,11)]


def allowed(cap):
    n = 1
    while 81**n <= cap * 64**n:
        p, d = 81**n, 64**n
        for b in range(n+1):
            if p > cap*d:
                break
            yield n,b,p,d
            p, d = 3*p, 2*d
        n += 1


def configurations(h, mins):
    right = list(allowed(h))
    # For p/q > S/D, pD-qS >= 1. Thus s/(t-s) = qS/(pD-qS) <= h S.
    cap = 1 + 2*h*max(p-d for _,_,p,d in right)
    left = list(allowed(cap))
    common = max(d for _,_,_,d in left)  # All denominators are powers of 2.
    left.sort(key=lambda g: g[2]*(common//g[3]))
    grid = [p*(common//d) for _,_,p,d in left]
    specs = []
    for v,bv,pv,dv in right:
        s = pv-dv
        for q in range(1,h):
            for p in range(q*s//dv+1,h-q+1):
                if gcd(p,q) != 1:
                    continue
                k = p*dv-q*s
                # Start with x >= m_2 for every triple. Bounds on the first
                # slope are closed, with integer ceiling/floor on its grid.
                m = mins[2]
                den = m*k
                lo = common + ((m-2)*q*s*common + den-1)//den
                hi = common + ((m+2)*q*s*common)//den
                i, j = bisect_left(grid,lo), bisect_right(grid,hi)
                for u,bu,pu,du in left[i:j]:
                    m = mins[min(u+v,10)]
                    a, b = k*(pu-du), q*s*du
                    if abs(a-b)*m <= 2*b:
                        specs.append((p,q,u,bu,v,bv))
    return specs, (len(left),max(w[0] for w in left))


def finish(specs):
    result = []
    for p,q,u,bu,v,bv in specs:
        assert u+v == 2
        a, b = 'AB'[bu], 'AB'[bv]
        x0, d = initial_cylinder((a,b))
        def residual(x):
            y = step(x,a)
            z = step(y,b)
            return q*(z-y)-p*(y-x)
        e0 = residual(x0)
        slope = residual(x0+d) - e0
        if slope == 0:
            assert e0 != 0, ('identity',p,q,a,b)
        elif -e0 % slope == 0:
            x = x0+d*(-e0//slope)
            if x > 0:
                y = step(x,a)
                result.append((p,q,a,b,x,y,step(y,b)))
    return result


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--sieve-csv',type=Path)
    args = parser.parse_args()
    starts = min_starts()
    specs,bounds = configurations(144,starts)
    rows = ''.join(','.join(map(str,t))+'\n' for t in sorted(specs)).encode('ascii')
    if args.sieve_csv is not None:
        args.sieve_csv.write_bytes(rows)
    digest = sha256(rows).hexdigest()
    print('minima',starts[1:])
    print('coarse left groups, largest gap',bounds)
    print('sieve survivors by span',dict(Counter(u+v for _,_,u,_,v,_ in specs)))
    print('sorted sieve rows SHA-256',digest)
    print('roots',finish(specs))
