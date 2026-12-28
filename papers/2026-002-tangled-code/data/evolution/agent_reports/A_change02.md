# Final report, version A, change 2

As returned. File paths replaced.

The `V` record type is added, all public cases pass, and the benchmark output is correct.

**Final `check.py` output:**
```
public tests: 30/30 pass
bench: 12.707 ms  1535.2 MB/s | output correct
```

**Runs:** 4 `check.py` runs in total, 1 quick and 3 full benchmarks.
- The quick run failed 28 of 30 cases. It was the baseline, run before I edited anything.
- No run after the edit failed.
- The first full run of this same final code gave 16.113 ms, so timing noise is large.
- The third full run tried a 128-byte sensor layout (15.840 ms), which I reverted.
- I did not benchmark the original code, so I have no direct before/after speed comparison.

**Hardest part:** `V` broke two hidden packing assumptions: it collided with `T` in the 3-bit SIMD letter lookup (fixed by using bits 1-3 instead of 2-4), and a fourth channel no longer fit the one-cache-line sensor struct (now a compact 80 bytes, with each channel kept inside one cache line).
