"""Checks of the fixed-distance construction."""
def bridge(l):
    M = 1 << (7*l)
    h = 1
    target = -127*pow(49*1955, -1, M) % M
    for e in range(3,7*l):
        if (pow(3,h,M) - target) % (1 << (e+1)):
            h += 1 << (e-2)
    m = M//4
    r = h*pow(5,-1,m)%m
    while (7*r-21)%54:
        r += m
    assert pow(3,5*r,M) == target and 0 < r <= 27*m
    if l == 1:
        g,c = 39,36
    else:
        g = (m+4)//5
        g += (-m//2-g)%27
        c = m-4*g
        assert m <= 5*g < m+135
    assert 2 <= c <= g and (4*g+c)%m == 0 and (6*g+c)%54 == 0
    for i in range(6):
        F = (4*g+c)*i + 5*r
        E = (6*g+c)*i + 7*r
        assert E%54 == 21
        assert (127*(-4*115*pow(17,-1,M)+27)-5635*pow(3,F,M))%M == 0
    return g,c,r

for l in range(1,33):
    g,c,r = bridge(l)
    if l<=3:
        print("distance, period, B count, final B run",l,g,c,r)

g,c,r = bridge(1)
U = 'B'*(c-1)+'A'*(g-c)+'B'
for z in range(g):
    w = 'B'*(1+z)+U*3+'B'*r+'AA'
    P,D,t = 1,1,0
    for letter in w:
        p,d,b = (81,64,4) if letter=='A' else (243,128,27)
        t,P,D = p*t+D*b,p*P,d*D
    n = -t*pow(P,-1,D)%D
    J=E=0
    exponents=[]
    for i,letter in enumerate(w):
        if i in [1+z+a*g for a in range(4)]:
            assert w[i-1:i+1]=='BB'
            exponents.append((J,E))
        if i==len(w)-2:
            for F,e in exponents:
                assert (E-e)%54==21
                assert (127*(115*n+27)-5635*pow(3,J-F,128))%128==0
        p,d,b = (81,64,4) if letter=='A' else (243,128,27)
        n,rem=divmod(p*n+b,d)
        assert rem==0 and n>0
        J+=4+(letter=='B')
        E+=6+(letter=='B')
    assert len(exponents)==4
print("Checked 32 distances and 39 finite realizations.")
