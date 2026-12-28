# Final report, version A, change 1

As returned. File paths replaced.

Final `python check.py` output:

```
public tests: 30/30 pass
bench: 16.717 ms  1161.2 MB/s | output correct
```

**Runs:** I made 2 check.py runs, both full benchmarks. One failed: the baseline run on the untouched code, before any edit (2/30 pass, 17.620 ms, output WRONG as expected). The only run after my change passed.

**Hardest part:** fitting the "3 in a row" run into the existing per-sensor alarm state without growing the 64-byte sensor struct or adding an unpredictable branch. I solved it by replacing the on/off flag with a small alarm level (0 to 3, where 3 means on). The change is only in `[path]/sensor_bank.h`.
