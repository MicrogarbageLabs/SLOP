# Final report, version B, change 3

As returned. File paths replaced.

The `dup` change is done in `[path]/a.c`, and all public cases pass.

Final check.py output:
```
public tests: 30/30 pass
bench: 8.986 ms  2170.8 MB/s | output correct
```

**check.py runs:** 4, all full benchmark runs and no `quick` runs. One failed: the baseline run on the untouched source, which scored 0/30 and output WRONG as expected, because the `dup` field did not exist yet. All 3 runs after I started editing passed 30/30 with correct bench output.

**Speed:**

| Run | Time |
|---|---|
| Untouched source | 8.657 ms |
| First working version | 9.163 ms |
| Second version | 8.980 ms |
| Final version | 8.986 ms |

The final version is about 4% slower than the baseline. Each figure is a single check.py run, so I can't say how much of that is noise.

**Hardest part:** in the fast loop, malformed and out-of-range lines go to fake sensors whose stored time equalled their zeroed time, so they looked exactly like duplicates; I had to change that stored time and check that the code correcting the stale count afterwards still balanced.

