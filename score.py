#!/usr/bin/env python3
"""Check and score a submission: 256 residual programs, one per rule.

usage: score.py SUBMISSION [--all]

A submission is a text file. Each rule starts with `rule N`, then one operation per line, then
the result. Names are yours; the inputs are l, c, r. The constants are 0 and 1 (all bits set).

    rule 30
    t = or c r
    u = xor l t
    return u

Operations: and or xor nand nor xnor andn orn (one each), not (free).
andn a b = a AND NOT b, orn a b = a OR NOT b. Text after # is ignored.
"""
import csv
import os
import sys

ALL = 0xFF
BINARY = {
    "and": lambda a, b: a & b, "or": lambda a, b: a | b, "xor": lambda a, b: a ^ b,
    "nand": lambda a, b: ALL ^ (a & b), "nor": lambda a, b: ALL ^ (a | b),
    "xnor": lambda a, b: ALL ^ a ^ b, "andn": lambda a, b: a & (ALL ^ b),
    "orn": lambda a, b: a | (ALL ^ b),
}


def fail(n, message):
    sys.exit(f"line {n}: {message}")


def read(path):
    """rule -> (truth table of what it computes, operations)."""
    done, rule, wires, count = {}, None, {}, 0
    with open(path) as f:
        for n, line in enumerate(f, 1):
            words = line.split("#")[0].replace("=", " = ").split()
            if not words:
                continue
            if words[0] == "rule" and len(words) == 2:
                if rule is not None:
                    fail(n, f"rule {rule} has no return")
                if not words[1].isdigit() or not 0 <= int(words[1]) < 256 or int(words[1]) in done:
                    fail(n, "expected a new rule number from 0 to 255")
                rule, count = int(words[1]), 0
                wires = {"l": 0xF0, "c": 0xCC, "r": 0xAA, "0": 0, "1": ALL}
                continue
            if rule is None:
                fail(n, "expected `rule N`")

            def value(name):
                if name not in wires:
                    fail(n, f"unknown name {name}")
                return wires[name]

            if words[0] == "return" and len(words) == 2:
                done[rule] = (value(words[1]), count)
                rule = None
            elif len(words) == 4 and words[1:3] == ["=", "not"]:
                result = ALL ^ value(words[3])
                if words[0] in wires:
                    fail(n, f"{words[0]} is already defined")
                wires[words[0]] = result
            elif len(words) == 5 and words[1] == "=" and words[2] in BINARY:
                result = BINARY[words[2]](value(words[3]), value(words[4]))
                if words[0] in wires:
                    fail(n, f"{words[0]} is already defined")
                wires[words[0]] = result
                count += 1
            else:
                fail(n, f"cannot read `{line.strip()}`")
    if rule is not None:
        sys.exit(f"rule {rule} has no return")
    return done


def main():
    paths = [a for a in sys.argv[1:] if a != "--all"]
    if len(paths) != 1:
        sys.exit(__doc__)
    key = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "minimum.csv")
    with open(key) as f:
        best = {int(row["rule"]): int(row["minimum"]) for row in csv.DictReader(f)}
    got = read(paths[0])
    missing = [r for r in best if r not in got]
    wrong = [r for r in got if got[r][0] != r]
    if missing or wrong:
        print(f"REJECTED: {len(missing)} missing {missing[:8]}, {len(wrong)} wrong {wrong[:8]}")
        return 1
    below = [r for r in best if got[r][1] < best[r]]
    if below:
        print(f"IMPOSSIBLE: below the proven minimum on {below}. Please open an issue.")
        return 2
    hit = sum(got[r][1] == best[r] for r in best)
    total, least = sum(n for _, n in got.values()), sum(best.values())
    print(f"all 256 rules correct\nat the minimum: {hit} of 256\noperations: {total} (minimum {least}, {total - least} extra)")
    over = sorted((r for r in best if got[r][1] > best[r]), key=lambda r: (best[r] - got[r][1], r))
    for r in over if "--all" in sys.argv else over[:10]:
        print(f"  rule {r}: {got[r][1]} operations, {best[r]} possible")
    if len(over) > 10 and "--all" not in sys.argv:
        print(f"  ... {len(over) - 10} more, use --all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
