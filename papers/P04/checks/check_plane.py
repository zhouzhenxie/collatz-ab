"""Exact checks for the shifted plane construction. Python 3, no packages.

The general inequalities use rational arithmetic. The finite examples solve
the cancellation equations and check the actual transformed input. They do
not certify the asymptotic logarithmic-form bound or its starting threshold.
"""
from fractions import Fraction as F
from itertools import product
from math import gcd, lcm
from random import Random

R0 = F(99,20)  # binary log of retained denominator, per TD
K0 = F(1133,1000)
MIN_T = 512

def constants():
    assert 2**1584 < 3**1000 < 2**1585
    rho_lo,rho_hi=F(1584,1000),F(1585,1000)
    for e,j in [(6,4),(7,5)]:
        assert rho_hi*j/e < K0
        assert rho_lo*j/e - 1 >= F(56,1000)
    # In 2D each integer point occupies an increasing unit square.
    # An E-triangle of intercept 6TD fills at most its 14D enlargement.
    # The W-triangle is contained inside the E-triangle.
    ratio=((6+F(14,MIN_T))*K0/R0)**2-1
    assert ratio < F(91,100)
    assert (6+F(7,MIN_T))*K0/R0 - 1 < F(38,100)
    beta=(6+F(14,MIN_T))*K0/R0
    assert 4+F(1,MIN_T)<3*beta  # clipped U-degree plus the unit square
    assert 13*F(91,100)<12
    assert F(6)*F(1134,1000)/R0-1+F(1,100)<F(1,2)
    # Account separately for the denominator P_V and input multiplier P_U.
    assert (6-R0-1)*MIN_T - 10*rho_hi > 9
    # An omitted prefix has G >= .056(6-4.95)N up to lower order.
    assert (6-R0)*F(56,1000) > F(1,20)
    return ratio

def max_j(T,D=1):
    # Largest integer j with j log_2(3) <= (99/20) TD.
    lo=F(50508,31867)
    hi=F(125743,79335)
    assert 3**31867>2**50508 and 3**79335<2**125743
    assert R0*T*D//lo==R0*T*D//hi
    return R0*T*D//lo

def count_triangle(u,v,bound,cap):
    return sum(1+(bound-i*u)//v for i in range(min(bound//u,cap)+1))

def count_checks():
    total=0
    for D,T in product((1,4,11),(512,575,1024)):
        j=max_j(T,D)
        for r in range(D+1):
            for s in range(r,D+1):
                n=count_triangle(4*D+r,4*D+s,j,3*T)
                b=count_triangle(6*D+r,6*D+s,6*T*D-1,4*T)-n
                assert 100*b<91*n
                u=1+j//(4*D+r)
                w=1+(6*T*D-1)//(6*D+r)-u
                assert 100*w<38*u
                total+=1
    cuts=0
    for D,K in product((20,113,512),(512,640)):
        # Independent of the actual relation between K and D. The
        # area comparison works already for K >= 512 and N >= 512D.
        N=512*D
        j=max_j(N)
        for u in (1,D//10,D//2,D-1):
            for r,s in product((0,u),(0,D)):
                n=count_triangle(4*u+r,4*D+s,j,3*K)
                b=count_triangle(6*u+r,6*D+s,6*N-1,4*K)-n
                assert 100*b<91*n
                cuts+=1
    return total,cuts

def branch(w):
    p,d,t=1,1,0
    for letter in w:
        P,D,T=(81,64,65) if letter=='A' else (243,128,211)
        p,d,t=P*p,D*d,P*t+d*T
    return p,d,t

def valuation(x):
    v=lambda n:(n&-n).bit_length()-1
    assert x
    return v(x.numerator)-v(x.denominator)

def nullspace(rows,n):
    # Sparse echelon reduction over the rationals, using the first free column.
    pivots={}
    for row in rows:
        z={i:F(c) for i,c in row.items() if c}
        while z:
            i=min(z)
            if i not in pivots:
                pivots[i]={j:c/z[i] for j,c in z.items()}
                break
            f=z[i]
            for j,c in pivots[i].items():
                z[j]=z.get(j,0)-c*f
                if not z[j]:
                    del z[j]
    for h in range(n):
        if h in pivots:
            continue
        a=[F(0)]*n
        a[h]=F(1)
        for i in sorted(pivots,reverse=True):
            a[i]=-sum(c*a[j] for j,c in pivots[i].items() if i!=j)
        denom=lcm(*(x.denominator for x in a))
        p=[int(x*denom) for x in a]
        g=gcd(*p)
        yield [x//g for x in p]

def toy(U,V,seq,relation):
    T,D=len(seq),len(V)
    assert len(U)<=D
    N=sum(len((U,V)[bit]) for bit in seq)
    collapse=relation is not None
    p,d,t=branch(U)
    r,h,z=branch(V)
    u,v=F(d,p),F(h,r)
    if collapse:
        # Test nearest-exponent reduction including the a=0 case.
        aa,bb=relation
        f=round(F(4*D+V.count('B'),bb))
        e=round(F(6*D+V.count('B'),bb))
        assert min(e,f)>0
        base=F(2**e,3**f)
        ru,rv=u/base**aa,v/base**bb
        assert ru*base**aa==u and rv*base**bb==v
    P,D0,t0=branch(''.join((U,V)[i] for i in seq))
    x=(-t0*pow(P,-1,D0))%D0
    assert x>0 and (P*x+t0)%D0==0
    end=(P*x+t0)//D0
    state=x
    for i in seq:
        for letter in (U,V)[i]:
            for step in ('OOOOEE' if letter=='A' else 'OOOOOEE'):
                assert state%2 == int(step=='O')
                state=(3*state+1)//2 if step=='O' else state//2
    assert state==end
    Z=(p-d)*x+t
    constant=F((r-h)*t-(p-d)*z,r)
    assert constant
    a=b=0
    fs=[]
    for bit in seq:
        if bit:
            fs.append(((aa*a+bb*b,0),ru**a*rv**b) if collapse else ((a,b),F(1)))
            b+=1
        else:
            a+=1
    value=lambda s:base**s[0] if collapse else u**s[0]*v**s[1]
    fval=sum(c*value(s) for s,c in fs)
    assert Z==constant*fval + u**a*v**b*((p-d)*end+t)
    jmax=max_j(N)
    if collapse:
        E=lambda s:e*s[0]
        J=lambda s:f*s[0]
        points=[(i,0) for i in range(jmax//f+1)]
    else:
        J=lambda s:(4*len(U)+U.count('B'))*s[0]+(4*D+V.count('B'))*s[1]
        E=lambda s:J(s)+2*(len(U)*s[0]+D*s[1])
        points=[(i,j) for i in range(3*T+1) for j in range(T+1)
                if J((i,j))<=jmax]
    coeffs={}
    for i,s in enumerate(points):
        for off,c in fs:
            w=(s[0]+off[0],s[1]+off[1])
            coeffs.setdefault(w,{})[i]=c
    shell=[row for w,row in coeffs.items() if J(w)>jmax and E(w)<6*N]
    assert shell and len(shell)<len(points)
    for co in nullspace(shell,len(points)):
        Pval=sum(c*value(s) for s,c in zip(points,co))
        if not Pval or sum(bool(c) for c in co)<2:
            continue
        low=high=0
        for w,row in coeffs.items():
            c=sum(co[i]*v0 for i,v0 in row.items())
            if J(w)<=jmax:
                low+=c*value(w)
            elif E(w)<6*N:
                assert not c
            else:
                high+=c*value(w)
        if not high:
            continue
        assert low+high==Pval*fval
        y=Z*Pval-constant*low
        assert y==Pval*u**a*v**b*((p-d)*end+t)+constant*high
        mult=lcm(*(c.denominator for s,c in fs))
        assert y and valuation(y*mult)>=6*N
        assert (3**jmax*r*mult)%y.denominator==0
        if not collapse:
            assert max(map(abs,co))<=T**12
        return len(shell)
    return 0

def examples():
    rng=Random(25881)
    total=rows=plane=linear=0
    for U,V in [('A','B'),('AA','AB'),('AB','BB'),('AAB','BBA'),('AB','BA')]:
        for flat in (None,(1,1)):
            if flat is None and U.count('B')==V.count('B'):
                continue
            for n in (12,17,20):
                seq=[rng.randrange(2) for i in range(n-1)]+[1]
                k=toy(U,V,seq,flat)
                if k:
                    total+=1
                    rows+=k
                    linear+=int(bool(flat))
                    plane+=int(not flat)
    for U,V,rel in [('A','BBBA',None),('A','ABBBB',(0,1)),
                    ('AB','ABBA',(1,2)),('AB','ABBB',(1,2)),
                    ('ABA','ABBB',(2,3)), ('AA','BBAA',None)]:
        for size in (12,17,20):
            seq=[rng.randrange(2) for i in range(size-1)]+[1]
            k=toy(U,V,seq,rel)
            if k:
                total+=1
                rows+=k
                linear+=int(rel is not None)
                plane+=int(rel is None)
    assert (total,plane,linear)==(45,18,27)
    return total,plane,linear,rows

if __name__=='__main__':
    print('Upper bound for shell/unknown ratio:',constants())
    print('Exact triangle counts checked:',count_checks())
    print('Nontrivial toy certificates (total, plane, line, shell rows):',examples())
