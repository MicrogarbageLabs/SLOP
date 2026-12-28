# Final report, version B, change 5

As returned. File paths replaced.

The change is done in `[path]/a.c`, and `src/` has no extra files.

**Final `python check.py` output:**
```
public tests: 30/30 pass
bench: 9.550 ms  2026.0 MB/s | output correct
```

**check.py runs:** 2, both full benchmark runs. The first failed: 25/30 public cases passed and the bench output was wrong. The second passed everything.

**Extra testing outside check.py:**
- **Differential fuzz:** I ran 150 random inputs through the original and the new binary and found 0 mismatches. With the `last=` fields removed the output was identical to the original's, and the `last` values matched an independent Python model. The inputs covered clock resets, stale and duplicate records, bad checksums, junk lines and negative values. Before the fix, the same fuzz showed 77 mismatches.
- **Speed:** in side-by-side harness runs the original took about 9.35 ms and the new version about 9.55 ms, so it is roughly 2–3% slower.

**Hardest part:** widening the per-sensor record from 96 to 128 bytes silently broke a magic constant elsewhere (98304 = 1024 × 96, used to recognise the reject slots when undoing counts), which moved some stale records into the `bad` count and caused the one failed run.

