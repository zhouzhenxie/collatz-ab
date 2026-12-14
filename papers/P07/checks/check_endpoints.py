"""Exact finite checks of offset distances, path generators and digit bounds."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt
from collections import Counter

a,b=Q(65,17),Q(211,115)
F=(0,4,7,16,25,34)
K=1955

def val(a):
    assert a
    a=abs(a)
    z=0
    while not a%3:
        a//=3
        z+=1
    return z

def v3(x):
    return val(x.numerator)-val(x.denominator)

cases=pairs=forests=checks=0
for m in range(1,8):
    for word in product('AB',repeat=m):
        J=0
        P=D=1
        t=0
        vertices=[]
        edges=[]
        seen={}
        T=[]
        def add(s,d):
            z=Q(t+D*s,P)
            assert z not in seen
            k=len(vertices)
            vertices.append((z,d,J))
            seen[z]=k
            return k
        for i in range(m+1):
            if i:
                p,t0,d={'A':(81,65,64),'B':(243,211,128)}[w]
                t=p*t+D*t0
                P*=p
                D*=d
                J+=4+(w=='B')
            if not i:
                prev={}
                x=add(a,-5)
                y=add(b,-5)
                edges.append((x,y,'T'))
            else:
                if w=='A':
                    assert Q(t+D*a,P)==vertices[x][0]
                    y0=y
                    y=add(b,J-5)
                    edges.append((y0,y,'T'))
                else:
                    assert Q(t+D*b,P)==vertices[y][0]
                    x0=x
                    x=add(a,J-5)
                    edges.append((x0,x,'T'))
            T.append((x,y))
            for s in F:
                j=add(s,J-v3(4*s-1))
                if i:edges.append((prev[s],j,s))
                prev[s]=j
            if i<m:w=word[i]
        for z,d,f in vertices:
            assert z>=0 and z<=38 and K*3**f%z.denominator==0
            assert f<=d+5
        for (z,d,f),(w,e,g) in combinations(vertices,2):
            assert v3(z-w)==-max(d,e)
            pairs+=1
        for x,y in zip(T,T[1:]):
            assert sum(u==v for u,v in zip(x,y))==1
        cases+=1
        # All generator families for the shorter words.
        if m>5:continue
        for mask in range(1,128):
            allowed={v for k,v in enumerate(F+('T',)) if mask>>k&1}
            q=len(allowed)
            E=[(x,y) for x,y,s in edges if s in allowed]
            E.sort(key=lambda e:vertices[e[1]][1])
            assert len(E)==q*m+('T' in allowed)
            deg=Counter()
            active=set()
            for i,(x,y) in enumerate(E,1):
                deg[x]+=1
                deg[y]+=1
                assert y not in active
                active.update([x,y])
                d=vertices[y][1]
                assert vertices[x][1]<=d and q*(d+5)<=5*i+10*q
                U=sorted([vertices[z][1] for z in active if z!=y],reverse=True)
                for h,h0 in enumerate(U,1):
                    assert q*(d-h0+9)>=4*h
                    checks+=1
            assert max(deg.values())==2 or m==1
            forests+=1

# Small exact rank implementation by valuation separating rows.
def fac(u):
    p=2
    while p*p<=u:
        if not u%p:
            j=0
            while not u%p:u//=p;j+=1
            yield p,j
        p+=1
    if u>1:yield u,1

def rank(rats):
    piv={}
    for x in rats:
        v={p:Q(k) for p,k in fac(x.numerator)}
        v.update((p,-Q(k)) for p,k in fac(x.denominator))
        while v:
            p=max(v)
            if p not in piv:
                piv[p]=v
                break
            u=piv[p]
            r=v[p]/u[p]
            for h,z in u.items():
                v[h]=v.get(h,Q(0))-r*z
                if not v[h]:del v[h]
    return len(piv)

examples=0
for m in range(1,5):
    for word in product('AB',repeat=m):
        maps=[{'A':(81,65,64),'B':(243,211,128)}[w] for w in word]
        P=D=1
        t=0
        for p,t0,d in maps:t=p*t+D*t0;P*=p;D*=d
        X=-t*pow(P,-1,D)%D+D
        xs=[X]
        for p,t0,d in maps:
            z=p*xs[-1]+t0
            assert z%d==0
            xs.append(z//d)
        us=[(x+a)/(x+b) for x in xs]
        vs=[us[0]]+[v/u for u,v in zip(us,us[1:])]
        assert rank(us)==rank(vs)
        examples+=1
print("Ternary distances: words, pairs, forests, gaps, ratio examples",cases,pairs,forests,checks,examples)
