# Final report, version A, change 7

As returned. File paths replaced.

Final check.py output:
```
public tests: 30/30 pass
bench: 15.335 ms  1273.0 MB/s | output correct
```
check.py runs: 2 (1 quick, 1 full benchmark), and neither failed. I did not benchmark the original code, so I have no before/after speed comparison.

Hardest part: checking that the scaled values fit in `int32_t` without colliding with the `NO_EMA` marker or the unreachable alarm thresholds. They do, because input values have at most 6 digits.
