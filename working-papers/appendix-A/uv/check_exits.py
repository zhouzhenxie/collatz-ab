"""Independent reverse graphs for AB5 and BA8, including the two BA exits."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError('Keep assertions enabled.')


def graph(p,q,K):
    # Recover possible preceding states from target (e,X,Y).
    D=(64,128)
    F,R=defaultdict(set),defaultdict(set)
    for e in D:
        for Y in range(1-e,q):
            b=-Y*pow(q,-1,e)%e
            for X in range(-b,p-b):
                for d in D:
                    for x in range(d*(X+b)%p,-d,-p):
                        if X:
                            h=x*Y if X>0 else -x*Y
                            L=max(1-d,-((K-h)//abs(X)))
                            H=min(q-1,(h+K)//abs(X))
                        elif abs(x*Y)<=K:
                            L,H=1-d,q-1
                        else:
                            continue
                        for y in range(L,H+1):
                            if not 0<=x+(-y*pow(q,-1,d)%d)<p:
                                continue
                            if not 0<=y*pow(d,-1,q)%q-Y<e:
                                continue
                            F[d,x,y].add((e,X,Y))
                            R[e,X,Y].add((d,x,y))
    # Compute k-step endpoints in the two directions independently.
    L=H=set(F)|set(R)
    for _ in range(12):
        L={v for u in L for v in F.get(u,())}
        H={u for v in H for u in R.get(v,())}
    S=L&H
    return {u:F[u]&S for u in S},{u:R[u]&S for u in S}


def reach(G,targets):
    found=set()
    todo=list(targets)
    while todo:
        v=todo.pop()
        if v not in found:
            found.add(v)
            todo.extend(G[v]-found)
    return found


def check(p,q,K):
    F,R=graph(p,q,K)
    forks=[]
    for u,S in F.items():
        A={v for v in S if v[0]==64}
        for a,b,h in product(A,S-A,range(16)):
            if ((a[1]-b[1])*3**h-11)%64==0:
                forks.append((u,a,b,h))
    starts={(u,h) for u,a,b,h in forks}
    before={ (v,h):{(u,(h-4-int(v[0]==128))%16) for u in R[v]}
             for v in F for h in range(16)}
    back=reach(before,starts)
    for u,a,b,h in forks:
        assert (b,(h+5)%16) not in back
        path=reach(F,[a])&reach(R,[u])
        for v in path:
            assert len({w[0] for w in F[v]&path})==len(F[v]&path)
    states=reach(F,[b for u,a,b,h in forks])
    summary=len(F),sum(map(len,F.values())),len(forks),len(back),len(states)
    print('p q K, vertices edges forks reverse lifted closure B closure',p,q,K,*summary)
    if p==81:
        assert summary==(469,695,4,2040,53)
        assert {u[1] for u,a,b,h in forks}=={1,2,3,4}
        v={s:10**6 for s in states}
        for _ in range(141):
            v={s:(9999+sum((3917 if t[0]==64 else 3348)*v[t] for t in F[s]))//10000
               for s in states}
        assert max(v.values())==999580
        assert all(w**625*2**(141*e)>=10000**625 for w,e in [(3917,6),(3348,7)])
        print('AB weighted maximum',max(v.values()))
        return
    assert summary==(824,1389,10,3508,12)
    assert all(len({v[0] for v in F[u]})==len(F[u]) for u in states)
    exits={(128,-11,-1),(128,8,-1),(128,0,-3)}
    assert {b for u,a,b,h in forks}==exits
    zero={(64,0,0),(128,0,0)}
    assert all(F[u]==zero for u in zero|{(128,0,-3)})
    short=[(128,-11,-1),(128,-51,-4),(64,116,9)]
    long=[(128,8,-1),(128,-3,1),(128,-16,3),(128,-18,3),(128,-7,1),(128,6,-1)]
    for path,loop,x,size in [(short,1,38,324),(long,0,57,108)]:
        for u,v in zip(path,path[1:]+[path[loop]]):
            assert F[u]=={v}
        sel=[(u,a) for u,a,b,h in forks if b==path[0]]
        assert len(sel)==2 and {a for _,a in sel}=={(64,x,0)}
        within=reach(F,[(64,x,0)])&reach(R,[u for u,a in sel])
        assert len(within)==size and all(not s[2] for s in within)
        print('BA deterministic exit, A successor, return region',path[0],x,size)
    lo,hi=Q(27,115),Q(4,17)
    for m in (lo,(128*Q(2699,11491)+27)/243):
        assert (4+64*lo)/81-m>Q(1,18000)
        assert hi-m<Q(1,1900)
        assert m.denominator<=2792313
        print('Absolute B input',m)
    assert (2**42-1)%115 and (2**13-1)%11491


if __name__=='__main__':
    check(81,243,5)
    check(243,81,8)
    print('OK')
