"""Exact arithmetic regression tests for the run projection estimates."""
from fractions import Fraction as Q
from itertools import product

C = 1955
shift = (65 * 115, 211 * 17)
assert shift[0] - shift[1] == 2**4 * 3**5 == 3888
assert 3**200 < 2**317          # log2(3) < 1.585
assert 3**12 > 2**19            # 4 log2(3) - 6 > 1/3


def valuation(n, p):
    assert n
    i = 0
    while n % p == 0:
        n //= p
        i += 1
    return i


def legal_states(word):
    # Lift a single residue modulo the prefix parity length.
    start, den, mul, cur = 0, 1, 1, 0
    for a in word:
        d, p, residue = 2**(6+a), 3**(4+a), (15, 95)[a]
        digit = (residue - cur) * pow(mul, -1, d) % d
        start += den * digit
        cur = (p * (cur + digit*mul) + (65, 211)[a]) // d
        den *= d
        mul *= p
    states = [start]
    for a in word:
        x = states[-1]
        assert x % 2**(6+a) == (15, 95)[a]
        states.append((3**(4+a) * x + (65, 211)[a]) // 2**(6+a))
    assert states[-1] == cur
    return states


def check_word(word):
    states = legal_states(word)
    # The sampled interval has two legal predecessors and one successor.
    w = word[2:-1]
    n = len(w)
    first = C * states[2] + shift[w[0]]
    last = C * states[-2] + shift[w[-1]]
    if w[0] != word[1]:
        assert valuation(first, 3) == 5
    if w[-1] != word[-1]:
        assert valuation(last, 2) == 4
    e = j = 0
    terms = []
    for i, a in enumerate(w):
        if i and a != w[i-1]:
            terms.append((e, (shift[a] - shift[w[i-1]]) * Q(2**e, 3**j)))
        e += 6 + a
        j += 4 + a
    assert first + sum(t for _, t in terms) == last * Q(2**e, 3**j)
    stop = (216*n+99)//100
    b = 0
    for a in range(384*n//100 + 1):
        while 3**(7*b) < 2**(8*a):
            b += 1
        scale = Q(3**b, 2**a)
        z = scale * (first + sum(t for d,t in terms if d < a))
        assert z.denominator == 1
        assert C*states[2] <= z / scale <= C*(states[2]+4)
        residue = z + scale * sum(t for d,t in terms if a <= d < a+stop)
        assert residue.denominator % 2 and residue.numerator % 2**stop == 0


def checks():
    eps = Q(1, 10**5)
    a, b, g = Q(384,100), Q(216,100), Q(885,1000)
    assert (a-2*eps)*(g-8*eps-a/14) > Q(234,100)
    assert (b+2*eps)*(g+b/14+6*eps) < Q(225,100)
    # exp(.01) <= 1/(1-.01)
    assert Q(100,99) < Q(1011,1000)
    assert 234 > 225 * Q(1011,1000) * Q(102,100)
    assert 2*3888 + 1 < 2**13
    assert Q(102,100)*799 > 800+13
    assert Q(102,100)*800 > 800+1
    assert Q(5,1000)*10**6 > 800+11
    assert Q(5,1000)*500 > 1
    assert 1015 < Q(102,100)*999
    # Possible label size in bits, using F >= 16 and rho < 1.6.
    assert 1000 + 2 + 2*Q(26,10) + Q(15,16) < 1015
    assert Q(127,100)+g+Q(1002,2**60) < b
    assert 2**42 * 2**4 * 1001 < 2**59
    low = Q(925,1000)
    end = (2*low+7*eps)/(6+low)
    head = eps+(low*(1+eps)+7*eps)/6
    assert 1-end > Q(73,100)
    assert low < Q(127,100)*(1-end)
    assert low*(1+head) < Q(127,100)*(1-head)
    for q in product(range(-2, 3), repeat=3):
        if q[0] <= 0:
            continue
        for h in product(range(-3,4), repeat=3):
            k = [q[0]*h[i]-h[0]*q[i] for i in (1,2)]
            assert max(map(abs,k)) <= 12
            for v in ((2,13,41),(7,8,12)):
                dot = lambda entry: sum(x*y for x,y in zip(entry,v))
                assert q[0]*dot(h) - dot((0,*k)) == h[0]*dot(q)
    count = 0
    for size in range(4, 11):
        for word in product(range(2),repeat=size):
            check_word(word)
            count += 1
    assert count == 2032
    print("projection: polygon, heights, digit counts, pivots and 2032 legal words passed")


if __name__ == "__main__":
    checks()
