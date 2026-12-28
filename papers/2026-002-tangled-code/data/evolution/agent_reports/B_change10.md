# Final report, version B, change 10

As returned. File paths replaced.

Final check.py output:
```
public tests: 30/30 pass
bench: 12.544 ms  1544.6 MB/s | output correct
```
The unmodified source benched at 11.802 ms (1641.7 MB/s), so the change costs about 6%, from single runs with no noise estimate. My first correct version was 13.025 ms.

check.py runs: 4 in total, 2 failed. All were full runs, but only 3 reached the benchmark.
1. Baseline on the unmodified source: 2/30 pass, as expected because the feature was missing.
2. First version: 30/30 pass.
3. Faster layout: BUILD FAILED, because a macro name clashed.
4. Fixed: 30/30 pass. This is the final output above.

Hardest part: the per-type state record has no spare room for a 64-bit sum, so I had to find somewhere the branch-free hot loop could update it cheaply, without counting stale, duplicate or muted lines.
