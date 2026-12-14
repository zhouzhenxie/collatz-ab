"""Check the AB split table, lifted digits and the side-branch congruence."""
from itertools import product
from check_small import graph

def verify_graph():
    _, G = graph(81,243,5)
    H = set(G) | {v for L in G.values() for v in L}
    for _ in range(12):
        H = {v for u in H for v in G.get(u,())} & {
            u for u in H if H.intersection(G.get(u,()))}
    forks = []
    for u in H:
        for a,b in product(H.intersection(G[u]),repeat=2):
            if a[0] >= b[0]:
                continue
            for h in range(16):
                if (pow(3,h,64)*(a[1]-b[1])-11)%64:
                    continue
                n = [t for t in range(9)
                     if any((4-64*t-a[1]*pow(2,e,9))%9==0
                            for e in range(h%2,6,2))]
                forks.append((u,a,b,h,n))
    assert len(forks)==4
    assert H.intersection(G[128,1,-3])=={(128,1,-3)}
    for u,a,b,h,n in sorted(forks):
        print(u,a,b,h,n)
        assert a[2]==u[2]==0
        assert n=={50:[0,3,6],38:[2,5,8],57:[1]}[a[1]]
    assert (pow(2,20,81),pow(2,47,81))==(31,50)
    assert all(pow(2,i,81)!=1 for i in range(1,54)) and pow(2,54,81)==1
    assert (4-64*27*pow(128,-1,81))%81==31
    for c in (0,93):
        a,h=divmod(81*79+50,128)
        C,t=divmod(243*h+c,128)
        assert (a,C,50-h,c-t)==(50,93,1,-3)
    assert 81*79-50*127==49

def data(w):
    P,D,T=1,1,0
    for x in w:
        p,d,t=(81,64,4) if x=='A' else (243,128,27)
        T,P,D=p*T+D*t,p*P,d*D
    return P,D,T,-T*pow(P,-1,D)%D

def verify_congruence():
    # Least finite starts give a direct test without an infinite realization.
    checked=0
    for letters in product('AB',repeat=7):
        U='B'+''.join(letters)
        p,d,t,n=data(U)
        N=(n*p+t)//d
        a=(4-64*n)*pow(64*d,-1,81)%81
        c=data('A'+U)[3]
        assert 81*c+4-64*n==64*d*a
        for tail in product('AB',repeat=3):
            W='B'+''.join(tail)
            _,M,_,r=data(W)
            z=((r-N)*pow(p,-1,M)-a)*pow(81,-1,M)%M
            assert data('A'+U+W)[3]==c+64*d*z
            checked+=1
    print("Finite prefix tests",checked)

if __name__=='__main__':
    verify_graph()
    verify_congruence()
