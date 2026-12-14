"""Exact arithmetic and finite accounting checks. No asymptotic cutoff is assumed."""
from fractions import Fraction as F
from itertools import product

def step(x):
    return (81,64,4) if x=='A' else (243,128,27)

def path(w):
    # Compute the least input by reversing the maps modulo the full radix.
    modulus=1<<sum(6+(x=='B') for x in w)
    n=0
    for x in w[::-1]:
        p,d,c=step(x)
        n=(d*n-c)*pow(p,-1,modulus)%modulus
    J,E,X=[0],[0],[]
    for x in w:
        X.append(127*(115*n+27))
        p,d,c=step(x)
        n,t=divmod(p*n+c,d)
        assert t==0 and n>0
        J.append(J[-1]+4+(x=='B'))
        E.append(E[-1]+6+(x=='B'))
    return J,E,X

def val2(x):
    assert x and x.denominator%2
    u=x.numerator
    return (u & -u).bit_length()-1

def H(w):
    h=0
    d=1
    for x in w:
        p,q,_=step(x)
        h=p*h+d*(x=='A')
        d*=q
    return h

w='B'*39+'A'*102+'B'+('ABAA'+'B'*35)*6+'ABABAB'
J,E,X=path(w)
p=1
depths={j:val2(X[j]-5635*3**(J[j]-J[p])) for j in range(2,len(w))
        if w[j-1:j+1]=='BA' and (E[j]-E[p])%54==21}
points=[j for j,h in depths.items() if h>=7]
assert len(points)==7
tests=diffs=0
for mask in range(1,1<<len(points)):
    A=[x for i,x in enumerate(points) if mask>>i&1]
    U=5635*3**(J[A[0]]-J[p])
    for T in sorted({A[-1]+1,(A[-1]+len(w)+1)//2,len(w)}):
        h=[min(depths[j],E[T]-E[j]) for j in A]
        Z=A+[T]
        R=[F(127*H(w[j:k]),3**(J[k]-J[A[0]])) for j,k in zip(A,Z[1:])]
        V=[sum((1<<(E[z]-E[j]))*r for z,r in zip(A[i:],R[i:]))
            for i,j in enumerate(A)]
        a=h.index(max(h))
        for i,j in enumerate(A):
            assert V[i]==F(127*H(w[j:T]),3**(J[T]-J[A[0]]))
            assert val2(V[i]+U)>=h[i] and val2(R[i])==0
            if i!=a:
                assert val2(V[i]-V[a])>=h[i]
                diffs+=1
        tests+=1
print('Window lists and full-precision differences',tests,diffs)

# Exponent classes for affine increments u*n+6, with constant terms retained.
# The exponents of the chosen representatives are v*n up to constant factors.
def monomials(slopes,t):
    B={0}
    for _ in range(t):
        B|={v+s for v in B for s in slopes}
    return B

blocks=0
for m in range(1,6):
    for slopes in product(range(3),repeat=m):
        inner=monomials(slopes,3)
        all_monos=monomials(slopes,m+3)
        A=[[0]*m for _ in range(m)]
        for i in range(m):
            for k in range(i,m):
                slope=sum(slopes[i:k])
                assert all(v+slope in all_monos for v in inner)
                if slope==0:
                    A[i][k]=1<<(6*(k-i))
        for r in range(m):
            T=[[x-(i!=r)*y for x,y in zip(row,A[r])] for i,row in enumerate(A)]
            # Undo the retained-row subtraction, then verify a unit upper triangle.
            for i in range(m):
                if i!=r:
                    T[i]=[x+y for x,y in zip(T[i],T[r])]
            assert all(T[i][i]==1 and not any(T[i][:i]) for i in range(m))
            blocks+=1
print('Monomial diagonal blocks',blocks)

# Verify ordering, interval clipping and cell smoothing in a finite abstract
# family. The scale cutoffs in the asymptotic argument are not numerical.
from math import comb
import random
rng=random.Random(20261213)
families=chains=gridtests=0
for P in (2,3,4,8,11):
    Q=32*P
    d=Q//(16*P)
    for _ in range(30):
        # Separation is at least Q/(4P) except within pairs.
        x=0
        A=[]
        while x<2*Q:
            x+=rng.randrange(9,29)
            A.append((x,x+rng.randrange(Q//P+1,Q+1)))
            if rng.randrange(2):
                A.append((x+1,x+1+rng.randrange(Q//P+1,Q+1)))
        ans={}
        def extend(k,z,depth):
            global chains
            for u in range(k,len(A)):
                j,v=A[u]
                if j>=z: break
                right=min(z,v)
                ans[depth]=ans.get(depth,0)+right-j
                chains+=1
                extend(u+1,right,depth+1)
        # Use only eight members at a time to keep full subset enumeration small.
        i=rng.randrange(max(1,len(A)-7))
        A=A[i:i+8]
        extend(0,4*Q,1)
        counts=[sum(a<=t<b for a,b in A) for t in range(4*Q)]
        for k in range(1,len(A)+1):
            assert ans.get(k,0)==sum(comb(c,k) for c in counts)
        for a in range(d,len(counts),d):
            assert max(counts[a:a+d])<=min(counts[a-d:a])+2
            gridtests+=1
        families+=1
print('Interval families, chains and adjacent grids',families,chains,gridtests)
