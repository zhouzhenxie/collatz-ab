"""Exact finite checks of the Hankel order, border and height assertions."""
from fractions import Fraction as F
from itertools import product
from math import gcd, lcm

def ln_bounds(x, k=36):
    x = F(x)
    assert x >= 1
    v = (x-1)/(x+1)
    lo = 2*sum(v**(2*i+1)/(2*i+1) for i in range(k))
    return lo, lo + 2*v**(2*k+1)/((2*k+1)*(1-v*v))

def lg_upper(x):
    return ln_bounds(x)[1]/ln_bounds(2)[0]

def ct(t):
    z = 1/(1+t)
    return lg_upper(2/(1+z)) + t/2*lg_upper(1/(1-z*z))

def constants():
    rlo, rhi = ln_bounds(3)[0]/ln_bounds(2)[1], lg_upper(3)
    t = F(87,1000)
    assert rhi*(1+t)**2/(4*t)+ct(t) < F('5.56')
    assert 13-5*rhi+6*t > F('5.59')
    assert 13-5*rhi > F('5.07518')
    assert 3**204 > 2**323
    K_upper = (6+ct(F(19,100)))/(4*rlo-6)
    assert K_upper < F('18.503') and F('1.087')*K_upper < F('20.12')
    assert 1/(1+K_upper) > F('0.0512769')

def eliminate(mat, width):
    a = [list(map(F, row)) for row in mat]
    row = 0
    for j in range(width):
        p = next((i for i in range(row,len(a)) if a[i][j]), None)
        if p is None:
            continue
        a[p], a[row] = a[row], a[p]
        a[row] = [v/a[row][j] for v in a[row]]
        for i in range(len(a)):
            if i != row and a[i][j]:
                a[i] = [x-a[i][j]*y for x,y in zip(a[i],a[row])]
        row += 1
    return row, a

def normal(a,n):
    # Uses precisely a[0],...,a[2*n-1].
    r,E = eliminate([a[i:i+n+1] for i in range(n)], n)
    if r < n:
        return None
    d = lcm(*(row[n].denominator for row in E))
    f = [int(-row[n]*d) for row in E] + [d]
    assert gcd(*f) == 1
    return f

def mul(a,b):
    c = [F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c[i+j] += x*y
    return c

def eval_at(f,x):
    return sum(t*x**i for i,t in enumerate(f))

def check_word(w):
    nmax = len(w)
    # Lift the least positive input of the specified parity word.
    x = 0
    p, c, d = 1, 0, 1
    b = [0]
    for e in w:
        den, num, con = ((64,81,65),(128,243,211))[e]
        x += d*(((15+80*e-(p*x+c)//d)*pow(p,-1,den))%den)
        p,c,d = num*p,num*c+con*d,d*den
        assert (p*x+c)%d == 0
        b.append(b[-1]+e)
    s, lam = F(2,3), F(81,64)
    a = [s**b[i]*(195+16*e) for i,e in enumerate(w)]
    y = [x]
    for i,e in enumerate(w):
        y.append(lam*(y[-1]+a[i]/243))
        assert (y[-1]/s**b[i+1]).denominator == 1
    orders = {}
    for n in range(nmax//2+1):
        q = normal(a,n)
        if not q:
            continue
        P = [sum(q[i]*a[i-1-j] for i in range(j+1,n+1)) for j in range(n)]
        T = lambda ls,j: sum(f*ls[i+j] for i,f in enumerate(q))
        u = T(y,0)
        assert u == x*eval_at(q,lam) + lam*eval_at(P,lam)/243
        L = next((i for i in range(nmax-n) if T(a,i)), nmax-n)
        assert L >= n and T(y,L) == lam**L*u
        assert (F(3**b[n]*u,2**(6*L+b[L]))).denominator == 1
        if u:
            assert (n+1)*(x+4)*max(map(abs,q))*lam**n*3**b[n] >= 2**(6*L+b[L])
        else:
            assert 4*s**b[L]*sum(map(abs,q))*2**(6*n) >= lam**L*x
        orders[n] = (q,P,u,L)
    ls = list(orders)
    for n,m in zip(ls,ls[1:]):
        q,p,u,L = orders[n]
        Q,P,U,_ = orders[m]
        assert L == m-1 and (u or U)
        diff = [i-j for i,j in zip(mul(Q,p),mul(q,P))]
        assert diff[0] and not any(diff[1:])
    for N in range(1,nmax+1):
        r = N//2
        R,_ = eliminate([a[i:i+r+1] for i in range(N-r)],r+1)
        n = max(t for t in ls if 2*t-1 <= N)
        m = orders[n][-1]+1
        assert R == max(n,N+1-m)
    return len(ls)-1

if __name__ == '__main__':
    constants()
    pairs = sum(check_word(w) for w in product(range(2),repeat=10))
    print('normal: rational log bounds, 1024 legal lifts, 10240 prefix ranks,',
          pairs,'adjacent nonsingular pairs')
