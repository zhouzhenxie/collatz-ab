"""Exact finite inequalities in the unequal depth summation for A/B nodes."""

from fractions import Fraction as Q


counts=0
for q in range(1,8):
    for eta in (0,1):
        if q-eta>6:continue
        for K in (6,9,18):
            R=8*K*q
            D=5*R//q
            I=2*K+10*q
            for pattern in ('A','B','AB','AAAAB','BBBBA','A'*60+'B'*100):
                f=(0,1,3,2,2,3)[:q-eta]
                m=8*K*4
                d=[-5]*eta
                J=0
                for j in range(m):
                    J+=4+(pattern[j%len(pattern)]=='B')
                    d.extend(J-s for s in f)
                    if eta:d.append(J-5)
                d=[None]+sorted(d)
                N=len(d)-1
                assert N==q*m+eta
                assert d[I-K]>0
                A=[0]*(N+1)
                k=[0]+[K*D//max(D,x+5) for x in d[1:]]
                assert min(k[1:])>=1
                for i in range(I+1,N+1):
                    for h in range(1,k[i]+1):
                        assert 0<=q*(d[i]-d[i-h])<=5*h+10*q
                    A[i]=sum(d[i]-d[i-h] for h in range(1,k[i]+1))
                assert 2*q*max(A)<=5*K*(K+1)+20*q*K
                bound=sum(k[j+K]*(k[j+K]+1)//2*(d[j]-d[j-1]) for j in range(I+1,N-K+1))
                assert sum(A)>=bound
                # Right-endpoint sum and integral in the variable (d+5)/D.
                x=[Q(y+5,D) for y in d[I:N-K+1]]
                integral=lambda z:z if z<=1 else 2-1/z
                mesh=max(y-z for z,y in zip(x,x[1:]))
                value=sum((y-z)*min(1,1/y**2) for z,y in zip(x,x[1:]))
                assert 0<=integral(x[-1])-integral(x[0])-value<=mesh
                counts+=1
print("Weighted depth summation and mesh cases",counts)
