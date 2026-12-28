# Final report, version B, change 9

As returned. File paths replaced.

The `M` (mute) change is done in `[path]/a.c`, the only file in `src/`.

**Final check.py output:**
```
public tests: 30/30 pass
bench: 12.378 ms  1565.4 MB/s | output correct
```

**check.py runs:** 3, all full benchmark runs, and none failed. The first run passed at 14.181 ms. I then rewrote the mute path to avoid a branch per record; that gave 13.308 ms on the second run and 12.378 ms on the final one.

**Extra checks, using my own scripts (since deleted, along with `tmp/`):**
- **Random inputs:** 400 inputs matched an independent Python reference on everything except alarms, and the SIMD path matched the scalar path on everything including alarms.
- **Alarms:** 100 inputs matched the original program run with the muted and `M` records removed. These inputs contained no clock resets.
- **Speed:** I also timed the harness directly, outside check.py. On the benchmark input with `M` lines stripped, the original took 10.4–11.3 ms and the new version 10.8–11.2 ms. That is about 2% slower on average, which is within the run-to-run noise.

**Hardest part:** working out the undocumented packed SIMD type tables and the aliased spare state fields well enough to send `M` records and muted sensors through the fast loop (muted records update dummy slots) without adding a per-record branch.
