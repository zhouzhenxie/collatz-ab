"""Exact finite templates for affine observables with an absolute slope bound."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from typing import Optional


Word = tuple[str, ...]
Slot = Optional[Word]  # None means any nonempty word over the given alphabet.


@dataclass(frozen=True)
class Record:
    slope: Fraction
    constant: Fraction
    slots: tuple[Slot, ...]

    def matches(self, words, alphabet):
        """Test a full tuple of spacing words supplied as tuples of labels."""
        words = tuple(words)
        if len(words) != len(self.slots):
            return False
        return all(isinstance(word, tuple) and bool(word)
                   and all(letter in alphabet for letter in word)
                   and (slot is None or word == slot)
                   for slot, word in zip(self.slots, words))


def rational(value):
    if not isinstance(value, (int, str, Fraction)):
        raise TypeError("Use an integer, rational string or Fraction.")
    return Fraction(value)


def bounded_words(letters, bound):
    """Yield (word, slope, offset) in displayed execution order."""
    stack = [((), Fraction(1), Fraction(0))]
    while stack:
        prefix, slope, offset = stack.pop()
        if prefix:
            yield prefix, slope, offset
        for label, a, b in reversed(letters):
            new_slope = a * slope
            if new_slope <= bound:
                stack.append((prefix + (label,), new_slope, a * offset + b))


def affine_records(maps, coefficients, bound=0):
    """Return every template for |G| <= bound. A zero bound gives identities."""
    if not maps:
        raise ValueError("The alphabet must be nonempty.")
    letters = []
    for label, (slope, offset) in maps.items():
        if not isinstance(label, str) or not label:
            raise ValueError("Letter labels must be nonempty strings.")
        slope, offset = rational(slope), rational(offset)
        if slope <= 1:
            raise ValueError("Every map must have slope strictly greater than one.")
        letters.append((label, slope, offset))
    coeffs = tuple(rational(c) for c in coefficients)
    if not coeffs or any(c == 0 for c in coeffs):
        raise ValueError("Supply the nonempty list of nonzero observation coefficients.")
    bound = rational(bound)
    if bound < 0:
        raise ValueError("The absolute slope bound must be nonnegative.")

    # These are the bounds U, U+|c1|, ... passed to successive tail calls.
    bounds = [bound]
    for coeff in coeffs[:-1]:
        bounds.append(bounds[-1] + abs(coeff))

    records = []
    if abs(coeffs[-1]) <= bounds[-1]:
        records.append(Record(coeffs[-1], Fraction(0), ()))
    for j in range(len(coeffs) - 2, -1, -1):
        new_records = []
        for tail in records:
            if tail.slope == 0:
                if abs(coeffs[j]) <= bounds[j]:
                    new_records.append(Record(coeffs[j], tail.constant,
                                              (None,) + tail.slots))
                continue
            max_word_slope = bounds[j + 1] / abs(tail.slope)
            for word, a, b in bounded_words(letters, max_word_slope):
                combined = coeffs[j] + a * tail.slope
                if abs(combined) <= bounds[j]:
                    new_records.append(Record(combined, tail.constant + b * tail.slope,
                                              (word,) + tail.slots))
        records = new_records
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", action="append", required=True,
                        help="one labeled map LABEL=SLOPE,OFFSET; repeat for every letter")
    parser.add_argument("--coefficients", required=True,
                        help="comma-separated chronological coefficients, e.g. --coefficients=-2,1")
    parser.add_argument("--bound", default="0", help="nonnegative rational absolute slope bound")
    args = parser.parse_args()
    maps = {}
    try:
        for specification in args.map:
            label, values = specification.split("=", 1)
            slope, offset = values.split(",")
            if label in maps:
                raise ValueError(f"Duplicate label {label!r}.")
            maps[label] = (slope, offset)
        records = affine_records(maps, args.coefficients.split(","), args.bound)
    except (TypeError, ValueError, ZeroDivisionError) as error:
        parser.error(str(error))
    for record in records:
        print(json.dumps({"slope": str(record.slope), "constant": str(record.constant),
                          "slots": record.slots}, ensure_ascii=False))


if __name__ == "__main__":
    main()
