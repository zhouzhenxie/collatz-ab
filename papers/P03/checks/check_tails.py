"""Exact finite checks of the stopping projection and temporal accounting."""


def step(x):
    return (81, 64, 4) if x == "A" else (243, 128, 27)


def residue(w, modulus):
    n = 0
    for x in reversed(w):
        p, d, c = step(x)
        n = ((d*n-c)*pow(p, -1, modulus)) % modulus
    return n


def stops(bits, w="", cost=0):
    if cost >= bits:
        assert cost < bits+7
        yield w
        return
    for x in "AB":
        yield from stops(bits, w+x, cost+6+(x=="B"))


def projection(w, bits):
    """The phase residue modulo 2^(bits-2) of an A-initial word."""
    m = 1 << bits
    v = 127*(115*residue(w, m)+27)*pow(5635, -1, m) % m
    assert v % 8 == 3
    g = 1
    for i in range(3, bits):
        if pow(3, g, 2 << i) != v % (2 << i):
            g += 1 << (i-2)
    assert 0 <= g < m//4 and pow(3, g, m) == v
    return g


for k in range(1, 9):
    bits = 7*k
    m = 1 << bits
    # The order test needs only the full and half powers (a 2-group).
    assert pow(3, m//4, m) == 1 != pow(3, m//8, m)
    words = list(stops(bits))
    phases = {projection(w, bits) for w in words if w[0] == "A"}
    print("Depth, stopping words, A-initial classes", k, len(words), len(phases))

# Construct one genuine finite trajectory with several tested marks.
w = "B"+"B"*38+"A"*102+"B"+("ABAA"+"B"*35)*6+"ABABAB"
p = 1
cost = sum(6+(x=="B") for x in w)
n = residue(w, 1 << cost)
assert n > 0
J = [0]
E = [0]
depth = [0]*len(w)
for j, x in enumerate(w):
    if (j > p and w[j-1:j+1] == "BA" and (E[j]-E[p]) % 54 == 21):
        z = 127*(115*n+27)-5635*3**(J[j]-J[p])
        assert z != 0
        depth[j] = ((z & -z).bit_length()-1)//7
    P, D, c = step(x)
    n, remainder = divmod(P*n+c, D)
    assert remainder == 0 and n > 0
    J.append(J[-1]+4+(x=="B"))
    E.append(E[-1]+6+(x=="B"))
hits = [(j,t) for j,t in enumerate(depth) if t]
print("Fixed-root positive depths", hits)
assert len(hits) >= 7 and depth[376] >= 2
for a, N in [(2,375), (100, 260), (375,2), (374, 5)]:
    L = ((20*N-1).bit_length()+6)//7
    assert (1 << (7*L-2)) >= 5*N
    seen = set()
    for j in range(a, a+N):
        if depth[j] >= L:
            i = j
            while E[i]-E[j] < 7*L:
                i += 1
            phase = projection(w[j:i], 7*L)
            assert (J[j]-J[p]-phase) % (1 << (7*L-2)) == 0
            assert w[j:i] not in seen
            seen.add(w[j:i])
    total = sum(sum(j < T <= j+depth[j] for j in range(a,a+N))
                for T in range(a+1,a+N+1))
    truncated = sum(min(depth[j], a+N-j) for j in range(a,a+N))
    assert total == truncated
    print("Window, L, deep count, total", (a,N),L,len(seen),total)
