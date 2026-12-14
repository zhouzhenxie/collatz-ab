"""All positive-integer A/B collisions on exactly three observations up to order H."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path


def types(max_slope):
    out = []
    length = 1
    while 81**length <= max_slope * 64**length:
        base = Fraction(81, 64)**length
        for b in range(length+1):
            slope = base * Fraction(3,2)**b
            if slope > max_slope:
                break
            out.append((slope,length,b))
        length += 1
    return out


@cache
def maps(length, b):
    out = []
    for places in combinations(range(length), b):
        bs = set(places)
        P = D = 1
        C = 0
        word = ""
        for i in range(length):
            is_b = i in bs
            p, c, d = (243,211,128) if is_b else (81,65,64)
            P, C, D = p*P, p*C+c*D, d*D
            word += "B" if is_b else "A"
        out.append((word, P, C, D))
    return out


def least(depth):
    return min((-c * pow(p,-1,d)) % d for b in range(depth+1)
               for _,p,c,d in maps(depth,b))


def solve(h, sieve_csv=None):
    ratios = sorted(Fraction(p,q) for p in range(1,h) for q in range(1,h-p+1)
                    if gcd(p,q) == 1)
    right = types(h)
    umax = Fraction(1)
    for av, _, _ in right:
        s = av-1
        idx = bisect_right(ratios, s)
        if idx < len(ratios):
            umax = max(umax, 1 + 2*s/(ratios[idx]-s))
    left = types(umax)
    minima = [0] + [least(d) for d in range(1,11)]
    candidates = Counter()
    retained = []
    roots = set()
    for av, v, bv in right:
        s = av-1
        for au, u, bu in left:
            n = u+v
            low = minima[min(n,10)]
            delta0 = s/(au-1)
            tolerance = 2*delta0/low
            i = bisect_left(ratios, s+delta0-tolerance)
            j = bisect_right(ratios, s+delta0+tolerance)
            for t in ratios[i:j]:
                if t <= s:
                    continue
                candidates[n] += 1
                if sieve_csv is not None:
                    retained.append((t.numerator,t.denominator,u,bu,v,bv))
                # If the initial all-span sieve ever requires considering a long
                # word, stop before materializing an unbounded temporary table.
                if n > 20:
                    raise ArithmeticError(("deeper surviving slope group",t,n,u,v,bu,bv))
                delta = 1+t-av
                for U, pu, cu, du in maps(u,bu):
                    for V, pv, cv, dv in maps(v,bv):
                        multiplier = delta*au-t
                        rhs = Fraction(cv,dv)-delta*Fraction(cu,du)
                        if not multiplier:
                            if not rhs:
                                roots.add((t,U,V,"all legal"))
                            continue
                        x=rhs/multiplier
                        if x.denominator != 1 or x<=0:
                            continue
                        x=int(x)
                        y, rem_u=divmod(pu*x+cu,du)
                        z, rem_v=divmod(pv*y+cv,dv)
                        if rem_u or rem_v:
                            continue
                        assert (z-y)*t.denominator==(y-x)*t.numerator
                        roots.add((t,U,V,x))
    print("order at most",h,"ratios",len(ratios),"right slope groups",len(right),
          "left slope groups",len(left),"maximum gap lengths",max(n for _,n,_ in left),max(n for _,n,_ in right))
    print("start minima used",minima[1:])
    print("retained configurations by support span",dict(sorted(candidates.items())))
    for t,U,V,x in sorted(roots, key=lambda z:(z[0].numerator+z[0].denominator,z[1],z[2],str(z[3]))):
        print("order",t.numerator+t.denominator,"ratio",t,"segments",U,V,"start",x)
    print("distinct roots including identities",len(roots))
    if sieve_csv is not None:
        sieve_csv.write_bytes(''.join(','.join(map(str,row))+'\n' for row in sorted(retained)).encode('ascii'))


if __name__ == "__main__":
    parser=ArgumentParser()
    parser.add_argument("order",type=int)
    parser.add_argument('--sieve-csv',type=Path)
    args=parser.parse_args()
    solve(args.order,args.sieve_csv)
