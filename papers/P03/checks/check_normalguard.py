"""One full Euler tour and every depth-one phase, using exact residue tests."""
from collections import Counter
N=27*32*8
def step(u,a):
    i,x=divmod(u,8)
    e,j=divmod(i,32)
    cost=4+(x>>2)
    return ((((e+cost+2)%27)*32+(j+cost)%32)*8+((2*x+a)%8))

def circuit():
    stack=[0]; path=[]
    d=[2]*N
    while stack:
        u=stack[-1]
        if d[u]:
            d[u]-=1
            stack.append(step(u,d[u]))
        else:
            path.append(stack.pop())
    assert len(path)==2*N+1 and path[0]==path[-1]
    return path[::-1]

def run():
    cycle=circuit()
    letters=[(u%8)>>2 for u in cycle[:-1]]
    letters+=letters[:3]
    C=Counter();H=Counter()
    E=J=0
    phases=[]
    for i,u in enumerate(cycle[:-1]):
        x=4*letters[i]+2*letters[i+1]+letters[i+2]
        assert u==((E%27)*32+J%32)*8+x
        C[(u,letters[i+3])]+=1
        E+=6+letters[i]
        J+=4+letters[i]
        # Depth one at the A following a B. A determines n mod 64;
        # AA and AB distinguish the two lifts modulo 128.
        if letters[i:i+2]==[1,0]:
            n=(64*(71 if letters[i+2] else 60)-4)*pow(81,-1,128)%128
            exponent=next(h for h in range(32)
                if (127*(115*n+27)-115*49*3**h)%128==0)
            assert exponent%2
            H[( (E-21)%27,(J-exponent)%32 )]+=1
            phases.append((E,J,n))
    assert len(C)==2*N and set(C.values())=={1}
    assert len(H)==27*32 and set(H.values())=={4}
    assert 2*N//4==27*128
    for e0,j0 in H:
        # Lift the first cost to mod 54 with the same parity as j0.
        e=e0 if (e0-j0)%2==0 else e0+27
        count=sum((E-e)%54==21 and
                  (127*(115*n+27)-115*49*pow(3,(J-j0)%32,128))%128==0
                  for E,J,n in phases)
        assert count==4
    assert 27*127==3429
    print('Euler windows',len(C),'target phases',len(H),'hits per phase',4)
if __name__=='__main__':
    if not __debug__:raise ValueError('Enable Python assertions')
    run()
