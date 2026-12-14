"""Exact integer gap tables and refinement for the integer interval verifier."""

MINIMUM_17 = 22265218824390426280160580303


def dyadic_interval(numerator, denominator_bits, precision):
    """(power, low, high) encloses numerator/2^denominator_bits.

    The two integer mantissae have unit 2^(power-precision).
    """
    top = numerator.bit_length() - 1
    power = top - denominator_bits
    if top <= precision:
        value = numerator << (precision-top)
        return power, value, value
    shift = top - precision
    low = numerator >> shift
    high = low + int((low << shift) != numerator)
    return power, low, high


def make_gaps(cap):
    powers = [3**k for k in range(5*cap+5)]
    rows = []
    for length in range(1,cap+1):
        for b in range(length+1):
            p, lo, hi = dyadic_interval(powers[4*length+b],6*length+b,52)
            rows.append((p,lo,hi,length,b))
    rows.sort()
    for left,right in zip(rows,rows[1:]):
        if (left[2] << left[0]) >= (right[1] << right[0]):
            raise ArithmeticError("slope intervals overlap")
    p,lo,hi = dyadic_interval(powers[4*(cap+1)],6*(cap+1),52)
    return rows, (p,lo,hi,cap+1,0)


def exact_value(last, steps):
    numerator, bits = last, 0
    for length,b,coefficient in steps:
        bits += 6*length+b
        numerator = numerator*3**(4*length+b)+(coefficient << bits)
    if numerator==0:
        raise ArithmeticError("zero suffix slope")
    return numerator,bits


def audit_interval(last, steps, scale, low, high):
    numerator, bits = exact_value(last, steps)
    if not (low << bits) <= (numerator << scale) <= (high << bits):
        raise ArithmeticError("fixed-point interval omitted its exact value")
    return True


def refine(last, steps, terminal):
    numerator, bits = exact_value(last, steps)
    if terminal:
        return abs(numerator)*MINIMUM_17 <= (28 << bits)
    power, lo, hi = dyadic_interval(abs(numerator),bits,48)
    if numerator < 0:
        lo,hi = -hi,-lo
    return (48-power,lo,hi)
