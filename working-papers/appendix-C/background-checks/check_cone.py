"""Small arithmetic checks for the simultaneous overlap estimates."""
from fractions import Fraction as F
from itertools import product

assert (4 - 64 * 27 * pow(128, -1, 81)) % 81 == 31
assert [i for i in range(54) if 50 * pow(2, 6+i, 81) % 81 == 31] == [21]
assert [h for h in range(16)
        if (127 * (115 * 60 + 27) - 115 * 49 * 3**h) % 64 == 0] == [11]
for modulus in (16, 32):
    pairs = [(g,c) for g in range(1, 40) for c in range(g+1)
             if not ((6*g+c) % 54 or (4*g+c) % modulus)]
    print("Gap modulus", modulus, "pairs", pairs)
    assert pairs == ([(25,12), (36,0), (39,36)] if modulus == 16 else [(39,36)])
assert F(2560, 127 * 2**182) < F(1, 2**177)

# Check the transformed translation formulas and unique ternary order.
count = 0
for k in range(1, 11):
    for tail in product("AB", repeat=k-1):
        P = D = 1
        t = H = 0
        for x in ("A",)+tail:
            p,d,a = (81,64,4) if x=="A" else (243,128,27)
            t,H,P,D = p*t+D*a, p*H+D*(x=="A"), p*P, d*D
            if x=="A":
                after = P
        assert 115*t+27*D-27*P==H
        assert H%2 and 17*H<=P<=81*H
        assert H%(P//after)==0 and H%(3*P//after)!=0
        count += 1
print("Checked affine translations",count)
