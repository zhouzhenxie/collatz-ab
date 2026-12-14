"""Exact checks of finite identities in piece.tex and feature.tex.
This checks the algebra, integer estimates and combinatorics, not the
asymptotic applications of the Subspace Theorem.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, prod

@lru_cache(maxsize=None)
def data(w):
    P, D, t = 1, 1, 0
    for ch in w:
        p, d, b = (81,64,65) if ch == 'A' else (243,128,211)
        P, D, t = p*P, d*D, p*t+b*D
    return Q(t, P), Q(D, P), P, D


def v(n,p):
    assert n
    ans=1
    while n%p == 0:
        n//=p
        ans*=p
    return ans


def pabs(x,p):
    return Q(v(x.denominator,p),v(x.numerator,p))


n_cross=0
for L in range(3,9):
    for w in product('AB',repeat=L):
        for i,j in combinations(range(1,L),2):
            U,V,T=w[:i],w[i:j],w[j:]
            x,m,p,_=data(U)
            c2,m2,P2,_=data(V)
            c3,m3,_,_=data(T)
            a,m12,_,_=data(U+V)
            b,_,_,_=data(V+T)
            y=m12*c3
            assert x-y==a-m*b
            assert data(w)[0]==a+y==x+m*b
            assert 0<c3<4 and m12==m*m2
            assert abs(y)*pabs(y,2)*pabs(x,3)==c3/P2
            n_cross+=1
print('Crossing decompositions and three-place products', n_cross)


def determinant(rows):
    mat=[list(map(Q,row)) for row in rows]
    ans=Q(1)
    for c in range(len(mat)):
        if not mat[c][c]:
            swap=next((k for k in range(c+1,len(mat)) if mat[k][c]),None)
            if swap is None:
                return Q(0)
            mat[c],mat[swap]=mat[swap],mat[c]
            ans=-ans
        pivot=mat[c][c]
        ans*=pivot
        for k in range(c+1,len(mat)):
            if not mat[k][c]:
                continue
            scale=mat[k][c]/pivot
            for l in range(c,len(mat)):
                mat[k][l]-=scale*mat[c][l]
    return ans


n_shifts=0
for r in range(1,6):
    # Formal alpha with alpha^r + sum low[i] alpha^i = 0.
    low=[Q((-1)**i*(2*i+1),7) for i in range(r)]
    for k in range(1,7):
        A=[[Q(0)]*(r*k) for _ in range(r*k)]
        for j,i in product(range(k),range(r)):
            vec=[Q(h==i) for h in range(r)]
            for power in range(j+1):
                # X^(j-power) * (-alpha)^power in (X-alpha)^j
                for h,co in enumerate(vec):
                    A[r*(j-power)+h][r*j+i]+=((-1)**power)*comb(j,power)*co
                vec=[(vec[h-1] if h else 0)-vec[-1]*low[h] for h in range(r)]
        assert determinant(A)==1
        # Evaluate the binomial sum at several X in the quotient ring.
        for z in (-2,0,3):
            for i in range(r):
                expected=[Q(h==i) for h in range(r)]
                for j in range(k):
                    col=[sum(A[r*t+h][r*j+i]*z**t for t in range(k)) for h in range(r)]
                    assert col==expected
                    expected=[z*expected[h]-(expected[h-1] if h else 0)+expected[-1]*low[h]
                              for h in range(r)]
        n_shifts+=1
print('Power bases for algebraic shifts',n_shifts)


n_unions=0
intervals=[(i,j) for i in range(6) for j in range(i+1,7)]
def mask(pair):
    a,b=pair
    return 2**b-2**a

for size in range(1,5):
    for family in combinations(intervals,size):
        masks=list(map(mask,family))
        cover=0
        for ones in masks:
            cover |= ones
        more=True
        while more:
            more=False
            for j,one in enumerate(masks):
                other=0
                for k,bits in enumerate(masks):
                    if k!=j:
                        other |= bits
                if other==cover:
                    masks.pop(j)
                    more=True
                    break
        pairs=sorted(ix for ix in family if mask(ix) in masks)
        assert all(j<v for (_,j),(_,v) in zip(pairs,pairs[1:]))
        assert all(j<=u for (_,j),(u,_) in zip(pairs,pairs[2:]))
        assert sum(j-i for i,j in pairs)<=2*6
        a,b=pairs[0][0],pairs[-1][1]
        holes=sum(max(0,u-j) for (_,j),(u,_) in zip(pairs,pairs[1:]))
        assert holes==b-a-cover.bit_count()
        n_unions+=1
print('Minimal interval subfamilies and uncovered letters',n_unions)


n_kernels=0
for t in range(6):
    for seed in range(1,13):
        # Nonzero triangular minor and one extra row.
        A=[[Q(0) if i<j else Q(seed+i+j+1,3**((2*i+j+seed)%5))
            for j in range(t)] for i in range(t+1)]
        cof=[(-1)**i*determinant(A[:i]+A[i+1:]) for i in range(t+1)]
        assert cof[-1]
        for col in zip(*A):
            assert sum(x*y for x,y in zip(cof,col))==0
        H=max([1]+[max(abs(x.numerator),x.denominator) for row in A for x in row])
        assert max(max(abs(x.numerator),x.denominator) for x in cof)<=factorial(t)*H**(t*t)
        n_kernels+=1
print('Signed maximal minors and height bounds',n_kernels)


# The numerical margins in both interval obstructions.
assert 81**3>2*64**3
assert 243**40<128**40*2**37
assert 6*(Q(231,200)-1)==Q(93,100)>Q(37,40)
assert 3**2>2**3
for D in range(1,101):
    assert (4*(2*D+2)-5*D)*Q(3,2)>Q(3,2)
print('Strict numerical margins OK')
