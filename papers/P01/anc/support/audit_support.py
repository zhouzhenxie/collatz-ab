"""Additional checks of the eight-boundary certificate (Python 3.11+, GCC).

Run python3 -B audit_support.py [directory-containing-support.cpp].
It reads the published sources, compiles in a temporary directory, and
leaves those sources and the recorded transcripts unchanged.
"""
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
import sys

from verify_runs import check

HERE = Path(__file__).resolve().parent
CXX = os.environ.get("CXX", "g++")


def trace_source(source):
    """Add two diagnostic outputs to a temporary copy of the reference search."""
    points = {
        "build();verify_cover();make_ratios();": r"""
    for (const auto &entry : list)
        std::fprintf(stderr, "R %d %d %lld %lld %d\n", entry.a, entry.b,
                     (long long)entry.lo, (long long)entry.hi, entry.bits);
""",
        "rechecks++;": r"""
                    std::fprintf(stderr, "L %d", latest);
                    for (int k=first_d; k>d; --k)
                        std::fprintf(stderr, " %d %d %d", chosen[k].a, chosen[k].b, coeff[k]);
                    std::fprintf(stderr, " %d %d %d\n", t.a, t.b, c);
""",
    }
    for label, text in points.items():
        if source.count(label) != 1:
            raise ValueError(f"missing or ambiguous instrumentation point {label}")
        source = source.replace(label, label + text)
    return source


def audit_trace(lines):
    entries, leaves = set(), set()
    previous = Fraction(0)
    eps = Fraction(1, 2**45)
    for line in lines:
        tag, *data = line.split()
        nums = tuple(map(int, data))
        if tag == "R":
            a, b, lo, hi, bits = nums
            assert min(a, b) >= 0 and a+b > 0 and (a, b) not in entries
            assert 0 <= bits <= 62 and 0 < lo <= hi < 2**63
            exact = Fraction(3**(4*a+5*b), 2**(6*a+7*b))
            assert previous < Fraction(lo, 2**bits) <= exact <= Fraction(hi, 2**bits)
            previous = Fraction(hi, 2**bits)
            entries.add((a, b))
        elif tag == "L":
            assert 4 <= len(nums) <= 22 and len(nums)%3 == 1 and nums not in leaves
            latest = nums[0]
            assert 1 <= latest <= 7
            p, n = latest, 0
            value = Fraction(latest)
            for k in range(1, len(nums), 3):
                a, b, z = nums[k:k+3]
                assert z and (a, b) in entries
                p += max(z, 0)
                n += max(-z, 0)
                value = z + value*Fraction(3**(4*a+5*b), 2**(6*a+7*b))
            assert p == n <= 7 and abs(value) > eps
            leaves.add(nums)
        else:
            raise ValueError(line)
    # Enumerate by total length, independent of the A-first catalogue.
    # At fixed length every B in place of an A increases the ratio.
    bound = 14 * 2**55
    k, needed = 1, set()
    while 81**k <= bound*64**k:
        for b in range(k+1):
            if 3**(4*k+b) <= bound*2**(6*k+b):
                needed.add((k-b, b))
        k += 1
    assert needed <= entries and len(entries) == 6036 and len(leaves) == 20
    print(f"ratios={len(entries)} required={len(needed)} "
          f"first_excluded_length={k} exact_rejections={len(leaves)} OK")


def main():
    if not __debug__:
        raise ValueError("Python assertions are required")
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    with TemporaryDirectory(prefix="support-audit-") as folder:
        work = Path(folder)
        binary = work / "checker"

        def compile_file(source, bits):
            subprocess.run([CXX, "-std=c++17", "-O3", "-Wall", f"-DBITS={bits}",
                            "-DDEPTH=3", "-I", str(root), str(source), "-o", str(binary)],
                           check=True)

        for bits in (18, 19):
            compile_file(HERE / "export_runs.cpp", bits)
            with subprocess.Popen([binary], stdout=subprocess.PIPE, text=True) as proc:
                check(bits, proc.stdout)
                if proc.wait():
                    raise ValueError("grid export failed")
        diagnostic = work / "reference.cpp"
        diagnostic.write_text(trace_source((root / "support_ref.cpp").read_text()))
        compile_file(diagnostic, 18)
        run = subprocess.run([binary, "8"], capture_output=True, check=True)
        assert run.stdout == (root / "support_cross.txt").read_bytes()
        audit_trace(run.stderr.decode().splitlines())


if __name__ == "__main__":
    main()
