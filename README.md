# Futamura 256

**One interpreter, 256 programs. How close does your compiler get to the smallest possible code?**

An [elementary cellular automaton](https://en.wikipedia.org/wiki/Elementary_cellular_automaton) rule is
a tiny program: one byte that says what a cell does next, given its left neighbor, itself and its right
neighbor. There are 256 of them.

Write **one** generic interpreter, `step(rule, l, c, r)`. Specialize it to each rule. That is the first
[Futamura projection](https://en.wikipedia.org/wiki/Partial_evaluation#Futamura_projections): an
interpreter with its program fixed becomes compiled code.

For this one, the best possible answer is known for all 256 programs, so we can measure the gap exactly.

## Scoreboard

| Compiler | Rules correct | At the minimum | Operations |
| --- | --- | --- | --- |
| *Best possible* | *256* | *256 of 256* | *594* |
| Apple clang 21, `-O3` ([source](baseline/rule.c), [output](submissions/clang.txt)) | 256 | 43 of 256 | 1,769 |
| **Yours?** | | | |

clang gets every rule right and uses about three times the operations it needs. Rule 187 takes it 17.
One is enough.

## The challenge

This is an open invitation. It was written with [Zed](https://github.com/ZedPL/zedc) in mind, whose
README describes "specializing interpreters into compilers via Futamura projections". Zed does not claim
to produce minimal circuits, and nobody should expect 256 of 256 on a first try. The question is how
close it gets.

1. **Beat clang**: fewer than 1,769 operations.
2. **Halve the gap**: at most 1,181.
3. **Perfect**: 594, all 256 at the minimum.

## Rules

- **One interpreter.** The same source handles all 256 rules, and only `rule` is fixed at compile time.
  No special case for a particular rule.
- **The compiler does the work.** Do not put known circuits in the interpreter. A general optimization in
  the compiler is welcome, including an exhaustive search.
- **Bitwise.** `l`, `c` and `r` are machine words, one cell per bit. The residual code has no branches,
  memory reads or lookup tables.
- **Counting.** Each `and`, `or`, `xor`, `nand`, `nor`, `xnor`, `andn` or `orn` costs one. `not` is free.
- **Show your work.** Include the source, the compiler version and the command, so others can repeat it.

## Submit

Write the residual programs in this format, all 256 in one file:

```text
rule 30
t = or c r
u = xor l t
return u
```

Then score it. Python 3, no dependencies:

```bash
python3 score.py submissions/yours.txt
```

The scorer runs each program on all eight inputs, so a wrong answer is rejected rather than counted. Open
a pull request with the file and your source.

To repeat the clang line:

```bash
clang -O3 -fno-vectorize -fno-slp-vectorize -S -emit-llvm baseline/rule.c -o rule.ll
```

```bash
python3 baseline/from_llvm.py rule.ll > submissions/clang.txt
```

Other clang versions may give a different count.

## Why the minimum can be trusted

[`answer_key.py`](answer_key.py) tries every circuit of 0, 1, 2, ... gates until all 256 functions are
found. The result is [`data/minimum.csv`](data/minimum.csv):

| Fewest operations | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Rules | 8 | 30 | 114 | 80 | 24 |

[`crosscheck.py`](crosscheck.py) compares it with [circuit-lean](https://github.com/keithadler/circuit-lean),
where the smallest circuit of every four-input function has a Lean 4 theorem. All 256 agree. Those
theorems use `native_decide`, so they also trust Lean's compiler. The search and the comparison here are
ordinary Python.

## A hint, and a second test

Swap left and right, or swap 0 and 1, and a rule turns into another with the same minimum. That sorts the
256 rules into **88 kinds**, the ones in the [circuit zoo](https://keithadler.github.io/lean-gct/zoo.html).

The code for two rules of one kind should *not* be identical: they compute different functions. But it
should cost the same. clang manages that for only 18 of the 88 kinds. Rule 30 costs it 8 operations, and
rule 149, the same rule with both swaps, costs 5. Both can be done in 2.

## What this does not show

Operation count is not speed. Real processors lack some of these operations, and registers and scheduling
matter too. This is one small, exact test of specialization, not a ranking of compilers.

## License

Apache 2.0. See [LICENSE](LICENSE).
