# Final report, version A, change 4

As returned. File paths replaced.

The change is done, in `src/` only, with no extra files left there.

Final `python check.py` output:
```
public tests: 30/30 pass
bench: 13.024 ms  1485.5 MB/s | output correct
```

**check.py runs:** 3 in total, all with the benchmark. None failed.
- Run 1, the change itself: 14.067 ms.
- Run 2, a trial that prefetched sensor state: 15.086 ms, so I reverted it.
- Run 3, the final code: 13.024 ms. It differs from run 1 only in the wording of a comment, so the gap between them is noise.

I did not benchmark the original code, so I have no before/after speed comparison.

**Hardest part:** spotting the hidden dependency in the SIMD number conversion, where the ninth time digit is packed at bit 10, directly above a 3-digit sensor id, and had to move to bit 14 so that 4-digit ids up to 9999 don't corrupt the time or slip past the range check.
