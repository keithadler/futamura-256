#!/usr/bin/env python3
"""Compare data/minimum.csv with the sizes proved in Lean by circuit-lean.

data/circuit-lean-npn4-results.tsv is a copy of data/npn4-results.tsv from
https://github.com/keithadler/circuit-lean. It covers all functions of four inputs. A rule is
one of them that ignores the fourth input, and an unused input never makes a circuit smaller.
circuit-lean charges one gate for a constant or a single input; here those are free.
"""
import csv
import itertools
import sys

OPS = [(p, n, o) for p in itertools.permutations(range(4))
       for n in itertools.product((0, 1), repeat=4) for o in (0, 1)]


def bit(t, j):
    return (t >> (3 - j)) & 1


def orbit(f):
    for p, n, o in OPS:
        g = 0
        for t in range(16):
            s = sum((bit(t, p[j]) ^ n[j]) << (3 - j) for j in range(4))
            g |= (((f >> s) & 1) ^ o) << t
        yield g


proved = {}
with open("data/circuit-lean-npn4-results.tsv") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        assert row["status"] == "checked", row
        table = sum(int(c) << t for t, c in enumerate(row["table"]))
        for g in orbit(table):
            proved[g] = int(row["size"])

free = {0, 0xFFFF} | set(orbit(sum(bit(t, 0) << t for t in range(16))))
wrong = 0
for row in csv.DictReader(open("data/minimum.csv")):
    rule = int(row["rule"])
    g = sum(((rule >> (t >> 1)) & 1) << t for t in range(16))   # the last input is ignored
    want = 0 if g in free else proved[g]
    if want != int(row["minimum"]):
        wrong += 1
        print(f"rule {rule}: {row['minimum']} here, {want} in circuit-lean")
print("all 256 agree with circuit-lean" if not wrong else f"{wrong} disagree")
sys.exit(bool(wrong))
