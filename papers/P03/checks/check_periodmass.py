"""Finite exact checks for the periodic comparison and overlap proof."""
from fractions import Fraction as F
from itertools import product
from math import gcd

K=F(127,17)
PARAM={"A":(81,64,127),"B":(243,128,0)}

def v(x,p):
    a,b=x.numerator,x.denominator
    assert a and b%p
    z=0
    while a%p==0:
        a//=p
        z+=1
    return z

def comparison(w):
    a,b=F(1),F(0)
    for t in w:
        P,D,h=PARAM[t]
        a,b=P*a/D,(P*b-h)/D
    return b/(1-a)

def words(n):
    for word in product("AB",repeat=n):
        yield "".join(word)

nphase=nstep=nback=0
for n in range(1,10):
    for w in words(n):
        z=comparison(w)
        assert 0<=z<=K and gcd(z.denominator,6)==1
        assert z.denominator<=3**(5*n)
        assert (z==0)==("A" not in w)
        b=z
        nphase+=1
        for i,t in enumerate(w):
            P,D,h=PARAM[t]
            c=(P*b-h)/D
            assert c==comparison(w[i+1:]+w[:i+1])
            assert c.denominator==b.denominator
            if b>0 and t=="B": assert v(c,3)==5+v(b,3)
            for s,(p,d,u) in PARAM.items():
                prev=(d*c+u)/p
                assert 0<=prev<=K and prev.denominator%2
                assert (prev.denominator%3!=0)==(s==t)
                if s==t: assert prev==b
                nback+=1
            b=c
            nstep+=1
        assert b==z
print("Periodic phases, steps and reverse tests",nphase,nstep,nback)

# All small admissible comparisons over three letters, coalesced at the
# beginning of the overlap. Rational height bound 200 includes noncycles.
Dmax=200
counts=0
for n in range(1,4):
    for w in words(n):
        P,D,H=1,1,0
        for t in w:
            p,d,u=PARAM[t]
            P,D,H=p*P,d*D,p*H+u*D
        A=[]
        for d in range(1,Dmax+1):
            if gcd(d,6)!=1:continue
            a0=(d*H*pow(P,-1,D))%D
            for a in range(a0,int(d*K)+1,D):
                if gcd(a,d)!=1:continue
                r=F(a,d)
                c=(P*r-H)/D
                if 0<=c<=K:
                    assert c.denominator==d
                    A.append(r)
        if A:
            z=A[0]
            for r in A[1:]:
                assert v(r-z,2)>=D.bit_length()-1
                assert D<=K*Dmax**2
                counts+=1
print("Admissible rational overlap comparisons",counts)
g=F(5*1584963,1000000)-7
assert 3**1000000 < 2**1584963
assert g/(6+g)<F(1336,10000)
