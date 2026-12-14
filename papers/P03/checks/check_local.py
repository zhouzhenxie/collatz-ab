"""AB splits from a genuine B predecessor."""
from itertools import product
from math import lcm
from functools import lru_cache

@lru_cache(None)
def moves(state):
    d,x,y=state
    u=x*pow(d,-1,81)%81
    v=y*pow(d,-1,243)%243
    out=[]
    for e in (64,128):
        for c in range(e):
            X,Y=u-c,v-(v+243*c)%e
            if abs(x*Y-y*X)<=5:
                out.append(((e,X,Y),c))
    return out

def first():
    for x in range(1,6):
        for d in (64,128):
            u=x*pow(d,-1,81)%81
            for E in range(54):
                if u*pow(2,E+6,81)%81!=31:
                    continue
                for h in range(E%2,16,2):
                    for s,c in moves((d,x,0)):
                        if (3**h*c-(11 if s[0]==128 else -11))%64==0:
                            yield d,x,E,h,s,c

if not __debug__:
    raise RuntimeError("Assertions required.")

F=list(first())
assert F==[(64,1,20,12,(128,-40,-1),59),
           (128,1,21,1,(64,11,-5),39),
           (128,1,21,11,(128,1,-3),49),
           (128,2,20,12,(128,-40,-1),59),
           (64,4,18,12,(128,17,-1),59),
           (128,5,52,12,(128,-52,-1),59)]
loop=(128,1,-3)
leaves=[((64,-12,38),62),((128,-12,38),62),((128,-25,79),75)]
assert set(moves(loop))==set(leaves+[(loop,49)])
assert not any(moves(s) for *_,s,c in F if s!=loop)
assert not any(moves(s) for s,c in leaves)
assert [i for i in range(16) if (-13*3**(11+5*i)-11)%64==0]==[11]
assert not any((13*3**i-11)%64==0 for i in range(16))

def gap(records):
    for g in range(1,26):
        for a,b in product(records,repeat=2):
            i,j= int(a[4][0]==64),int(b[0]==128)
            counts=([i] if i==j else []) if g==1 else range(i+j,g-1+i+j)
            for n in counts:
                if not ((6*g+n+a[2]-b[2])%54 or (4*g+n+a[3]-b[3])%16):
                    return g
assert gap(F)==8 and gap([F[2]])==25
print("Six records, one loop, three leaves, spacing bounds 8 and 25.")

def cost(w):
    return 6*len(w)+w.count("B"),4*len(w)+w.count("B")

def inp(w):
    p,d,t=1,1,0
    for a in w:
        f,m,k=(81,64,4) if a=="A" else (243,128,27)
        t,p,d=f*t+k*d,p*f,d*m
    return -t*pow(p,-1,d)%d

def phase(k,w):
    assert cost(w)[0]>=7*k and w[0]=="A"
    m=2**(7*k)
    goal=127*pow(49,-1,m)*(inp(w)+27*pow(115,-1,m))%m
    h=1
    for i in range(3,7*k):
        if (pow(3,h,m)-goal)%2**(i+1):
            h+=2**(i-2)
    assert pow(3,h,m)==goal and h%16==11
    return h

def realize(k,w,b):
    # r may be huge. Check n and its endpoint in residue arithmetic.
    F="A"*((7*k+7*(b+1)+8)//6+1)+"B"
    e,j=cost(F)
    m=2**(7*k-2)
    r=(phase(k,w)-j)*pow(5,-1,m)%m
    while (7*r+e-21)%54 or not r:
        r+=m
    q=lcm(54,m,88)
    N=inp(F+w)
    target=115*N+27
    z=target*pow(243,-r,4*m)%(4*m)
    z+=4*m*(-z*pow(4*m,-1,243)%243)
    z+=4*m*243*((27*pow(128,-r,115)-z)*pow(4*m*243,-1,115)%115)
    for i in range(7*k,cost(F+w)[0]):
        if (pow(243,r,2**(i+1))*z-target)%2**(i+1):
            r+=q
        q*=2
    assert (7*r+e)%54==21 and (5*r+j)%m==phase(k,w)
    assert 0<z<115*243*4*m and z%243==0 and (pow(128,r,115)*z-27)%115==0
    assert (pow(243,r,2**cost(F+w)[0])*z-target)%2**cost(F+w)[0]==0
    assert 4*z<115*2**(e-7*(b+1))

for k in range(1,6):
    for v in product("AB",repeat=k):
        realize(k,"A"+"".join(v),2)
# The bridge A^13 B^12 has costs 162 and 112. Compare the two phases modulo 32.
U="A"*13+"B"*12
V="AB"
W=U+V+"B"*4
assert cost(U)==(162,112)
assert (phase(26,W)+112-phase(1,V))%32==0
realize(26,W,7)
print("Checked 62 prescribed tails and a simultaneous depth 26/1 example.")
