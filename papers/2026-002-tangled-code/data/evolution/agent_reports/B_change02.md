# Final report, version B, change 2

As returned. File paths replaced.

The `V` record type is in `[path]/a.c`, the only file in `src/`.

**Final check.py output (full run):**
```
public tests: 30/30 pass
bench: 11.415 ms  1708.9 MB/s | output correct
```

**check.py runs:** 1 in total (a full benchmark run), 0 failed.

**Extra checks, run outside check.py with my own random inputs:**
- 60 random files with `V` records: the fast path and the scalar-only path of the new code gave identical output. This does not test for a misreading of the spec that both paths share.
- 60 random files without `V` records: the new code and the original program gave identical output.
- My first random generator computed the checksum wrongly, so nearly every line was rejected. I fixed it and reran; the results above are from the fixed version.
- Speed on a `V`-free input was 1847-1868 MB/s for the new code and 1832-1844 MB/s for the original, so no slowdown.
- I built these test programs by hand with check.py's gcc flags and timed them several times. That included three 60-repetition runs of each program on `public/bench.in`, which are not counted as check.py runs.
- I deleted all my temporary test files.

**Hardest part:** finding the hidden constants tied to the old three-type layout: the vector lookup on the type letter's bits, where `V` collided with `T`, and the 80-byte-per-sensor offsets, including the disguised 80000/81 range check that undoes the bad/range counts.

