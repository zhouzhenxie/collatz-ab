"""Verify all eight-copy two-trit rows without orbit or dominance pruning.

The input is JSON with three arrays indexed by lexicographically sorted
eight-tuples of offsets. The algorithms here use the counts of offsets
and cyclic subset polynomials built one factor at a time. Python 3.9+.
"""
import json
from functools import lru_cache
from fractions import Fraction as Q
from math import comb, factorial
from pathlib import Path
from sys import argv

if not __debug__:
    raise SystemExit("Run with assertions enabled.")

D = 100000
PARAM = ((52670,47332,60705),(88581,86808,165530),(53860,46141,60678))


def compositions(n, width):
    if width == 1:
        yield (n,)
    else:
        for first in range(n,-1,-1):
            for rest in compositions(n-first,width-1):
                yield (first,)+rest


def subset_polynomial(multiplicities, residues):
    """Coefficient of X^j Z^h in prod(1+X Z^w)^m mod Z^9-1."""
    p = [[1]+[0]*8]
    for m,w in zip(multiplicities,residues):
        for _ in range(m):
            p.append([0]*9)
            for j in range(len(p)-1,0,-1):
                for h in range(9):
                    p[j][(h+w)%9] += p[j-1][h]
    assert all(sum(v)==comb(sum(multiplicities),j) for j,v in enumerate(p))
    return tuple(tuple((h,s) for h,s in enumerate(v) if s) for v in p)


@lru_cache(None)
def choices(a,b):
    """All coefficient histograms. Keep all nine targets, even empty ones."""
    out = []
    left = [(m,subset_polynomial(m,(1,2,4,5,7,8))) for m in compositions(a,6)]
    right = [(m,subset_polynomial(m,(3,6))) for m in compositions(b,2)]
    for m,f in left:
        for n,g in right:
            rows = [[] for _ in range(9)]
            for i,fi in enumerate(f):
                for j,gj in enumerate(g):
                    h = [0]*9
                    for x,v in fi:
                        for y,w in gj:
                            h[(x+y)%9] += v*w
                    assert sum(h)==comb(a,i)*comb(b,j)
                    for r,count in enumerate(h):
                        if count:
                            rows[r].append((i,j,count))
            mult = factorial(a)*factorial(b)
            for t in m+n:
                mult //= factorial(t)
            out.append((mult,rows))
    assert len(out)==comb(a+5,5)*(b+1)
    assert sum(mult for mult,rows in out)==6**a*2**b
    return out


def verify(data):
    states = tuple(compositions(8,5))
    assert len(states)==495 and len(set(states))==495
    # Descending offset counts generate ascending tuples of offsets.
    unpacked = [tuple(i for i,k in enumerate(state) for _ in range(k)) for state in states]
    assert unpacked==sorted(unpacked)
    assert type(data) is list and len(data)==3
    assert all(type(row) is list and len(row)==495 and
               all(type(x) is int and x>0 for x in row) for row in data)
    count = nonempty = labelled = 0
    worst = [Q(0)]*3
    for state in states:
        a,b,c,d,e = state
        coeffs = []
        for witness,(p,q,lam) in zip(data,PARAM):
            weights = dict(zip(states,witness))
            table = {}
            for i in range(a+1):
                for j in range(b+1):
                    dest = (c,d,e+a-i,i+b-j,j)
                    table[i,j] = p**(a+b-i-j)*q**(i+j)*weights[dest]
            coeffs.append((table,D**(a+b)*weights[state],lam))
        for mult,rows in choices(a,b):
            for row in rows:
                count += 1
                nonempty += int(bool(row))
                labelled += mult
                for idx,(table,den,lam) in enumerate(coeffs):
                    num = sum(n*table[i,j] for i,j,n in row)
                    # lambda is charged once per trit, hence twice per row.
                    assert D*D*num <= lam*lam*den, (idx,state,row,num,den)
                    if num*worst[idx].denominator > den*worst[idx].numerator:
                        worst[idx] = Q(num,den)
    assert count==9*comb(8+11-1,11-1)==393822
    assert labelled==9*sum(comb(8-a-b+2,2)*6**a*2**b
                           for a in range(9) for b in range(9-a))
    print(len(states),'states,',count,'rows per vector,',nonempty,'nonempty,',
          labelled,'ordered coefficient assignments with targets')
    for idx,val in enumerate(worst):
        print('Vector',idx+1,'largest squared-factor requirement',val)


def scalars():
    A,B=526689,473312
    scale=10**6
    # pi_A is the zero of P^7-(1-P)^6, strictly increasing on [0,1].
    assert A**7 > (scale-A)**6*scale
    assert (scale-B)**7 < B**6*scale
    for col,(bound,shift) in enumerate(((A,6),(B,7))):
        assert bound*D < PARAM[0][col]*scale
        assert (bound*D)**8*(2**shift)<(PARAM[1][col]*scale)**8
    assert PARAM[0][2]**25 * 2**18 < D**25  # 18/25 = 0.720
    assert PARAM[1][2]**125 < 2**91*D**125  # 91/125 = 0.728
    assert (scale-B)**50000 * 2**46251 > scale**50000  # s < 0.15417
    assert 3**200 < 2**317  # log2(3) < 1.585

def refined_scalars():
    # The same vectors also work for this stricter choice of parameters.
    assert PARAM[0][2]**100000 * 2**72011 < D**100000
    assert PARAM[1][2]**10000 < 2**7271*D**10000
    assert 3**100000 < 2**158497
    scale=10**7
    lo=5266889
    assert lo**7 < (scale-lo)**6*scale
    ln2lo=2*sum(Q(1,(2*j+1)*3**(2*j+1)) for j in range(12))
    s=Q(154163,10**6)
    x=6*s*ln2lo
    assert lo*sum(x**i/factorial(i) for i in range(17)) > scale
    assert 3**100000 > 2**158496
    # The ternary A probability p solves p^5=(1-p)^4.
    left, right = 5385972, 5386000
    assert left**5 < (scale-left)**4*scale
    assert right**5 > (scale-right)**4*scale
    assert right*D <= scale*PARAM[2][0]
    assert (scale-left)*D < scale*PARAM[2][1]
    assert left**62500*3**35203 > scale**62500  # theta < 0.140812
    assert PARAM[2][2]**100000*2**72074 < D**100000
    eps=Q(1,10**6)
    delta, theta = Q(154163,10**6), Q(140812,10**6)
    rho0, rho1 = Q(158496,10**5), Q(158497,10**5)
    alpha,beta,eta = Q(72011,10**5),Q(72710,10**5),Q(72074,10**5)
    w = alpha+beta
    assert w == Q(144721,10**5) and Q(7,5)*Q(17,15)>rho1
    limits = (9681,9789,9912,10038,10167,10300,10437,10577,10720)
    for m,limit in enumerate(limits):
        b = 8-m if m else Q(122,15)
        a = rho1+(m-1)*w if m else 0
        d = (m-1)*w + rho0*(8-m) if m else Q(107,15)*rho0
        if m:
            assert rho0 > (m-1)*(Q(3,2)-w)
            assert (m-1)*w > (m-2)*Q(3,2)
        exponent = (delta*a+theta*b*rho1+eps-(m*alpha+(8-m)*eta)/8)/d
        assert exponent<Q(limit,100000)
        if m==4:
            assert a/d<Q(555,1000) and b*rho1/d<Q(594,1000)
        print("m =",m,"rate <",float(exponent),"<",limit/100000)


def test_crt():
    from itertools import product

    def costs(word):
        h=j=t=0
        for e in word:
            t = 3**(4+e)*t + 2**h*(211 if e else 65)
            h+=6+e
            j+=4+e
        return h,j,t

    def test_numerator(word):
        H,J,t=costs(word)
        h=j=u=0
        for e in reversed(word):
            u += e*2**(H-h-7)*3**j if e else 0
            h += 6+e
            j += 4+e
        assert 17*t == 65*(3**J-2**H)-3888*u
        assert t <= 4*3**J

    count=0
    # Two unequal strings on each side. Include a truncated binary tail.
    for w in product(range(2),repeat=8):
        for c in (3,4,5):
            past, future = w[:c],w[c:]
            test_numerator(w)
            H,J,t=costs(past)
            E,F,u=costs(future)
            for M,K in [(E,J),(E-2,J-1)]:
                B,P=2**M,3**K
                x2=-u*pow(3,-F,B)%B
                x3=t*pow(2,-H,P)%P
                x=x2+B*((x3-x2)*pow(B,-1,P)%P)
                assert x%B==x2 and x%P==x3
                for z in (-3,1,13):
                    hz=0
                    for reverse,word in [(False,future),(True,past[::-1])]:
                        h=j=0
                        for chunk in [word[:2], word[2:]]:
                            a,b,num=costs(chunk[::-1] if reverse else chunk)
                            if reverse:
                                R=K-j
                                hz += num*(z*pow(2,-M-h-a,3**R) % 3**R)*B*3**j
                            else:
                                R=M-h
                                hz -= num*(z*pow(3,-K-j-b,2**R) % 2**R)*P*2**h
                            h+=a
                            j+=b
                    assert (hz-z*x)%(B*P)==0
                    count+=1
    print("CRT Fourier checks",count)


if __name__ == '__main__':
    path=Path(argv[1]) if len(argv)>1 else Path(__file__).with_name('joint_trits.json')
    verify(json.loads(path.read_text(encoding='utf-8')))
    scalars()
    refined_scalars()
    test_crt()
