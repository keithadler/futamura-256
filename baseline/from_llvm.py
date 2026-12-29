#!/usr/bin/env python3
"""Turn clang's LLVM IR for rule.c into a submission.

usage: clang -O3 -fno-vectorize -fno-slp-vectorize -S -emit-llvm baseline/rule.c -o rule.ll
       baseline/from_llvm.py rule.ll > submissions/clang.txt
"""
import re
import sys

for name, args, body in re.findall(r"define [^@]*@rule_(\d+)\(([^)]*)\)[^{]*\{(.*?)\n\}", open(sys.argv[1]).read(), re.S):
    names = dict(zip(re.findall(r"(%[\w.]+)", args), "lcr"))

    def use(x):
        return {"0": "0", "-1": "1"}.get(x) or names[x]

    print(f"rule {name}")
    for line in body.split("\n"):
        line = line.split(", !")[0].strip()
        op = re.match(r"(%[\w.]+) = (and|or|xor)(?: disjoint)? i64 (\S+), (\S+)$", line)
        ret = re.match(r"ret i64 (\S+)$", line)
        if op:
            out, kind, a, b = op.groups()
            a, b, names[out] = use(a), use(b), f"t{len(names)}"
            if kind == "xor" and "1" in (a, b):
                print(f"{names[out]} = not {a if b == '1' else b}")
            else:
                print(f"{names[out]} = {kind} {a} {b}")
        elif ret:
            print(f"return {use(ret[1])}")
        elif line and not re.match(r"(\d+:|entry:|;)", line):
            sys.exit(f"rule {name}: cannot read {line}")
    print()
