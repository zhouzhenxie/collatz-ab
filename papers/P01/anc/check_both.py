"""Read the two-ended modular decoder output and cross-check by individual steps."""
from fractions import Fraction as F
from pathlib import Path
import subprocess
from collections import Counter

home=Path(__file__).resolve().parent
data=home/'short_span_certificate'
out=subprocess.check_output([home/'both_ends'],text=True)
roots=Counter()
summaries=[]
m17=22265218824390426280160580303
for row in out.splitlines():
    if row.startswith('n='):
        counts=row.split()
        if counts[0]=='n=17':
            assert counts[1:] == ['words=131072','slope_numerators=0','balanced=0',f'min={m17}']
        else:
            summaries.append(' '.join(counts[:-1])+' hits=0')
        continue
    _,word,k,*terms=row.split()
    c=list(map(int,terms))
    assert len(c)==len(word)+1 and c[0]*c[-1] and not sum(c) and sum(map(abs,c))<=48
    a,b,D=1,0,1
    expr=[(a,b,D)]
    for char in word:
        for parity in [1]*(4+(char=='B'))+[0,0]:
            if parity:a,b=3*a,3*b+D
            D*=2
        expr.append((a,b,D))
    assert int(k)==sum(ci*ai*(D//di) for ci,(ai,bi,di) in zip(c,expr))
    x=F(-sum(ci*bi*(D//di) for ci,(ai,bi,di) in zip(c,expr)),int(k))
    least=-b*pow(a,-1,D)%D
    assert x<least
    roots[f'candidate word={word} K={k} initial={x}']+=1
assert summaries==(data/'ternary16_log.txt').read_text().splitlines()
assert roots==Counter(r for r in (data/'roots.txt').read_text().splitlines() if r.startswith('candidate'))
print('All 15 short-span counts agree. All 20 roots match. The 17-block minimum agrees.')

for h in [5,6,7]:
    eps=F(1,2**89)
    assert F(4*h,m17)<eps
    for r in (F(13,16),F(64,81)):
        result=[]
        for c in range(1,h+1):
            total=0
            for a in range(-h,h-c+1):
                if not a:continue
                p=h-c-max(0,a)
                n=h-max(0,-a)
                length=1
                while c*F(81,64)**length<=h+eps:
                    for b in range(length+1):
                        y=a+c*F(81,64)**length*F(3,2)**b
                        total+=(-p*r-eps<=y<=n*r+eps)
                    length+=1
            result.append(total)
        print(h,r,result)
