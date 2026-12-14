"""Finite examples for the periodic ratio construction. No asymptotic test."""
from fractions import Fraction as F
from math import lcm, prod
from check_kernels import legal, s, lam

def multiply_binomial(f, u, v, d):
    result = [0]*(len(f)+d)
    for i, x in enumerate(f):
        result[i] += x*u
        result[i+d] += x*v
    return result

def check(classes):
    # (q, m, c) assigns prime q to the residue class c modulo m.
    period = 2*lcm(*(q*m for q,m,c in classes))
    w = []
    for j in range(period//2):
        chosen = [q for q,m,c in classes if j % m == c]
        assert len(chosen) <= 1
        w.extend((1,0) if chosen and j % chosen[0] == 0 else (0,1))
    least = next(t for t in range(1,period+1)
                 if period % t == 0 and w[t:]+w[:t] == w)
    assert least % (2*prod(q for q,m,c in classes)) == 0
    Q = [-2,0,3]
    for q,m,c in classes:
        Q = multiply_binomial(Q,-2**(m*q),3**(m*q),2*m*q)
    # Check annihilation on all translates modulo the ratio period,
    # after dividing by the initial coordinate of each translate.
    D = len(Q)-1
    b = [0]
    for i in range(period+D+19):
        b.append(b[-1]+w[i%period])
    terms = [(i,x) for i,x in enumerate(Q) if x]
    powers = [s**i for i in range(D+2)]
    for j in range(period):
        assert sum(x*powers[b[j+i]-b[j]] for i,x in terms) == 0
    # The support sets of variations in different assigned coordinates
    # are disjoint even after adjoining their one-step backward shifts.
    exp = [2*b[i]-i for i in range(period)]
    seen = set()
    for q,m,c in classes:
        active = {i for i in range(period)
                  if any(exp[(i+h*(period//q))%period] != exp[i] for h in range(1,q))}
        enlarged = active | {(i-1)%period for i in active}
        assert active and seen.isdisjoint(enlarged)
        seen.update(enlarged)
    # Use a legal positive lift, and compute U directly from affine compositions.
    f = multiply_binomial(Q,-81,64,1)
    z = {i:x*2**b[i]*3**(b[D+1]-b[i]) for i,x in enumerate(f) if x}
    word = [w[i%period] for i in range(D+17)]
    x = legal(word)
    assert sum(c*x[i] for i,c in z.items()) == 0
    assert sum(c*lam**i/s**b[i] for i,c in z.items()) == 0
    # p,t are the slope numerator and translation numerator, sharing denominator d.
    A = {i:(1,0,1) for i in z}
    for k in range(17):
        assert sum(c*F(A[i][1],A[i][0]) for i,c in z.items()) == 0
        if k < 16:
            for i,(p,t,d) in A.items():
                bit = word[i+k]
                a = 81*3**bit
                A[i] = a*p,a*t+(65+146*bit)*d,d*64*2**bit
    return D,least

if __name__ == '__main__':
    cases = [[(3,2,0),(5,2,1)], [(5,3,0),(7,3,2)],
             [(5,2,0),(7,4,1),(11,4,3)]]
    print('period: (annihilator degree, least ratio period)', [check(c) for c in cases])
