"""The small-minor graphs, generated in the forward direction."""
from collections import Counter
from math import gcd
if not __debug__:
    raise SystemExit("Enable Python assertions.")
def A(p,d,x):
    return x*pow(d,-1,p)%p
def B(p,d,x):
    return -x*pow(p,-1,d)%d
def graph(p,q,K):
    N=0
    G={}
    for d in (64,128):
        pairs=[(y,B(q,d,y),A(q,d,y)) for y in range(1-d,q)]
        for x in range(1-d,p):
            u=A(p,d,x)
            for y,b,v in pairs:
                if not 0<=x+b<p:continue
                N+=1
                S=[]
                for e in (64,128):
                    for c in range(e):
                        X=u-c
                        Y=v-(v+q*c)%e
                        if abs(x*Y-X*y)<=K:
                            assert X+B(q,e,Y)==u and 0<=v-Y<e
                            assert -e<X<p and -e<Y<q
                            S.append((e,X,Y))
                if S:G[d,x,y]=S
    return N,G
def cyclic(G):
    # Tarjan's algorithm. Missing keys have no successors.
    low={}
    disc={}
    path=[]
    active=set()
    def visit(u):
        low[u]=disc[u]=len(disc)
        path.append(u)
        active.add(u)
        for v in G.get(u,[]):
            if v not in disc:
                yield from visit(v)
                low[u]=min(low[u],low[v])
            elif v in active:
                low[u]=min(low[u],disc[v])
        if low[u]==disc[u]:
            H=set()
            while True:
                v=path.pop()
                H.add(v)
                active.remove(v)
                if v==u:break
            if len(H)>1 or u in G.get(u,[]):yield H
    for u in G:
        if u not in disc:yield from visit(u)
def verify(p,q,K):
    N,G=graph(p,q,K)
    counts=Counter()
    cycles=Counter()
    branch=0
    for S in cyclic(G):
        V={u:[v for v in G[u] if v in S] for u in S}
        if all(y==0 for d,x,y in S):
            counts[0]+=1
            continue
        if all(len(L)==1 for L in V.values()):
            u=min(S)
            P=D=1
            T=0
            w=''
            for _ in range(len(S)):
                d=u[0]
                w+='A' if d==64 else 'B'
                r,t=(81,4) if d==64 else (243,27)
                T=r*T+t*D
                P*=r
                D*=d
                u=V[u][0]
            assert u==min(S)
            f=(P-D)//gcd(T,P-D)
            assert (D-1)%f!=0,(w,f)
            counts[len(S)]+=1
            cycles[min(w[i:]+w[:i] for i in range(len(w)))]+=1
            continue
        branch+=1
        assert (p,q)==(243,81) and len(S)==4 and sum(map(len,V.values()))==5
        transitions=set()
        for (d,x,y),targets in V.items():
            h=x+B(q,d,y)
            k=A(p,d,x)
            b=B(p,d,x)
            assert x==y and h%16==k%16==0
            s,t=h//16,k//16
            assert d*t==s+15*b
            assert all(k==X+B(q,e,Y) for e,X,Y in targets)
            assert (x,y)==(d*16*t-p*b,d*16*t-q*(3*b))
            transitions.add((s,d,t))
        assert transitions=={(1,64,4),(1,128,2),(2,128,4),(4,64,1)}
    print('Row numerators, bound, vertices and edges',p,q,K,N,sum(map(len,G.values())))
    print('Zero components, circuits of lengths 1 to 4, other components',*[counts[x] for x in range(5)],branch)
    print('Circuit words up to rotation',sorted(cycles.items()))
    assert [counts[x] for x in range(5)]+[branch]==([5,190,11,1,1,0] if p==81 else [6,190,13,0,0,1])
    assert N==(54756 if p==81 else 85536)
    assert sum(map(len,G.values()))==(9278 if p==81 else 9595)
    assert max(counts)<=4
if __name__=='__main__':
    verify(81,243,3)
    verify(243,81,2)

def intervals(G):
    Z={u for u in G if not u[2]}
    X={v for u in Z for v in G[u] if v[2]}
    a=[]
    for _ in range(3):
        a.append(len(X))
        X={v for u in X for v in G.get(u,[])}
    assert a==[200,6,0]
    print('Zero departures',a)
    T=Z
    layers=[]
    for _ in range(4):
        T={u for u in G if u[2] and T.intersection(G[u])}
        layers.append(T)
    assert list(map(len,layers))==[362,77,2,0]
    tot=[len(set.union(*layers[i:])) for i in range(4)]
    assert tot==[368,79,2,0]
    print('Arrivals',tot)
    H={u:[v for v in G[u] if v[2]] for u in G if u[2]}
    X={v for u in H for v in H[u]}
    for _ in range(2):X={v for u in X for v in H.get(u,[])}
    Y={u for u in H if H[u]}
    Y={u for u in Y if any(v in Y for v in H[u])}
    M=X&Y
    assert (len(X),len(Y),len(M))==(737,1341,267)
    print('Two-sided extension',len(X),len(Y),len(M))
    def special(u):return u in {(64,52,52),(64,-35,-35),(128,-35,-35),(128,-70,-70)}
    assert sum(map(special,M))==4
    W={(u, '') for u in M}
    for n in range(4):
        assert all(special(u)==special(v) for u in M for v in H[u] if v in M)
        if n<3:W={(v,w+('A' if u[0]==64 else 'B')) for u,w in W for v in H[u] if v in M}
    M4={(w+('A' if u[0]==64 else 'B'),special(u)) for u,w in W}
    assert not any(w=='BAAB' for w,f in M4)
    for w in ['AABB','ABBA','BBAA']:assert (w,True) in M4 and (w,False) not in M4

def last(p,q,K,G,expected):
    O={(64,0,0),(128,0,0)}
    M=O
    counts=[]
    for n in range(3):
        M={u for u in G if any(v in M and abs(u[1]*v[2]-u[2]*v[1])<=K for v in G[u])}
        if n==0:M-=O
        counts.append(len(M))
    assert counts==expected
    print('Last pair',p,q,K,counts)

if __name__=='__main__':
    _,G=graph(81,243,3)
    last(81,243,2,G,[354,363,0])
    _,G=graph(243,81,2)
    intervals(G)
    last(243,81,2,G,[350,73,0])
    _,G=graph(243,243,5)
    last(243,243,5,G,[354,499,0])
