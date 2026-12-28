# Final report, version B, change 7

As returned. File paths replaced.

Change done in `[path]/a.c`, the only file in `src/`.

**Final check.py output:**
```
public tests: 30/30 pass
bench: 12.905 ms  1512.7 MB/s | output correct
```

**check.py runs:** 1 in total (a full run with benchmark), 0 failed. I did not benchmark the original code, so I have no before/after speed comparison.

**Extra check outside check.py:** I compared the built program with an independent Python reference on 24 random inputs of 60,000 lines each. They covered alarms near the thresholds, clock resets, stale and duplicate lines, CRC errors and negative temperatures. All 24 matched (7,281 alarms, 680 resets). The first attempt mismatched on every input because my reference computed the checksum wrongly; I fixed the reference, not the program. The script and its data files are deleted.

**Hardest part:** The alarm limits are hidden in packed state-table constants (a range-check base and width whose low 2 bits also hold the alarm state), and in the fast path one variable served as both the reading and the ema on stale lines, so min/max had to use the unscaled copy.

