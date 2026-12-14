"""Additional checks on the possible infinite BA spine."""
from check_exits import graph,reach
from itertools import product

F,R=graph(243,81,8)
U=(64,1,-50)
V=(128,2,-97)
T=(64,1,14)
counts=[0,0,0,0]
for u,S in F.items():
    for a,b in product(S,S):
        if a[0]!=64 or b[0]!=128 or (a[1]-b[1])%8 not in (1,3):
            continue
        Z=reach(F,[a])&reach(R,[u])
        if not Z:
            counts[0]+=1
        elif all(not v[2] for v in Z):
            counts[1]+=1
        elif Z=={T}:
            counts[2]+=1
        else:
            assert Z=={U,V} and u==V and a==U and b==(128,0,-3)
            counts[3]+=1
assert counts==[2,6,1,1]
assert F[U]&{U,V}=={V} and F[V]&{U,V}=={U,V}
print('Empty, zero lower, constant A, two-state',counts)

for r in (81,243):
    Z=set(product((U,V),range(r)))
    def advance(u,c,v):
        d,x,y=u
        e,X,Y=v
        b=y*pow(d,-1,81)%81-Y
        C,t=divmod(c+r*b,e)
        return C,c-t
    for n in range(1,8):
        A={(v,advance(u,c,v)[0]) for u,c in Z for v in F[u]&{U,V}}
        if A==Z:
            break
        Z=A
    print('r, steps to closure, states',r,n-1,sorted(Z))
    assert n<=5
    entries={}
    for u,c in Z:
        for v in F[u]&{U,V}:
            C,z=advance(u,c,v)
            key=u[0],v[0]
            assert entries.setdefault(key,z)==z
    print('Third entries',sorted(entries.items()))
    assert entries[128,64]==(68 if r==81 else 204)
    assert entries[64,128]==(-39 if r==81 else 139)
    assert entries[128,128]==(37 if r==81 else 111)
    delta=U[2]*entries[64,128]-V[2]*entries[128,64]
    print('Minor at A',delta)
    assert delta==(8546 if r==81 else 12838)
