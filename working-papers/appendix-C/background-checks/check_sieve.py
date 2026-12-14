"""Exact finite identities used by the simultaneous affine sieve."""
from collections import Counter
from itertools import product
from fractions import Fraction as F

def v(n,p):
    assert n
    k=0
    while not n%p:
        n//=p
        k+=1
    return k

def words(p,L):
    q=5-p
    stack=[('',0,0,0,())]
    while stack:
        w,e,f,t,es=stack.pop()
        if e>=L:
            assert e<L+(7 if p==2 else 5)
            assert 0<=115*t<=(q**f-p**e if p==2 else p**e-q**f)
            a,b,r=0,0,0
            for c in reversed(w):
                h=ec(q,c)
                r=p**ec(p,c)*r+q**a*int(c)
                a+=h
                b+=ec(p,c)
            assert (a,b,r)==(f,e,t)
            yield w,e,f,t,es
        else:
            for c in '01':
                h,k=ec(p,c),ec(q,c)
                stack.append((w+c,e+h,f+k,q**k*t+p**e*int(c),es+((e,c,f),)))

def ec(p,c):
    return (6 if p==2 else 4)+int(c)

def verify(p,L):
    q=5-p
    W=list(words(p,L))
    assert len({t*pow(q,-f,p**L)%(p**L) for _,e,f,t,_ in W})==len(W)
    # Exponents on the two primes and the centered discrepancy.
    slopes=[(1,1),(-1,1),(q+1,1),(1,q+1),(q*q*(1+p*q),1),(1,q*q*(1+p*q))]
    slopes=[(a,b) for a,b in slopes if a%p and b%p]
    counts=Counter()
    mass=F(0)
    for w,e,f,t,es in W:
        mass+=F(1,2**len(w))
    assert mass==1
    for A,B in slopes:
        seen={}
        for (u,e,f,t,es),(w,h,j,r,ws) in product(W,repeat=2):
            M=max(f,j)
            R=B*q**(M-j)*r-A*q**(M-f)*t
            assert R%p**L == ((B*r*pow(q,-j,p**L)-A*t*pow(q,-f,p**L))*q**M)%p**L
            other={x:(c,g) for x,c,g in ws}
            starts=set()
            normal,ties,order=[],[],set()
            for x,c,g in es:
                if x in other and other[x][0]==c:
                    d=other[x][1]
                    starts.add(x)
                    if v(B,q)-d==v(A,q)-g:
                        ties.append((x,c))
                        m=max(d,g)
                        y=B*q**(m-d)-A*q**(m-g)
                        if y:
                            order.add(v(y,p))
                    else:
                        normal.append((x,c))
            assert len(order)<=1
            fixed=(tuple((x,c) for x,c,g in es if x not in starts),
                   tuple((x,c) for x,c,g in ws if x not in starts),f,j,e,h)
            # Start positions of defects determine all common intervals.
            # Recover untied pieces once the counts per interval are fixed.
            shape=[]
            for x,c,g in es:
                if x in starts:
                    if shape and shape[-1][1]==x:
                        shape[-1]=(shape[-1][0],x+ec(p,c),shape[-1][2]+1)
                    else:
                        shape.append((x,x+ec(p,c),1))
            key=(fixed,tuple(shape),tuple(ties),R)
            assert key not in seen
            seen[key]=(u,w)
            counts['pair']+=1
            if ties and normal:counts['mixed']+=1
            if ties:counts['tied']+=1
    assert counts['tied']
    # All simultaneous combinations of three common intervals around
    # two equal-cost excursions having offset one and then offset zero.
    from itertools import permutations
    common=sorted(set(map(''.join,permutations('0011'))))
    l=ec(p,'0')
    t=4
    A=1+p**t*q
    B=1
    def shape(w):
        e=f=t=0
        for c in w:
            t=q**ec(q,c)*t+p**e*int(c)
            e+=ec(p,c)
            f+=ec(q,c)
        return e,f,t
    disjoint=set()
    tied_seen=set()
    for left,mid,right in product(common,repeat=3):
        u=left+'0'*(l+1)+mid+'1'*l+right
        w=left+'1'*l+mid+'0'*(l+1)+right
        e,f,t1=shape(u)
        e1,f1,t2=shape(w)
        assert (e,f)==(e1,f1)
        R=B*t2-A*t1
        i=left,right,R
        j=mid,R%(p**(e+t))
        assert i not in disjoint and j not in tied_seen
        disjoint.add(i)
        tied_seen.add(j)
        counts['mixed']+=1
    print('p,L,words,affine samples,tied,mixed:',p,L,len(W),counts['pair'],counts['tied'],counts['mixed'])

assert F(98,700)>F(138,1000)+F(2,10000)+F(1,10**6)
assert 3**200<2**317
assert F(5*317,7*200)-1+F(1,200)<F(138,1000)
assert F(14,7000)>F(2,10000)+F(1,10**7)
verify(2,31)
verify(3,22)
