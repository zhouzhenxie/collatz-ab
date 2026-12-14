"""Check the finite cutoff and the split-free family with integer arithmetic."""

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

maps = {"A": (81, 64, 4), "B": (243, 128, 27)}


def trace(n, word):
    path = [n]
    for letter in word:
        p, d, t = maps[letter]
        n, rem = divmod(p*n+t, d)
        assert not rem and n > 0
        path.append(n)
    return path


def columns(word):
    # Triangular digit divisions. No floor formula is used in this function.
    incoming = [0]*len(word)
    for j, letter in enumerate(word):
        d = maps[letter][1]
        b = 0
        carries = [0]*(j+1)
        digits = [0]*(j+1)
        for i in range(j, -1, -1):
            p, _, t = maps[word[i]]
            x = t if i == j else incoming[i]-b
            b = -x*pow(p, -1, d) % d
            a, rem = divmod(x+p*b, d)
            assert not rem and 0 <= a < p
            incoming[i], digits[i], carries[i] = a, b, x
        yield tuple(carries), tuple(digits)


def example():
    w = "BBAAABBAABABABBABBABAB"
    path = trace(1052982994484801087098983814732670607431, "B"+w)
    assert path[1:4] == [
        1999022403592239563789477085781554356295,
        3795019094319642296881585405038419598279,
        7204606561872445922986134792377624706108,
    ]
    n = path[1]
    array = list(columns("A"+w))
    F = 1
    for j, a in enumerate(w, 1):
        d = maps[a][1]
        C, digits = array[j]
        assert C[1] == d*((243*n+27)//(d*F))-243*(n//F)
        assert digits[1] == (n//F) % d
        if j == 21:
            assert n < F == 2**131 and d == 64
            assert digits[1] == 0 and C[:2] == (53, 128)
        F *= d
    assert len(w) == 22 and array[22][0][:2] == (35, 0)
    print("First four normalized inputs", *path[:4], sep="\n")
    print("Carry pairs at 21 and 22", array[21][0][:2], array[22][0][:2])


def lift(L):
    # Store the B-run exponent, not the giant integer 128**r.
    z, r, step = 11421, 15, 88
    assert z % 243 == 0 and 4*z < 115*64**2
    assert pow(128, step, 115) == 1
    assert (17*pow(243, r, 32)*z+1) % 32 == 0
    for i in range(5, 6*L):
        modulus = 2**(i+1)
        assert pow(243, step, modulus) == 1 + 2**i
        if (17*pow(243, r, modulus)*z+1) % modulus:
            r += step
        step *= 2
    assert r % 88 == 15 and pow(128, r, 115)*z % 115 == 27
    # Compute the state after B^r at sufficient precision for all A tests.
    modulus = 64**L
    N = (pow(243, r, modulus)*z-27)*pow(115, -1, modulus) % modulus
    for _ in range(L):
        N, rem = divmod(81*N+4, 64)
        assert not rem
        modulus //= 64
        N %= modulus
    return r


def all_odd_costs():
    # Independently derive the incoming top digit and both first-step
    # carries for every permitted exponent pair, allowing either A lift.
    K = 27*pow(128, -1, 243) % 243
    minimum = 10**9
    for E in range(1, 54, 2):
        u = (4-64*K)*pow(2, -6-E, 81) % 81
        x = 64*u % 81
        assert x % 3 == 2
        for J in range(1, 32, 2):
            for N in (60, 124):
                c = (71-N)*pow(3, -J, 128) % 128
                X, Y = u-c, -(243*c % 128)
                minimum = min(minimum, abs(x*Y-0*X))
    assert minimum >= 6
    print("Minimum alternative minor over all odd-cost records", minimum)


if __name__ == "__main__":
    example()
    all_odd_costs()
    samples = [lift(L) for L in (4, 5, 6, 7, 12, 23, 40)]
    assert samples[:3] == [8915911, 1531448263, 101926308807]
    print("First three B-run lengths", *samples[:3])
    print("Checked modular construction through selected L up to 40.")
