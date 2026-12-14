"""Exact stopped tree tests for both lower bounds."""
from collections import Counter

def records(m):
    stack=[('',0,0,0,0)]
    while stack:
        w,H,J,U,T=stack.pop()
        if J>=m:
            yield w,H,J,U,T
            continue
        for f,c in ((4,'A'),(5,'B')):
            d=int(c=='B')
            stack.append((w+c,H+f+2,J+f,U*3**f+(2**H)*d,T*2**(f+2)+3**J*d))
def lift(a,b,T):
    q=1<<T
    a=a%q
    b=b%q
    while a%17: a+=q
    while b%17!=4 or b<=4: b+=q
    return a,b

checked=classes=positive=0
for m in range(1,46):
    rows=list(records(m))
    M=max(len(row[0]) for row in rows)
    assert sum(1<<(M-len(row[0])) for row in rows)==1<<M
    assert sum(2**(len(w)*0) for w,*rest in rows)==len(rows)
    ternary=set()
    binary=set()
    s=(3**m).bit_length()
    top=m+4
    by_cost=Counter()
    for w,H,J,U,T in rows:
        assert m<=J<=top and H*2<=3*top
        assert 115*max(U,T)<=3**J-2**H
        u=U*3**(top-J)
        assert 0<=u<1<<s and u not in binary
        binary.add(u)
        assert T<3**m
        r=-T*pow(2**H,-1,3**m)%(3**m)
        assert r not in ternary
        ternary.add(r)
        by_cost[H]+=1
        for prec in (s,s+50):
            a,b=lift(pow(3**top,-1,1<<(prec+6)),0,prec+6)
            W=a*u+b
            assert W>4 and W%17==4 and a%2
            cost=0
            for c in w+'A'*(prec//6+1):
                if cost>=prec: break
                f=4+(c=='B')
                W,r=divmod(3**f*W-(c=='B'),1<<(f+2))
                assert not r and W>4 and W%17==4
                cost+=f+2
            assert cost>=prec
            positive+=1
        checked+=1
    assert len(rows)<=len(by_cost)*max(by_cost.values())
    classes+=len(by_cost)
print('Stopped words',checked,'cost classes',classes,'finite positive lifts',positive)
