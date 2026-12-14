"""Small exact, deterministic regression checks for Sections 2--4. Python 3.9+."""
from collections import defaultdict
from functools import cache
from fractions import Fraction as Q
from itertools import product, combinations, combinations_with_replacement
from math import prod, gcd, lcm

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def gap():
    # Exact symbolic evaluation for distinct translations, a repeated slope
    # and a non-integral slope. No theorem-based cutoff on spacing words here.
    letters=((Q(2),Q(1)),(Q(2),Q(-1)),(Q(3,2),Q(1,2)))
    @cache
    def affine(w):
        a,b=1,0
        for i in w:
            p,t=letters[i]
            a,b=p*a,p*b+t
        return a,b
    def records(c,U):
        if len(c)==1:
            if abs(c[0])<=U:
                yield (),c[0],0
            return
        V=U+abs(c[0])
        for tail,y,k in records(c[1:],V):
            if y==0:
                if abs(c[0])<=U:
                    yield (None,)+tail,c[0],k
                continue
            todo=[(i,) for i in range(3)]
            while todo:
                w=todo.pop()
                a,b=affine(w)
                if a*abs(y)>V:
                    continue
                todo.extend(w+(i,) for i in range(3))
                if abs(c[0]+a*y)<=U:
                    yield (w,)+tail,c[0]+a*y,k+b*y
    ws=[w for n in range(1,4) for w in product(range(3),repeat=n)]
    N=0
    for c,U in [((2,-1,-2,1),0),((3,-2,1),0),((1,-2,1),1),((Q(3,2),-1),1),((1,),0),((1,),1)]:
        templ=list(records(c,U))
        matching={}
        for slots,y,k in templ:
            for item in product(*[ws if w is None else [w] for w in slots]):
                assert item not in matching
                matching[item]=(y,k)
        if c==(2,-1,-2,1):
            assert {k for t,y,k in templ if t[1] is None}=={-2,0,2}
            assert any(t[1] is not None for t,y,k in templ)
        for item in product(ws,repeat=len(c)-1):
            N+=1
            a,b=1,0
            y,k=c[0],0
            for v,w in zip(c[1:],item):
                p,t=affine(w)
                a,b=p*a,p*b+t
                y+=v*a
                k+=v*b
            assert matching.get(item)==((y,k) if abs(y)<=U else None)
    print("Gap templates vs direct affine evaluation, tuples",N)

def swaps():
    cases=terms=collisions=0
    for pairs,max_r in [(((2,1,2),(3,1,5)),6),(((3,2,1),(3,2,-3)),6),
                        (((3,2,1),(5,1,-1)),6),(((7,1,1),(5,3,1)),5)]:
        H=min(p+d for p,d,t in pairs)
        assert all(gcd(p,v)==1 for p,d,t in pairs for u,v,w in pairs)
        for r in range(max_r+1):
            for w in product(pairs,repeat=r):
                cases+=1
                den=prod(d for _,d,_ in w)
                A,C=[den],[0]
                for p,d,t in w:
                    assert p*A[-1]%d==0 and (p*C[-1]+t*den)%d==0
                    A.append(p*A[-1]//d)
                    C.append((p*C[-1]+t*den)//d)
                predicted={}
                for i,j in combinations(range(r),2):
                    p,d,t=w[i]
                    if p+d!=H or w[j][:2]!=(p,d):
                        continue
                    vec=[0]*(r+1)
                    vec[i]+=p
                    vec[i+1]-=d
                    vec[j]-=p
                    vec[j+1]+=d
                    predicted[tuple(vec)]=w[j][2]-t
                seen={}
                for h in range(1,H+1):
                    table=defaultdict(list)
                    for v in combinations_with_replacement(range(r+1),h):
                        terms+=1
                        a=sum(A[i] for i in v)
                        for u in table[a]:
                            assert h==H
                            vec=tuple(u.count(i)-v.count(i) for i in range(r+1))
                            assert vec in predicted
                            assert dot(vec,C)==predicted[vec]*den
                            seen[vec]=predicted[vec]
                            collisions+=1
                        table[a].append(v)
                assert seen==predicted
    print("Direct equal-length multiset search, words",cases,"multisets",terms,"critical pairs",collisions)

def exact_net(P,U):
    # Compare the stated DP with all possible signed orderings and groupings
    # for each fixed set of type totals, including every mixed-sign ordering.
    R=range(len(P))
    a=[p-d for p,d in P]
    up,un=[tuple(max(0,s*u) for u in U) for s in (1,-1)]
    W=dot(a,up)
    assert W==dot(a,un)>0
    D=sum(max(P[i][1] for i in R if z[i]) for z in (up,un))
    allowance=D-2*min(d for p,d in P)
    @cache
    def F(z,v):
        if not any(z):
            return v
        return min(max(v-P[i][0]*k,0)+F(z[:i]+(z[i]-k,)+z[i+1:],P[i][1]*k)
                   for i in R for k in range(1,z[i]+1))
    count=0
    def walk(z,carry,mass):
        nonlocal count
        if not any(z):
            count+=1
            return mass+max(carry,0)
        best=10**9
        for j,n in enumerate(z):
            p,d=P[j%len(P)]
            for k in range(1,n+1):
                t=k if j<len(P) else -k
                best=min(best,walk(z[:j]+(n-k,)+z[j+1:],-d*t,mass+max(carry+p*t,0)))
        return best
    ans=10**9
    for w in product(*(range(allowance//x+1) for x in a)):
        if dot(a,w)>allowance:
            continue
        x,y=[tuple(v[i]+w[i] for i in R) for v in (up,un)]
        brute=walk(x+y,0,0)
        assert brute==dot(a,x)+F(x,0)+F(y,0)
        ans=min(ans,brute)
    if len(P)==2:
        g=gcd(*a)
        q=U[0]*g//a[1]
        assert ans==lcm(*a)*abs(q)+sum(d for p,d in P)
    return count

def nets():
    n=k=0
    for P in [((3,2),(5,3)),((5,3),(3,1)),((5,1),(7,1)),
              ((3,2),(5,2)),((3,2),(5,2),(3,1)),((3,2),(4,3),(3,1)),
              ((2,1),(3,2),(4,2)),((4,1),(5,2),(7,2))]:
        for U in product(range(-4,5),repeat=len(P)):
            if 0<sum(map(abs,U))<=5 and dot([p-d for p,d in P],U)==0:
                k+=exact_net(P,U)
                n+=1
    print("Net counts checked",n,"signed chains examined",k)
    for P,w,ks,expected in [
            (((101,100),(103,100),(101,1)),[0,0,0,2,1,2],[1,1,1,1,-1,-1],105),
            (((81,64),(243,128)),[0]*115+[1]*17,[1]*115+[-1]*17,2147)]:
        c=[0]*(len(w)+1)
        for i,(s,f) in enumerate(zip(w,ks)):
            p,d=P[s]
            c[i]+=p*f
            c[i+1]-=d*f
        assert sum(c)==0 and sum(max(t,0) for t in c)==expected
        if expected==105:
            assert c==[101,1,1,1,-104,-1,1]
        else:
            assert -sum((65,211)[s]*f for s,f in zip(w,ks))==-3888
    print("Three-type witness mass 105 and Collatz witness mass 2147, defect -3888 confirmed")
if __name__=="__main__":
    gap()
    swaps()
    nets()
