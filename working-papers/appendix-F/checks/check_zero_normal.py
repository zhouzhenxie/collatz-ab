"""Exact boundary tests for the shifted integral minors and first discrepancy."""
from fractions import Fraction as F
from itertools import combinations, product
from math import gcd, lcm

s = F(2,3)
lam = F(81,64)

def prim(v):
    den = lcm(*(x.denominator for x in v))
    u = [int(x*den) for x in v]
    return [x//gcd(*u) for x in u]

def det(B, cols):
    if not cols:
        return 1
    return sum((-1)**j*B[0][i]*det(B[1:],cols[:j]+cols[j+1:])
               for j,i in enumerate(cols) if B[0][i])

def normal(a,n):
    H = [a[i:i+n+1] for i in range(n)]
    f = [(-1)**j*det(H,[k for k in range(n+1) if k != j]) for j in range(n+1)]
    return prim(f) if f[-1] else None

def check(w):
    b = [0]
    for x in w:
        b.append(b[-1]+x)
    a = [s**b[i]*(195+16*x) for i,x in enumerate(w)]
    count = 0
    for n in range(1,len(w)//2+1):
        f = normal(a,n)
        if not f:
            continue
        L = next((j for j in range(len(a)-n)
                  if sum(fi*a[i+j] for i,fi in enumerate(f))), None)
        if L is None:
            continue
        z = prim([fi*s**b[i] for i,fi in enumerate(f)])
        assert sum(map(abs,f)) <= 3**n*sum(map(abs,z))
        C = [F(0)]*(n+1)
        for k in range(L+1):
            assert sum(x*y for x,y in zip(z,C)) == 0
            for i in range(n+1):
                C[i] += s**(b[i+k]-b[i])*lam**(-k)*F(195+16*w[i+k],243)
        assert sum(x*y for x,y in zip(z,C)) != 0
        q = min(n,L+1-n)
        for beta in [F(0), F(1,3), F(1,2), F(4,5), F(1)]:
            d = [int(i*beta) for i in range(n+q)]
            r = prim([fi*s**d[i] for i,fi in enumerate(f)])
            B = [[0]*(n+q) for _ in range(q)]
            for k in range(q):
                for i in range(n+1):
                    B[k][k+i] = r[i]*(3 if d[i+k]==d[i]+d[k] else 2)
                for i in range(n):
                    assert sum(B[k][j]*a[i+j]*s**(-b[i]-d[j]) for j in range(n+q)) == 0
            g = gcd(*(det(B,cols) for cols in combinations(range(n+q),q)))
            assert g and 2**(2*q)*3**(3*q)%g == 0
            count += 1
    return count

if __name__ == '__main__':
    checks = sum(check(w) for w in product(range(2), repeat=8))
    print('zero-normal: 256 words,', checks, 'scaled kernel and minor gcd checks,',
          checks//5, 'exact first nonzero translation lengths')
