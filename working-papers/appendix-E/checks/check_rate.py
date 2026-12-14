"""Exact finite checks for the basis-weight and dyadic estimates.
No exceptional scales or asymptotic thresholds are inferred from data.
"""
from fractions import Fraction as F
from itertools import combinations
from random import Random

rng = Random(122813)
def det(rows):
    if not rows:
        return 1
    return sum((-1)**j*v*det([r[:j]+r[j+1:] for r in rows[1:]])
               for j,v in enumerate(rows[0]) if v)
def bases(cols,d):
    return [I for I in combinations(range(len(cols)),d)
            if det([cols[i] for i in I])]
def weight(vals,seq):
    return sum(vals[j] for j in seq)
def ceil_grid(v,k):
    return F(-(-v*k//1),k)
count = eligible = 0
for R in (2,3,4):
    m = 2*R+2
    for case in range(100):
        d = rng.randrange(2,5)
        cols = [tuple(rng.randrange(-2,3) for _ in range(d)) for _ in range(m)]
        x = [F(i//d) for i in range(m)]
        if x[-1]>R:
            continue
        y = [F(rng.randrange(1,R*7+1),7) for i in range(m)]
        x = [xx+F(1,400) for xx in x]
        order = sorted(range(m),key=lambda i:x[i]+y[i])
        cols,x,y = ([s[i] for i in order] for s in (cols,x,y))
        I = bases(cols,d)
        if not I or not all(any({j for j in range(m) if x[i]==x[j]} <= set(t)
                            for t in I) for i in range(m)):
            continue
        eligible += 1
        J = bases([tuple(a-b for a,b in zip(u,cols[-1])) for u in cols[:-1]]+[cols[-1]],d)
        z = [-x[i]-y[i]-1 for i in range(m-1)]+[F(0)]
        bound = x[-1]+y[-1]+1
        lo,hi = min(weight(x,t) for t in I),max(weight(x,t) for t in I)
        assert hi-lo >= m-d
        w = lo+min(weight(y,t) for t in I)+min(weight(z,t) for t in J)
        assert w <= bound-d-(hi-lo)
        # Split both finite columns in two fractional parts.
        h,k = 5,500*m*m
        arr = [[ceil_grid(f*v,k) for v in col] for col,f in
               ((x,F(1,3)),(x,F(2,3)),(y,F(1,5)),(y,F(4,5)))]
        arr.append([ceil_grid(v+F(1,16**m),k) for v in z])
        total = sum(map(sum,arr))
        assert 0 <= total-(bound-m) <= F(1,50*m)
        assert total <= -F(1,2)
        w1 = sum(min(weight(col,t) for t in choices) for col,choices in zip(arr,[I]*4+[J]))
        assert w1-F(d,m)*total <= (m-d)*(F(200*R+101,100*m)-1+F(1,10*m))+F(1,50*m) < 0
        count += sum(len(t) for t in [I,J])
assert eligible > 100
print('Independent strip samples, basis occurrences',eligible,count)
for k in range(1,81):
    M=2**k
    assert sum(F(2,2**j) for j in range(k+1)) < 4
    assert (4*M)*2**(k-1) >= 2*M
    assert 16*2**(k-1)*M <= 64*M*M
    assert 2**(2*k+6)==64*M*M
print('Dyadic classes and scale ratios',80)
def changes(a):
    return ((a^(a>>1)) & ((1<<(a.bit_length()-1))-1)).bit_count()
for M in (32,128,512,2048,8192):
    z=3**M
    total=0
    for j in range(M):
        lead=z>>(z.bit_length()-M//2)
        c=changes(lead)
        if j<3:
            s=bin(lead)[2:]
            assert c==sum(a!=b for a,b in zip(s,s[1:]))
        total+=c
        z*=3
    assert z==3**(2*M) and 0<total<=M*(M//2-1)
    print('Binary powers of three, M, leading bits, changes, pairs', M, M//2,total,M*(M//2-1))
