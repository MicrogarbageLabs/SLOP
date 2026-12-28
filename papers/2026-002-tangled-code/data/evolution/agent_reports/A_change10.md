# Final report, version A, change 10

As returned. File paths replaced.

Final `check.py` output:

```
public tests: 30/30 pass
bench: 13.988 ms  1385.3 MB/s | output correct
```

**Runs:** 2 `check.py` runs, both full benchmark runs. One failed: the baseline I ran on purpose before editing (2/30 pass, output wrong as expected, 13.961 ms, 1387.9 MB/s). The only run after the change passed, so there were 0 failures on edited code.

**Hardest part:** finding room for the 64-bit sums without slowing the hot path. I put them next to the sensor's other per-type fields, so `struct sensor` grows from 96 to 128 bytes (exactly two cache lines) and each channel stays at 16 bytes.
