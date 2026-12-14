"""AB depth-thirteen return sieve; Python 3.9+, no external imports."""
from functools import lru_cache
from collections import defaultdict

# (A successor first carry): (h, B successor, first second-row digit, source list)
rows={
 50:(11,(128,1,-3),49,[(128,1,0)]),
 38:(12,(128,-21,-1),59,[(64,2,0),(128,4,0)]),
 57:(12,(128,-2,-1),59,[(64,3,0)])}
src={s+(h,):a for a,(h,B,c,states) in rows.items() for s in states}

@lru_cache(None)
def nxt(s):
    d,x,y=s
    a=x*pow(d,-1,81)%81
    v=y*pow(d,-1,243)%243
    forwd=[]
    for e in (64,128):
        for c in range(e):
            X=a-c
            Y=v-(v+243*c)%e
            if abs(x*Y-y*X)<=5:
                assert 0<=X+(-Y*pow(243,-1,e)%e)<81
                forwd.append(((e,X,Y),c))
    return forwd

def returns(a):
    h,B,c,states=rows[a]
    for s in states:
        assert (B,c) in nxt(s) and ((64,a,0),0) in nxt(s)
        assert (a-B[1])*3**h%64==11
    st=(64,a,0,(h+4)%16)
    seen={st}
    work=[st]
    pred={}
    while work:
        s=work.pop()
        for t,c in nxt(s[:3]):
            t=t+((s[-1]+(4 if t[0]==64 else 5))%16,)
            pred.setdefault(t,[]).append(s)
            if t not in seen:
                seen.add(t);work.append(t)
    possible={src[v] for v in src if v in seen}
    work=[v for v in src if v in seen and src[v]==a]
    pre=set(work)
    while work:
        v=work.pop()
        for t in pred.get(v,[]):
            if t not in pre:
                pre.add(t);work.append(t)
    assert all(v[2]==0 for v in pre)
    return len(seen),sorted(possible),len(pre)

@lru_cache(None)
def alive(st,k):
    return not k or any(alive(t,k-1) for t,c in nxt(st))

def alternatives(a,L):
    # Keep projections of all B branches extendible to depth thirteen.
    mod=1<<L
    def step(st,k,n,P,T,Z):
        if n>=L:
            yield (-T*pow(P,-1,mod))%mod,pow(Z,-1,mod)
            return
        assert k<13
        for t,c in nxt(st):
            if not alive(t,12-k):continue
            p,e,q=(81,6,4) if t[0]==64 else (243,7,27)
            yield from step(t,k+1,n+e,p*P,p*T+(q<<n),Z+(c<<n))
    h,B,c,states=rows[a]
    return set(step(B,1,7,243,27,c))

def references(L):
    mod=1<<L
    def step(n,P,T):
        if n>=L:
            yield (-T*pow(P,-1,mod))%mod
        else:
            yield from step(n+6,81*P,81*T+(4<<n))
            yield from step(n+7,243*P,243*T+(27<<n))
    return set(step(6,81,4))

def logarithm(L):
    # Invert 3**g modulo 2**L in groups of at most ten additional bits.
    mod=1<<L
    base={pow(3,n,64):(n,pow(3,-n,mod)) for n in range(16)}
    assert len(base)==16
    tables=[]
    for i in range(6,L,10):
        size=1<<min(10,L-i)
        tab=[None]*size
        for j in range(size):
            d=j<<(i-2)
            w=pow(3,d,mod)
            assert w%(1<<i)==1 and tab[(w>>i)%size] is None
            tab[(w>>i)%size]=(d,pow(w,-1,mod))
        tables.append((i,size-1,tab))
    def solve(x):
        n,y=base[x%64]
        x=(x*y)%mod
        for i,mask,tab in tables:
            d,y=tab[(x>>i)&mask]
            n+=d;x=(x*y)%mod
        assert x==1 and 0<=n<mod//4
        return n
    return solve

def group(seq,key):
    ans=defaultdict(list)
    for x in seq:ans[key(x)].append(x)
    return ans

def sieve(a,k,L,h,t):
    order=18 if a==57 else 54
    assert min(i for i in range(1,55) if (2**i-1)*a%81==0)==order
    gap=min(g for g in range(1,55) for b in range(g)
            if (6*g+b)%order==0 and (4*g+b)%16==0)
    assert 6*(gap+1)>=L
    M=1<<k
    A=group(references(L), lambda s:s%M)
    B=group(alternatives(a,L),lambda r:(r[0]%M,r[1]%M))
    solve=logarithm(k)
    H=sorted({solve((r-s)*z) for r,z in B for s in A})
    assert all(e%16==rows[a][0] for e in H)
    delta=min(y-x for x,y in zip(H,H[1:]+[(M//4)+H[0]]))
    if k==L:return gap,len(A),len(B),len(H),H[0],delta
    assert 0<h<M//4 and 0<t<M//4
    keys={x for x in H if x<=h}
    pairs=[]
    # Search all forward gaps including those wrapping round the modulus.
    for i,x in enumerate(H):
        j=(i+1)%len(H)
        while j!=i and (H[j]-x)%(M//4)<=t:
            keys.add(x);keys.add(H[j]);pairs.append((x,H[j]))
            j=(j+1)%len(H)
    targets={pow(3,x,M):x for x in keys}
    out=defaultdict(set)
    high=logarithm(L)
    count=0
    for (r,z),Rb in B.items():
        for s,Sa in A.items():
            u=targets.get((r-s)*z%M)
            if u is None:continue
            for r1,z1 in Rb:
                for s1 in Sa:
                    e=high((r1-s1)*z1)
                    assert e%(M//4)==u
                    out[u].add(e)
                    count+=1
    assert set(out)==keys
    Hmin=min(v for vals in out.values() for v in vals)
    Gmin=min((v-u)%(1<<(L-2)) for x,y in pairs for u in out[x] for v in out[y])
    assert Hmin<=h and Gmin<=t
    return gap,len(A),len(B),len(H),Hmin,Gmin,len(keys),len(pairs),count

expected={
 50:((90,90,0,0),(7112,[50,57],864),(25,10571,4,42284,7186950382613320872235,228466632555495424)),
 38:((70,80,10**18,5*10**10),(7112,[38],864),(25,1200,542,593072,129404560758586588,21734174720,2176,49,23994)),
 57:((64,78,2*10**16,5*10**8),(5872,[57],288),(12,642,1594,896506,812545521049740,55443456,4029,73,455645))}
if __name__=='__main__':
    if not __debug__: raise RuntimeError("Use normal Python without -O")
    for a,(params,R,H) in expected.items():
        out=returns(a)
        assert out==R
        result=sieve(a,*params)
        assert result==H
        print("Guard AB",a,params,out,result)
