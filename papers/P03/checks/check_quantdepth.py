"""Finite checks of exponent merging, special-scale bookkeeping and costs.
The numerical checks do not locate any exceptional subspaces or cutoffs.
"""
from itertools import product
from fractions import Fraction

# Three disjoint bands permit a simultaneous choice for any two integers.
bands = 0
for p in (2, 3, 5, 11, 23):
    Q=p**16
    values={1,Q}
    for i in (3,5,7,9):
        values.update(Q//p**i+d for d in (-1,0,1))
    for left,right in product(values,repeat=2):
        good=[d for d in (3,5,7) if not any(
            Q//p**(d+2)<x<=Q//p**d for x in (left,right))]
        assert good
        bands+=1
print("Two-gap band choices",bands)

# Classes have common slope and fixed offsets. Representatives are chosen
# by least degree and then lexicographically, so membership is nested.
def split(i,remaining,prefix=()):
    if i==1:
        yield prefix+(remaining,)
        return
    for k in range(remaining+1):
        yield from split(i-1,remaining-k,prefix+(k,))

def dot(x,y):
    return sum(u*v for u,v in zip(x,y))

def det(M):
    if len(M)==1:
        return M[0][0]
    return sum((-1)**j*a*det([x[:j]+x[j+1:] for x in M[1:]])
               for j,a in enumerate(M[0]) if a)

tested=diagonal=reduced=negative=0
for m in (2,3,4):
    t=m+2
    terms=[M for k in range(t+1) for M in split(m,k)]
    for slopes in product(range(1,4),repeat=m):
        offsets=tuple((i+1)**2 for i in range(m))
        reps={}
        for M in terms:
            reps.setdefault(dot(slopes,M),M)
        assert len(reps)<len(terms)
        inner=[M for M in reps.values() if sum(M)<=t-m]
        for M in inner:
            u=dot(slopes,M)
            for i in range(m):
                for z in range(i,m):
                    expanded=tuple(v+int(i<=l<z) for l,v in enumerate(M))
                    v=dot(slopes,expanded)
                    R=reps[v]
                    assert (z==i and R==M) or (z>i and v>u)
                    c=dot(offsets,expanded)-dot(offsets,R)
                    if R!=expanded:
                        reduced+=1
                    if c<0:
                        negative+=1
                    for Q in (137,1009):
                        original=Q*v+dot(offsets,expanded)
                        assert original==Q*dot(slopes,R)+dot(offsets,R)+c
                        assert original>=Q*u+dot(offsets,M)
                    tested+=1
            for b in range(m):
                matrix=[[int(i==j)-int(i!=b and j==b)
                         for j in range(m)] for i in range(m)]
                assert det(matrix)==1
                diagonal+=1
assert reduced and negative
print("Monomial shifts, reductions, negative offsets and diagonal blocks",
      tested,reduced,negative,diagonal)

def v2(x):
    assert x
    return (x&-x).bit_length()-1

# Nontrivial integral relations generated exactly, including ties involving
# negative coefficients. Check the identity forced by any tied pair.
ties=0
for a,b,c in product(range(1,9), repeat=3):
    for u,v in product((1,3,4,11),repeat=2):
        exps=(a,b,c)
        coeff=(u<<c,v<<c,-((u<<a)+(v<<b)))
        assert sum(x<<e for x,e in zip(coeff,exps))==0
        vals=[v2(x)+e for x,e in zip(coeff,exps)]
        pair=[i for i in range(3) if vals[i]==min(vals)]
        assert len(pair)>=2
        i,j=pair[:2]
        assert exps[i]-exps[j]==v2(coeff[j])-v2(coeff[i])
        ties+=1
print("Binary ties forcing constant differences",ties)

# Conservative constants for normalized array rounding and list dimensions.
roundings=0
for A in (2,5,10,100):
    eps=Fraction(1,A**4)
    for n in range(2,A+1):
        step=eps/(6*n)
        assert -n-Fraction(1,A**3)+3*n*step <= -n-eps
        assert -2*n+3*n*step <= -n-eps
        assert 2*n/step<=12*A**6
        roundings+=1
print("Rounding dimension checks",roundings)

# All-position variant. Positive depth requires odd X. A starts have
# a common residue modulo 64, hence the exponent gap is a multiple of 16.
def X(n):
    return 127*(115*n+27)

assert all(X(60+64*k)%64==X(60)%64 and X(60+64*k)%2 for k in range(128))
assert all(X(71+128*k)%2==0 for k in range(128))
assert min(k for k in range(1,65) if pow(3,k,64)==1)==16
short=[(k,r) for k in range(1,7) for r in range(k+1) if (4*k+r)%16==0]
assert short==[(4,0)]
assert Fraction(17,81)*Fraction(81,64)**7>1
assert sum(Fraction(64,81)**i/81 for i in range(4))==(1-Fraction(64,81)**4)/17
assert Fraction(81,64)**4-1>1
print("All-position short gap and B count",short)
