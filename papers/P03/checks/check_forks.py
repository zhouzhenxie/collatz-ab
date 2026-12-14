"""Check the enlarged branching thresholds and the weighted exit graph."""
from collections import defaultdict, Counter
from check_small import graph

def reach(G, start):
    S=set(start)
    queue=list(S)
    for u in queue:
        for v in G[u]:
            if v not in S:
                S.add(v)
                queue.append(v)
    return S

def verify(p,q,K):
    _,G=graph(p,q,K)
    S=set(G)|{v for V in G.values() for v in V}
    for _ in range(12):
        S={v for u in S for v in G.get(u,())} & {u for u in S if S.intersection(G.get(u,()))}
    H={u:S.intersection(G[u]) for u in S}
    # Fixed point with a predecessor and a successor at each vertex.
    assert set.union(*H.values())==S and all(H.values())
    rev=defaultdict(set)
    back=defaultdict(set)
    F=[]
    for u,V in H.items():
        for v in V:
            rev[v].add(u)
            for h in range(16):
                back[v,(h+(4 if v[0]==64 else 5))%16].add((u,h))
        for a in V:
            for b in V:
                if a[0]>=b[0]: continue
                for h in range(16):
                    if (pow(3,h,64)*(a[1]-b[1])-11)%64==0:
                        F.append((u,a,b,h))
    R=reach(back,[(u,h) for u,a,b,h in F])
    def deterministic(Z):
        return all(len({v[0] for v in H[u]&Z})==len(H[u]&Z) for u in Z)
    sizes=[]
    for u,a,b,h in sorted(F):
        assert (b,(h+5)%16) not in R
        Z=reach(H,[a]) & reach(rev,[u])
        assert deterministic(Z)
        if p==81:
            assert all(v[2]==0 for v in Z)
        print('fork and return size',u,a,b,h,len(Z))
        sizes.append(len(Z))
    E=reach(H,[b for u,a,b,h in F])
    data=len(H),sum(map(len,H.values())),len(F),len(R),len(E)
    print(p,q,K,data)
    if p==243:
        assert data==(824,1389,10,3508,12) and deterministic(E)
        return
    assert data==(469,695,4,2040,53)
    w={64:3917,128:3348}
    assert all(a**625*d**141>=10000**625 for d,a in w.items())
    f=dict.fromkeys(E,10**6)
    for _ in range(141):
        f={u:(9999+sum(w[v[0]]*f[v] for v in H[u]))//10000 for u in E}
    print('Exit maximum',max(f.values()))
    assert max(f.values())==999580

if __name__=='__main__':
    verify(81,243,5)
    verify(243,81,8)
