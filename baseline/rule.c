/* The generic interpreter: one step of any elementary rule, on 64 cells at once.
   `rule` is the program and l, c, r are its input. */
#include <stdint.h>

static inline __attribute__((always_inline))
uint64_t step(uint8_t rule, uint64_t l, uint64_t c, uint64_t r) {
    uint64_t out = 0;
    for (int i = 0; i < 8; i++) {
        uint64_t row = (i & 4 ? l : ~l) & (i & 2 ? c : ~c) & (i & 1 ? r : ~r);
        if (rule >> i & 1) out |= row;
    }
    return out;
}

/* First Futamura projection: fix the program, keep the input. */
#define ONE(n) uint64_t rule_##n(uint64_t l, uint64_t c, uint64_t r) { return step(n, l, c, r); }
#include "rules.inc"
