"""Finite checks of the rational cycle construction, not of asymptotic bounds."""
from fractions import Fraction
from itertools import product
from math import gcd

if not __debug__:
    raise SystemExit('Enable Python assertions.')

def affine(word):
    P,D,t=1,1,0
    for u in word:
        if u:
            P*=3
            t=t*3+D
        D*=2
    return P,D,t

def check():
    words=0
    points=set()
    for d in range(1,9):
        for digits in product([0,1],repeat=d-1):
            word=(1,)+digits
            P,D,t=affine(word)
            x=Fraction(t,D-P)
            b,c=x.denominator,x.numerator
            points.add(x)
            assert gcd(b,6)==1 and (D-P)%b==0
            phi=sum(gcd(j,b)==1 for j in range(1,b+1))
            p=next(q for q in [2,3,5,7,11,13,17,19] if phi%q)
            K=p*(d*4+30)
            z=1 if b==1 else pow(-c*pow(2,-K,b),pow(p,-1,phi),b)
            assert (c+2**K*z**p)%b==0 and 1<=z<=b
            y=(c+2**K*z**p)//b
            ys=[]
            for j in range(2*p+1):
                assert b*y-c==2**(K-j*d)*P**j*z**p
                if j%p==0:
                    assert b*y-c==(2**((K-j*d)//p)*P**(j//p)*z)**p>1
                    ys.append(y)
                for u in word:
                    assert y%2==u
                    y=(y*(1+2*u)+u)//2
            assert len(set(ys))==3
            words+=1
    assert (words,len(points))==(255,236)
    print('Verified',words,'odd-initial words and',len(points),'rational periodic points.')

if __name__=='__main__':
    check()
