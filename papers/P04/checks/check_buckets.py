"""Exact finite arithmetic and indexing tests for signed partitions."""
from fractions import Fraction as F
from itertools import product
from math import comb


def counts(d, r):
    return sum(2**i * comb(d,i) * comb(r,i) for i in range(min(d,r)+1))


def points(d, r):
    for u in product(range(-r,r+1),repeat=d):
        if sum(map(abs,u)) <= r:
            yield u


def compute_bucket(u, assignment, signs):
    return tuple(sum(a*e for a,e,h in zip(u,signs,assignment) if h==i)
                 for i in (0,1))


def verify():
    # Volume ratio, truncations and accumulated digit losses.
    assert F(996,1000)*234 > F(102,100)*225*F(200,199)**2
    assert 2*3*201 < 2**11
    assert F(2,1)*(F(3,8)**10) < F(1,1000)  # exp(1) > 8/3
    assert F(4*401**2,25000**2) < F(3,1000)
    assert F(102,100)*799 > 800+13
    assert F(102,100)*800 > 800+1
    assert F(5*73,100000)*2*10**6 > 800+11
    assert F(5*73,100000)*10**4 > 11
    assert 2*3888+1 < 2**13
    assert 5*2**800 < 2**900-1
    assert 402*4 == 1608
    # Binomial tail and union bounds, with k a multiple of 100.
    assert 5*10**12//8 > 10**11
    assert 2*1608+1 == 3217
    assert 3217*2**8 < 10**6
    assert 2**(100+200+1) < 2**(8*39)
    assert 2**100 * 3217 < 2**200
    for b in range(0,512):
        assert (b+1)*comb(b,b//2)**2 <= 4**b
    for d in range(1,41):
        assert counts(d,200*d+1)*199 <= counts(d,200*d)*200
        assert counts(d,200*d) < 2**(11*d)
        for r in range(1,min(45,200*d+1)):
            assert counts(d,r-1)*201 <= counts(d,r)*200
    trials = 0
    for d in range(1,5):
        vectors = list(points(d,3))
        assert len(vectors) == counts(d,3)
        for assignment in product(range(2),repeat=d):
            for signs in product((-1,1),repeat=d):
                for v in vectors:
                    y = compute_bucket(v,assignment,signs)
                    for i in range(d):
                        label = tuple((i==a)-v[a] for a in range(d))
                        assert sum(label) == 1-sum(v)
                        assert sum(map(abs,label)) <= 4
                        z = compute_bucket(label,assignment,signs)
                        assert all(z[a]+y[a] == signs[i]*(a==assignment[i])
                                   for a in range(2))
                        trials += 1
    print("buckets: exact ball and probability bounds passed,",trials,
          "signed label tests")


if __name__ == "__main__":
    verify()
