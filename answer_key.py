#!/usr/bin/env python3
"""Compute the fewest two-input gates for each of the 256 elementary rules.

Rule R is the Boolean function f(l, c, r) = bit (4l + 2c + r) of R. NOT is free, so every
two-input gate is AND, OR or XOR with optional inversions. The search is exhaustive: it
tries every set of gates of size 0, 1, 2, ... until all 256 functions are reached.

usage: answer_key.py > data/minimum.csv
"""
L, C, R = 0xF0, 0xCC, 0xAA          # truth tables of the inputs, bit 4l+2c+r


def norm(f):
    """One representative for f and NOT f."""
    return min(f, f ^ 0xFF)


def gates(wires):
    """Every new function one gate can make from these wires, up to inversion."""
    out = set()
    for i, a in enumerate(wires):
        for b in wires[i + 1:]:
            out.add(norm(a ^ b))
            for x in (a, a ^ 0xFF):
                for y in (b, b ^ 0xFF):
                    out.add(norm(x & y))
    return out - set(wires) - {0}


def minimum():
    start = tuple(sorted(map(norm, (L, C, R))))
    best = {0: 0, **{w: 0 for w in start}}
    layer, size = {start}, 0
    while len(best) < 128:
        size += 1
        following = set()
        for wires in layer:
            for g in gates(wires):
                best.setdefault(g, size)
                following.add(tuple(sorted(wires + (g,))))
        layer = following
    return [best[norm(rule)] for rule in range(256)]


def mirror(rule):
    return sum(((rule >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l)
               for l in (0, 1) for c in (0, 1) for r in (0, 1))


def negative(rule):
    return sum((1 - ((rule >> (7 - i)) & 1)) << i for i in range(8))


def kind(rule):
    m = mirror(rule)
    return min(rule, m, negative(rule), negative(m))


if __name__ == "__main__":
    print("rule,kind,minimum")
    for rule, m in enumerate(minimum()):
        print(f"{rule},{kind(rule)},{m}")
