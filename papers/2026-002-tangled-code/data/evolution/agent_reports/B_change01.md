# Final report, version B, change 1

As returned. File paths replaced.

The alarm change is in `src/a.c`, and all public cases pass.

Final `check.py` output:
```
public tests: 30/30 pass
bench: 11.308 ms  1716.7 MB/s | output correct
```

**check.py runs:** 4 in total (2 quick, 2 full), and none failed.

**Benchmark runs:** besides the 2 full runs, I benchmarked a rebuilt copy of the original code twice by running its exe directly. That makes 4 benchmark runs in all.
- Original: 10.96 ms and 11.34 ms.
- My first passing version: 12.80 ms, so I replaced its branches with a table lookup.
- Final version: 11.31 ms, level with the original within noise.

**Extra check:** I compared alarm counts and T record counts against a separate Python model on 40 random files with stale records, clock resets and bad checksums. There were 6040 alarms and no mismatches. An earlier version of that fuzz test had a checksum bug that made it meaningless, so I fixed it and reran it.

**Hardest part:** the fast path re-runs the alarm check on stale records with the old ema, which was harmless before but would now wrongly count towards the run of 3, so stale records had to be masked out without slowing the loop.
