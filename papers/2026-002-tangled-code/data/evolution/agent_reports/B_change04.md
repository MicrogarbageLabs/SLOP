# Final report, version B, change 4

As returned. File paths replaced.

The change is done, in `[path]/a.c` (the only file in `src/`).

Final check.py output:
```
public tests: 30/30 pass
bench: 9.281 ms  2084.7 MB/s | output correct
```

**check.py runs:** 1 (a full run with the benchmark), 0 failed. I also ran the built harness directly outside check.py for timing (about 20 timed runs of 40 reps). That matters if you count benchmark effort against the limit of 4.

**Extra checks:**
- **Fuzzing:** 100 generated inputs gave the same output from the fast path, the slow path only, and a separate Python reference I wrote. The Python reference did not check alarm counts; those were only compared between the fast and slow paths.
- **Speed against the original:** on the benchmark input with ids remapped to 0-255, the original took about 32.2 ms and the new version 32.1 to 32.4 ms, with identical output.

**Hardest part:** 4-digit ids add line shapes to the SIMD parser's collision-free lookup table, so I had to search for a new hash multiplier and double the table to 2048 slots (no multiplier worked at 1024), while also stopping ids 1024-9999 from aliasing onto valid sensors or the internal dummy slots.

I deleted the `tmp/` folder, which held check.py's build output and my test scripts; check.py recreates it on the next run.
