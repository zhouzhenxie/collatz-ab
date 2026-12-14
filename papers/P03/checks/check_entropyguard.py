"""Exact arithmetic for the fixed-clock mixing and entropy constants."""
from fractions import Fraction as Q
D=18000
def clock():
    # Tick one unit of ternary exponent; denominator doubles each time.
    p=[0]*135
    p[0]=1
    rows=[]
    for t in range(1,D+1):
        a=[]
        for j in range(27):
            i=5*j
            z=p[i-30]
            a.extend((2*p[i+1],2*p[i+2],2*p[i+3],2*p[i+4]+z,p[i-35]))
        p=a
        if D-t in range(5):
            rows.append([x<<(D-t) for x in p])
    M=1<<D
    assert all(sum(p)==M for p in rows)
    # Compare every pair of starting countdowns and every relative phase.
    worst=max(sum(abs(a-b) for a,b in zip(p,q[i:]+q[:i]))
              for p in rows for q in rows for i in range(0,135,5))
    assert 1000*worst<335*2*M
    print('Clock counts', len(rows)**2*27, 'TV millionths ceiling', -((-10**6*worst)//(2*M)))

def constants():
    # ln(2)<.694 follows from the first six Taylor terms of exp(.694)
    u=Q(694,1000)
    y=z=Q(1)
    for k in range(1,6):
        y*=u/k
        z+=y
    assert z>2
    assert 5*D*u/2<(266*Q(665,1000))**2
    # TV of a block of L labels, relative to fair conditional on its clock.
    # For k=13, L=1+ceil(91/6)=17.
    assert 2*u/2<Q(84,100)**2 and 17*u/2<Q(243,100)**2
    H=2*266+4*(Q(84,100)+Q(243,100))
    assert H**2*Q(3,10**6)<Q(95,100)**2
    assert Q(4,3)**5>4
    # Sparse-set inequality, a <= 2.5e6*d and comparison probability <= 2**21*d.
    C=2500000
    assert (Q(8,9)*C-5)**2>266**2*27*C
    assert 4*2**21>Q(10,9)*C
    assert (4*2**21-Q(10,9)*C)**2>266**2*27*C
    print('Depth 13 defect constant',H,'squared times 3e-6',H**2*Q(3,10**6))
if __name__=='__main__':
    if not __debug__: raise ValueError("Require Python without -O")
    clock()
    constants()
