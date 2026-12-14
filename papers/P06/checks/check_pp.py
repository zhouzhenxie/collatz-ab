"""Independent exact local tests for the perfect-power estimates.

No transcendence theorem or asymptotic threshold is inferred by sampling.
"""
from fractions import Fraction
from itertools import product, combinations
from math import gcd, prod

if not __debug__:
    raise SystemExit("Run standard Python without -O.")


def affine(bits):
    P,t,D = 1,0,1
    for odd in bits:
        if odd:
            P,t = 3*P,3*t+D
        D *= 2
    assert 0 <= t <= 3**len(bits)-2**len(bits)
    return P,t,D


def residue(bits):
    P,t,D = affine(bits)
    return -pow(P,-1,D)*t % D


def steps(bits,x):
    values = [x]
    for bit in bits:
        assert x%2 == bit
        x = (3*x+1)//2 if bit else x//2
        values.append(x)
    return values


def blocks(word):
    return tuple(bit for m in word for bit in ((1,)*m+(0,0)))


def check_repeats():
    pairs = ties = signed = 0
    primes = (2,3,5,7)
    common = prod(primes)
    scales = [Fraction(1),Fraction(243,32),Fraction(16,27),Fraction(3**8*2**9)]
    for word in [*product((4,5),repeat=6), (4,)*30, (5,)*30, (4,5)*15]:
        bits = blocks(word)
        cuts = [len(blocks(word[:i])) for i in range(len(word)+1)]
        P = [3**sum(word[:i]) for i in range(len(word)+1)]
        M = 2**len(bits)
        r = residue(bits)
        # The true start is a large lift of either a positive or a negative error.
        for delta in (r,r-M):
            errors = steps(bits,delta)
            true = steps(bits,delta+(2**2100)*(5**common))
            R = max(abs(errors[c]) for c in cuts)
            hit = []
            for i,k in enumerate(cuts):
                Y = true[k]-errors[k]
                assert Y == 2**(2100-k)*P[i]*5**common
                hit.append({p for p in primes if (2100-k)%p==0 and sum(word[:i])%p==0})
            for i,j in combinations(range(len(cuts)),2):
                d = j-i
                assert 11*81**d <= R*64**d
                for p in hit[i]&hit[j]:
                    assert 5*d >= p
                    assert (cuts[j]-cuts[i])%p == sum(word[i:j])%p == 0
                    ties += 1
                signed += int(delta<0)
                pairs += 1

        for alpha in scales:
            h = 1
            while 2**(6*h)*3**(4*h) % alpha.numerator:
                h += 1
            Y0 = 2**2100*5**common
            center = Y0//alpha
            true = steps(bits,center + ((r-center)%M))
            errs = [true[k]-Fraction(Y0*P[i],2**k)/alpha for i,k in enumerate(cuts)]
            assert all(alpha.numerator % eta.denominator == 0 for eta in errs)
            for i,j in combinations(range(len(cuts)),2):
                if j-i <= 2*h:
                    continue
                for k in range(i+h,j-h+1):
                    assert errs[k].denominator == 1
                assert abs(errs[i+h])>=15
                assert 11*Fraction(81,64)**(j-i-2*h) <= abs(errs[j])+4
    print(pairs,"equal normalized pairs,",signed,"with negative errors,",
          ties,"same-prime spacings and",len(scales),"rational scales passed")


def check_distinct():
    count = 0
    for word in product((4,5),repeat=5):
        bits = blocks(word)
        xs = steps(bits,2**1024+residue(bits))
        cuts = [len(blocks(word[:i])) for i in range(len(word)+1)]
        ys = [xs[c]+(-1)**i*(i+1) for i,c in enumerate(cuts)]
        Z = [Fraction(y*2**cuts[i],3**sum(word[:i])) for i,y in enumerate(ys)]
        R = len(ys)
        for i,j in combinations(range(len(ys)),2):
            P,t,D = affine(bits[cuts[i]:cuts[j]])
            diff = D*ys[j]-P*ys[i]
            assert bool(diff) == (Z[i] != Z[j])
            if diff:
                assert abs(diff) <= (4+2*R)*3**(5*(j-i))
                assert diff%gcd(ys[i],ys[j]) == 0
                count += 1
        # Verify the quotient comparison on all pairs of products with repetition.
        vals = sorted(set(u*v for u in Z for v in Z))
        for u,v in combinations(vals,2):
            q = v/u
            assert (q.numerator-q.denominator)**4 < q.denominator**3
    print(count,"distinct-class gcd comparisons and repeated-factor quotient tests passed")


def check_odd():
    count = 0
    for tail in product((0,1),repeat=8):
        bits = (1,)+tail
        X = 2**1536 + residue(bits)
        xs = steps(bits,X)
        odd = [i for i,y in enumerate(xs) if y%2]
        z = [Fraction(xs[i]*2**i,3**sum(bits[:i])) for i in odd]
        assert all(a<b for a,b in zip(z,z[1:]))
        # Compare dyadic upper and lower bounds, then cancel X**97
        # from the exact test (t/(P*X))**100 * X**97 < 1.
        assert all(99*X.bit_length() <= 100*(y.bit_length()-1)
                   and 100*y.bit_length() <= 101*(X.bit_length()-1) for y in xs)
        P,t,_ = affine(bits[:odd[-1]])
        assert z[-1]/z[0]-1 == Fraction(t,P*X)
        assert t**100 < P**100*X**3
        for i,j in combinations(odd,2):
            P,t,D = affine(bits[i:j])
            assert D*xs[j]-P*xs[i] == t > 0
            assert t%gcd(xs[i],xs[j]) == 0
            count += 1
    for s in range(2,16):
        m = s+2
        p = m*(8*m)**(m-1)+1
        L = p//(4*m)
        assert L**m > m*L*p**s and 2*m*L <= p
    print(count,"unrestricted odd-state comparisons and 14 exponent-box tests passed")


if __name__ == '__main__':
    check_repeats()
    check_distinct()
    check_odd()
