"""Exact checks for the three-string estimate on odd progressions."""
from fractions import Fraction as F
from collections import Counter, defaultdict
from itertools import product

def power_lt(x, y):
    """Check x < 2**y with no floating-point arithmetic."""
    x,y=F(x),F(y)
    return x.numerator**y.denominator < x.denominator**y.denominator*F(2)**y.numerator

lo,hi=F(154,1000),F(1542,10000)
bot=[F(5270,10000),F(4736,10000)]
top=[F(52661,100000),F(47323,100000)]
assert sum(bot)>1>sum(top)
for i in range(2):
    assert power_lt(bot[i],-(6+i)*lo)
    assert power_lt(1/top[i],(6+i)*hi)
beta2,beta4=F(22,100),F(31,100)
assert power_lt(F(1000,512),12*lo-4*beta2)
assert power_lt(F(1000,481),14*lo-5*beta2)
assert 512+481<1000
z=F(9,10)
assert power_lt(1+4*z+z*z,24*lo-4*beta4)
assert power_lt(1/(z*z),4*lo-beta4)
assert 2**19<3**12 and 3**200<2**317
beta=(beta2+beta4)/2
assert beta==F(265,1000)
assert beta-(hi+F(1,1000))*F(317,200)>F(19,1000)
assert F(17,1000)/16000>F(1,10**6)
assert F(17,1000)*F(3,5)>F(1,100)
assert F(317,200)*F(3,5)<1

# First/last in each of the three regions differ enough to contradict
# the persistence of a single witness. The weakest lower bound is at
# B=40L; use L>=100000 throughout these numerical checks.
L=100000
B=40*L
assert F(2,3)*F(15849,10000)*(B-F(B,19)-14)>B
assert 3**10000>2**15849
assert F(16000*L,7600)>F(3,2)*(L+4)
assert (F(1,1000)-2*F(4,10000))*L>2  # ceil(Q^eta)^2 < Q^.001
assert 2*F(4,10000)*L>9 and 371<2**9

def costs(w):
    E=J=U=0
    for a in w:
        U=3**(4+a)*U+2**E*a
        E+=6+a
        J+=4+a
    return E,J,U

total=pairs=0
energies={(0,0):1}
for n in range(1,11):
    groups=defaultdict(list)
    for w in product(range(2),repeat=n):
        E,J,U=costs(w)
        assert E==6*n+sum(w) and J==4*n+sum(w)
        assert 0<=115*U<=3**J-2**E
        assert (U*pow(3,-J,4))%4==3*w[0]
        groups[sum(w)].append(U)
        total+=1
    for d,v in groups.items():
        assert len({x%(2**(6*n+d)) for x in v})==len(v)
        counts=Counter(x+y for x in v for y in v)
        pairs+=len(v)**2
        D=sum(t*t for t in counts.values())
        energies[n,d]=D
        A=energies.get((n-1,d),0)
        B=energies.get((n-1,d-1),0)
        assert 0<=D-A-B and (D-A-B)**2<=16*A*B
        assert D*z**(2*d)<=(1+4*z+z*z)**n

phases=0
for R,j,J,k in product((8,11,14),range(7),range(4,10),(1,3,7,37,-5)):
    D=2**R
    P=3**J
    for h in range(27):
        u=h*k*pow(3,-j,D)%D
        w=-u*pow(D,-1,P)%P
        assert (u+D*w)%P==0
        assert (u+D*w)//P%D==h*k*pow(3,-j-J,D)%D
        phases+=1
print("AP bound: exact parameter and spacing inequalities passed.")
print("AP counts: words, ordered sums, shapes, Fourier phases",total,pairs,len(energies)-1,phases)
