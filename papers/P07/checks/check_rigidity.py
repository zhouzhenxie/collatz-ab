"""Unit checks for the small/large decomposition and matching argument."""
from itertools import product, permutations
from random import Random

def det(columns):
    if not columns:
        return 1
    if not any(columns[-1]):
        return 0
    return sum((-1)**i * col[0] *
               det([v[1:] for j,v in enumerate(columns) if j!=i])
               for i,col in enumerate(columns) if col[0])

rng=Random(27)
tests=terms=large=0
for r in range(1,6):
    for _ in range(12):
        # Two exceptional rows, one common reference, then nonnegative
        # valuation columns. Coordinates can also be zero-padded.
        base=[rng.randrange(11) for i in range(r)]
        normal=[]
        pieces=[]
        for j in range(r):
            if rng.randrange(8)==0:
                col=tuple(int(i==j) for i in range(r))
                pieces.append([(3,col)])
            else:
                col=tuple(rng.randrange(11)-base[i] for i in range(r))
                w=tuple(col[i]+base[i] if i>=2 else 0 for i in range(r))
                big=tuple(x if x>4 else 0 for x in w)
                small=tuple(x if x<=4 else 0 for x in w)
                ref=tuple(col[i] if i<2 else -base[i] for i in range(r))
                assert sum(x*x for x in small)<=4*sum(w)
                assert tuple(map(sum,zip(big,small,ref)))==col
                pieces.append(list(enumerate([big,small,ref])))
            normal.append(col)
        ans=0
        for choice in product(*pieces):
            kinds,cols=zip(*choice)
            value=det(cols)
            if value:
                assert kinds.count(2)<=3
                idx=[i for i,k in enumerate(kinds) if k==0]
                if idx:
                    assert any(all(cols[j][p]!=0 for j,p in zip(idx,perm))
                               for perm in permutations(range(2,r),len(idx)))
                    large+=1
                terms+=1
            ans+=value
        assert det(normal)==ans
        tests+=1

assert large
print('Rigidity: decompositions, nonzero terms and terms with prime matching',
      tests,terms,large)
