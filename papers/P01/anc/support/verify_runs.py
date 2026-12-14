"""Verify both support grids as finite inductive certificates.

Input is the text stream produced by export_runs.cpp. This implementation
uses no cells, rounding formulas, signed shifts or slope arithmetic from the
builder. Endpoints are in units of 1/T and all intervals are half-open.
"""
from array import array
import sys


def read_runs(stream, bits):
    assert stream.readline().split() == ["grid", str(bits)]
    tables = {}
    scale = 2**bits
    marked = count = 0
    for line in stream:
        fields = line.split()
        if fields == ["end"]:
            assert not stream.read(1)
            break
        if fields[0] == "state":
            d, p, n = map(int, fields[1:])
            assert (d, p, n) not in tables
            left, right = array('i'), array('i')
            tables[d, p, n] = left, right
        else:
            a, b = map(int, fields)
            assert -7*scale <= a < b <= 7*scale
            assert -p*scale-1 <= a < b <= n*scale+1
            assert not right or right[-1] < a
            left.append(a)
            right.append(b)
            count += 1
            marked += b-a
    else:
        raise ValueError('truncated grid')
    assert set(tables) == {(d,p,n) for d in range(4) for p in range(7) for n in range(8)}
    return tables, count, marked


def check(bits, stream):
    assert bits in (18, 19)
    tables, count, marked = read_runs(stream, bits)
    scale = 2**bits
    for d in range(4):
        # [-1,1) in grid units contains both endpoints of the tolerance.
        starts, stops = tables[d, 0, 0]
        assert list(zip(starts, stops)) == [(-1, 1)] and scale < 2**45
    maps = images = 0
    for (d, p, n), (starts, stops) in tables.items():
        # Build all obligations by reducing the destination budget. For
        # z = 0 the source and destination budgets are identical.
        for z in range(-n, p+1):
            if z and not d:
                continue
            src = (d-int(z != 0), p-max(z, 0), n-max(-z, 0))
            left, right = tables[src]
            shift = z*scale
            for num, den in ((64,81),(128,243)):
                maps += 1
                images += len(left)
                j = 0
                # Each source run has connected image. Its destination
                # run can only move to the right as the source increases.
                for lo, hi in zip(left, right):
                    a = num*(lo-shift)
                    b = num*(hi-shift)
                    while j < len(stops) and den*stops[j] <= a:
                        j += 1
                    if j == len(stops) or den*starts[j] > a or den*stops[j] < b:
                        raise ValueError((src, (d,p,n), z, num, den, lo, hi))
    print(f"F={bits} states={len(tables)} cells={marked} runs={count} "
          f"maps={maps} images={images} OK")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Python assertions are required")
    check(int(sys.argv[1]), sys.stdin)
