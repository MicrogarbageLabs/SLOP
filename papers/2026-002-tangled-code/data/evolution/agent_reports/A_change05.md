# Final report, version A, change 5

As returned. File paths replaced.

Change done in `src/sensor_bank.h` and `src/report.c`.

Final check.py output (I kept only the last line of the final run; the "30/30" line is from the full run just before it, on identical code):
```
public tests: 30/30 pass
bench: 13.173 ms  1468.8 MB/s | output correct
```
The run before it gave 12.858 ms, 1504.7 MB/s, output correct. The unmodified code measured 14.374 ms, 1346.0 MB/s, so there is no speed loss beyond noise.

check.py runs: 3, all full benchmark runs. The first was a deliberate baseline before any edit, so its output was WRONG against the new expected results. Both runs after the change succeeded, so none of the change's own runs failed.

Hardest part: choosing where to store the new value without hurting the cache layout. I put it in the sensor header next to `last_time` and aligned the struct to 32 bytes, so channels stay at 16 bytes; each sensor grows from 80 to 96 bytes.
