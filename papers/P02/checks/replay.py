"""Replay recorded hits in memory. No search executables are used."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from math import comb
from pathlib import Path
import re
from zipfile import ZipFile

if not __debug__:
    raise SystemExit("Run Python without -O")
HERE = Path(__file__).resolve().parents[1]
SRC = HERE
NAME = "collatz-switching-phase18-certificates.zip"
DIGEST = "0ce58d8322571ce07d2609fd61f51d26d0e0a3eb59323de1b4c148355235d523"
# exponent, depth, I and II thresholds, numbers at depth n and n+1
CASES = [(103,62,137,180,136,182,77,3), (105,63,138,186,137,187,178,7),
         (108,65,143,191,142,192,144,2), (110,66,145,197,144,198,245,4)]


def first_crossing(v, c):
    counts = Counter()
    for k in range(1, (v+c-1)//c+1):
        for i in range(k):
            h = (k-1)*c+i
            for cost in (c, c+1):
                if h < v <= h+cost:
                    counts[k,h+cost] += comb(k-1,i)
    return counts


def partition(n, X, a, B, second):
    groups = defaultdict(Counter)
    weight = 0
    ranges = []
    for (k,j), size in first_crossing(a,4).items():
        b = min(B, 6*(n-k))
        groups[j,b][k] += size
        D = j+2*k+b
        assert 5*(k//2 if second else a//9) < a and 7*(b//13) < b
        assert X < (1 << D) and (X >> (D-64))+128 < 2**36
        for (l,t), r in first_crossing(b,6).items():
            d = j+2*k+t
            s = n-k-l
            assert max(k,l) < 40 and j+t-2*l < 400 and s >= 0
            assert 0 <= t-b <= 6 and 7*s+t-b <= 64 and d+64 <= 512
            ranges.append((D,d,7*s+t-b if second else 7*s))
            weight += size*r*(1 << s)
    assert weight == 1 << n
    sizes = {key:(sum(freq.values()),sum(first_crossing(key[1],6).values()))
             for key,freq in groups.items()}
    left, right = map(sum,zip(*sizes.values()))
    line = f"&{n}&{a}&{B}&{len(groups)}&{left}&{right}"
    assert line in (SRC/"partition.tex").read_text()
    ds, tails, bits = zip(*ranges)
    return sizes,(min(ds),max(tails),max(bits))


def inverse(word):
    P, D, C = 1, 1, 0
    for ch in word:
        assert ch in "AB"
        f = 4+(ch=="B")
        C = C*3**f+D*(3**f-2**f)
        P *= 3**f
        D <<= f+2
    return (-C*pow(P,-1,D)) % D


@lru_cache(None)
def trajectory(x):
    """Use actual shortcut steps, including the failed next block."""
    y, word = x, ""
    while True:
        f = 0
        while y % 2:
            y = (3*y+1)//2
            f += 1
        if f not in (4,5) or y % 4:
            break
        y //= 4
        word += "AB"[f-4]
        assert len(word) <= 67
    assert inverse(word) == x
    return word


def witnesses():
    mins = {}
    for row in (SRC/"records.tex").read_text().splitlines():
        n, *digits = re.findall(r"\{(\d+)\}",row)
        x = int("".join(digits))
        assert len(trajectory(x)) == int(n)
        mins[int(n)] = x
    assert sorted(mins) == list(range(62,68))
    words = re.findall(r"\{([AB]+)\}",(SRC/"longest.tex").read_text())
    top = [inverse(w) for w in words]
    assert len(set(top)) == len(top) == 4 and top == sorted(top)
    assert top[0] == mins[67] and 0 < top[0] <= top[-1] <= 10**110
    assert all(trajectory(x) == w and len(w) == 67 for x,w in zip(top,words))
    print("Six printed starts and four longest words verified.")
    return mins, top


def primary(z, n, m, a, B, sizes):
    small = m <= 105
    folder = "collatz-stopping-" + ("certificate" if small else "110")
    log = ("run.txt" if m==103 else "run105.txt") if small else f"logs/run{m}.txt"
    with ZipFile(BytesIO(z.read(folder+".zip"))) as nested:
        data = nested.read(folder+"/"+log)
    assert data == z.read(f"second/reference{n}.txt")
    lines = data.decode().splitlines()
    tag,p,q,h = lines.pop().split()
    assert tag == "counts"
    seen, pending = {}, []
    projected = 0
    for line in lines:
        tag, *args = line.split()
        if tag == "start":
            x, = map(int,args)
            assert 0 < x <= 10**m and x not in seen
            w = trajectory(x)
            assert len(w) >= n
            j = 0
            for k,ch in enumerate(w,1):
                j += 4+(ch=="B")
                if j >= a:
                    break
            pending.append((j,min(B,6*(n-k))))
            seen[x] = w
        else:
            assert tag == "group"
            j,b,L,R,count = map(int,args)
            assert sizes.pop((j,b)) == (L,R) and len(pending) <= count <= L*R
            assert all(key == (j,b) for key in pending)
            projected += count
            pending.clear()
    assert not sizes and not pending
    assert projected == int(p) >= int(q) >= int(h) == len(seen)
    return seen, (p,q)


def secondary(z, n, m, a, B, sizes):
    files = {f"second/n{n}-{j}-{b}.out" for j,b in sizes}
    assert files == {f for f in z.namelist() if f.startswith(f"second/n{n}-") and f.endswith(".out")}
    hits = {}
    projected = aligned = 0
    for j,b in sizes:
        lines = z.read(f"second/n{n}-{j}-{b}.out").decode().splitlines()
        tag, *args = lines.pop().split()
        u,v,L,R,p,q,h = map(int,args)
        assert tag == "totals" and (u,v) == (j,b) and sizes[j,b] == (L,R)
        assert len(lines) == h <= q <= p <= L*R
        projected += p
        aligned += q
        for line in lines:
            tag,*args = line.split()
            k,left,l,right = map(int,args)
            assert tag == "pass" and 0 <= left < 1<<k and 0 <= right < 1<<l
            w = "".join("AB"[mask>>i&1] for mask,t in ((left,k),(right,l)) for i in range(t))
            assert 4*k+w[:k].count("B") == j and j-4-(w[k-1]=="B") < a <= j
            e = 6*l+w[k:].count("B")
            assert e-6-(w[-1]=="B") < b <= e and b == min(B,6*(n-k))
            x = inverse(w)
            assert 0 < x <= 10**m and x not in hits
            whole = trajectory(x)
            assert len(whole) >= n and whole.startswith(w)
            hits[x] = whole
    rows = z.read(f"second/starts{n}.txt").decode().splitlines()
    assert rows == [f"{x} {hits[x]}" for x in sorted(hits)]
    return hits,(projected,aligned)


def replay(path, mins, top):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == DIGEST
    all_hits = {}
    cases = []
    with ZipFile(BytesIO(raw)) as z:
        for m,n,a,b,c,d,u,v in CASES:
            X = 10**m
            sizes, t = partition(n,X,a,b,False)
            other, s = partition(n,X,c,d,True)
            assert t[0] == s[0] == 6*n
            assert "&".join(map(str,(n,*t,*s[1:]))) in (SRC/"methods.tex").read_text()
            hits, one = primary(z,n,m,a,b,sizes)
            check, two = secondary(z,n,m,c,d,other)
            assert hits == check and Counter(map(len,hits.values())) == {n:u,n+1:v}
            assert "&".join(map(str,(n,*one,*two,len(hits)))) in (SRC/"witness.tex").read_text()
            assert f"10^{{{m}}}&{n}&{u}&{v}&0&{u+v}" in (SRC/"main.tex").read_text()
            cases.append((X,n,hits))
            all_hits.update(hits)
            print(f"10^{m} depth {n}: {u} at {n}, {v} at {n+1}.")
    overlaps = []
    for (cap,_,a),(_,n,b) in combinations(cases,2):
        shared = {x:w for x,w in a.items() if len(w)>=n}
        assert shared == {x:w for x,w in b.items() if x<=cap}
        overlaps.append(len(shared))
    assert overlaps == [3,0,0,0,0,2] and len(all_hits) == 655
    assert sum(len(h) for _,_,h in cases) == 660
    assert top == sorted(x for x,w in all_hits.items() if len(w)==67)
    for n,x in mins.items():
        assert min(k for k,w in all_hits.items() if len(w)>=n) == x
    print("660 hits, 655 distinct starts, six intersections and all minima agree.")
    print("Replay only. Exhaustive searches were not run.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path)
    parser.add_argument("--witnesses-only", action="store_true")
    args = parser.parse_args()
    minima, longest = witnesses()
    if not args.witnesses_only:
        folders = [HERE, *list(HERE.parents)[:4]]
        paths = [d/sub/NAME for d in folders for sub in ("","history","archives","certificates","historical","supplements")]
        path = args.archive or next((p for p in paths if p.is_file()),None)
        if path is None:
            parser.error(f"Supply the path to {NAME} or use --witnesses-only.")
        replay(path, minima, longest)
