"""All orders through seven for spans below nine and the minimum start at nine."""
from itertools import product
if not __debug__:
    raise ValueError("Assertions must be enabled")

def test():
    stats = []
    for n in range(1, 10):
        pairs = tested = 0
        smallest = None
        for w in product((4, 5), repeat=n):
            p, d, t = 1, 1, 0
            coeffs = [(p, d, t)]
            for k in w:
                u = 3**k
                p, d, t = p*u, d << (k+2), u*t + d*(u - 2**k)
                coeffs.append((p, d, t))
            x = (-t * pow(p, -1, d)) % d
            assert x > 0
            smallest = x if smallest is None else min(smallest, x)
            if n == 9:
                continue
            A = [(a*(d//b), c*(d//b)) for a, b, c in coeffs]
            sums = []

            def add(i, left, u, v):
                if not left:
                    sums.append((u, v))
                    return
                for j in range(i, n+1):
                    add(j, left-1, u+A[j][0], v+A[j][1])
            add(0, 7, 0, 0)
            sums.sort()
            tested += len(sums)
            for i, (a, b) in enumerate(sums):
                j = i + 1
                while j < len(sums):
                    u, v = sums[j]
                    g = u-a
                    assert g > 0
                    if g*x > 28*d:
                        break
                    pairs += 1
                    y, r = divmod(b-v, g)
                    assert r or y < x or (y-x) % d
                    j += 1
        stats.append((n, smallest, tested, pairs))
    assert stats[-1][1] == 1109054555607759 > 28*(1 << 45)
    for row in stats:
        print(*row)
if __name__ == "__main__":
    test()
