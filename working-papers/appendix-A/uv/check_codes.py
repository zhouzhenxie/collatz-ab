"""Exact arithmetic for the BA two-state code and prefix count."""
from itertools import product
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Enable assertions")

assert 3**1000 < 2**1585
assert 769**769*231**231*2**780 > 1000**1000
for n,c in ((7,60577),(13,39420)):
    assert (c**100000 << (n*10331)) > 100000**100000
assert 60577+39420 < 100000
assert F(10331,100000)*F(1585,1000)*F(4769,1000) < F(781,1000)
A,B=(81,64,4),(243,128,27)
for index,(p,d,t) in enumerate((A,B)):
    x,y=((1,-50),(2,-97))[index]
    assert (t*pow(d,-1,3))%3 == 1-index
    assert (-x*pow(243,-1,d))%d == 5*d//64
    a,c=x*pow(d,-1,243)%243,y*pow(d,-1,81)%81
    assert (a,c)==((19,22),(19,10))[index]
    for z,e in ((1,64),(2,128)):
        assert c-(c+81*(a-z))%e == ((14,-97),(-50,-97))[index][z-1]
    assert -t*pow(p,-1,d)%d == (60,71)[index]
for j in range(32):
    assert (5*3**j-11)%8 == (2,4)[j%2]


def pack(word):
    P=D=1
    T=Z=0
    for p,d,t in word:
        P,D,T,Z=P*p,D*d,T*p+t*D,Z+5*(d//64)*D
    return -T*pow(P,-1,D)%D,Z


pairs = 0
for n in range(8):
    for prefix in product((A,B),repeat=n):
        E = sum(d.bit_length()-1 for p,d,t in prefix)
        J = sum(4+(p==243) for p,d,t in prefix)
        a,b = pack(prefix+(A,B))
        c,d = pack(prefix+(B,A))
        for j in range(16):
            x = (a-c)-3**j*(b-d)
            assert x & -x == 1 << (E+1+(J+j)%2)
            pairs += 1
print('Code prefix valuation tests',pairs)
print('Exponent bounds below 0.781')
