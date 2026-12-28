# Final report, version A, change 3

As returned. File paths replaced.

Final check.py output:
```
public tests: 30/30 pass
bench: 15.337 ms  1271.9 MB/s | output correct
```
I ran check.py 2 times, both full benchmark runs, and 0 failed. I did not benchmark the original code, so I have no before/after speed comparison; the added work is only in the rarely taken path for records that are not newer.

Hardest part: seeing that `ok` is computed by subtracting the fault counters, so the new duplicate counter also had to be subtracted there to keep `ok` unchanged.
