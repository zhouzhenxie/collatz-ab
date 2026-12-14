"""Small exact models of the change of bases and polygon tests."""
from fractions import Fraction as Q
from itertools import product
from math import gcd
def factors(n):
    a={}
    p=2
    while p*p<=n:
        while n%p==0:
            n//=p
            a[p]=a.get(p,0)+1
        p+=1
    if n>1:
        a[n]=1
    return a
def change(a,b):
    A,B=factors(a),factors(b)
    V={(A.get(p,0),B.get(p,0)) for p in set(A)|set(B)}
    rays=set()
    for r,s in V:
        for k in (-1,1):
            x,y=k*s//gcd(r,s),-k*r//gcd(r,s)
            if all(x*i+y*j>=0 for i,j in V):
                rays.add((x,y))
    if len(rays)!=2:
        return None
    (x,y),(z,w)=sorted(rays)
    if x*w-y*z==0:
        return None
    c,d=Q(a)**x*Q(b)**y,Q(a)**z*Q(b)**w
    assert c.denominator==d.denominator==1 and c>1 and d>1
    C,D=set(factors(int(c))),set(factors(int(d)))
    assert C-D and D-C
    for u,v in product(range(-2,3),repeat=2):
        assert c**u*d**v==Q(a)**(x*u+z*v)*Q(b)**(y*u+w*v)
    return c,d
n=k=0
for a,b in product(range(2,35),repeat=2):
    pair=change(a,b)
    if pair is None:
        assert len({a**x for x in range(1,7)} & {b**x for x in range(1,7)})>0
    else:
        n+=1
        k+=gcd(int(pair[0]),int(pair[1]))>1
print('Independent ordered pairs, transformed pairs still sharing primes',n,k)
def dist(x):
    return abs(x-round(x))
seen=polygons=witnesses=shared=0
for A,B in [(6,10),(12,15),(30,42),(18,24),(90,84)]:
    A,B=map(int,change(A,B))
    P=factors(A)
    R=factors(B)
    for eta in [Q(1,3),Q(5,16),Q(1,2),Q(111,257)+Q(1,2**40),Q(17,23)+Q(1,5**60),Q(10**8,3**14)+Q(1,7**140)]:
        sigma=dist(eta)
        labels=set()
        for i,j in product(range(-8,9),repeat=2):
            r=Q(A)**i*Q(B)**j
            if dist(eta*r)<sigma/(8*(A*B)**3):
                z=round(eta*r)/r
                labels.add(z)
                assert abs(eta-z)*r*(A*B)**2<sigma/(8*A*B)
                assert (z*r).denominator==1
        polygons+=len(labels)
        for z in labels-{0,eta}:
            F=factors(z.denominator)
            G=factors(abs(z.numerator))
            assert set(F)<=set(P)|set(R)
            for u in range(-4,7):
                if any(G.get(p,0)-F.get(p,0)+u*P[p]<0 for p in set(P)-set(R)):
                    continue
                v=max(Q(F.get(p,0)-G.get(p,0)-u*P.get(p,0),R[p]) for p in R)
                assert any(G.get(p,0)-F.get(p,0)+u*P.get(p,0)+v*R[p]==0 for p in R)
                vv=-(-v.numerator//v.denominator)
                assert (z*Q(A)**u*Q(B)**vv).denominator==1
                assert (z*Q(A)**u*Q(B)**(vv-1)).denominator!=1
                witnesses+=1
                shared+=v.denominator>1
        for u,v in product(range(-6,7),repeat=2):
            r=Q(A)**u*Q(B)**v
            assert sum((z*r).denominator==1 and abs(eta-z)*r<=sigma/4 for z in labels)<=1
            seen+=1
assert witnesses and k and shared
print('Labels, lattice disjointness tests, vertical witnesses, fractional thresholds',polygons,seen,witnesses,shared)
for C in [2,3,5]:
    for i,j in product(range(1,4),repeat=2):
        for u,v in product(range(-25,26),repeat=2):
            t=i*u+j*v
            if dist(Q(C)**(t-1))>=Q(1,2*C**(i+j+1)):
                assert t<=0 and C**(-t)<=2*C**(i+j)
print('Dependent-base strip tests',27*51**2)
