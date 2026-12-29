#!/usr/bin/env python3
"""What specialization alone leaves of rule.c: the rule byte folded, the loop unrolled, nothing simplified.

usage: baseline/specialize_only.py > submissions/specialize-only.txt
"""
for rule in range(256):
    print(f"rule {rule}\nnl = not l\nnc = not c\nnr = not r")
    out = "0"
    for i in range(8):
        if rule >> i & 1:
            l, c, r = "l" if i & 4 else "nl", "c" if i & 2 else "nc", "r" if i & 1 else "nr"
            print(f"a{i} = and {l} {c}\nrow{i} = and a{i} {r}")
            if out != "0":
                print(f"out{i} = or {out} row{i}")
            out = f"row{i}" if out == "0" else f"out{i}"
    print(f"return {out}\n")
