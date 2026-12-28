# Final report, version A, change 9

As returned. File paths replaced.

The `M` (mute) record type is in; all public cases pass and speed is unchanged within noise.

**Final check.py output** (`quick`, after a last comment-only edit):
```
public tests: 30/30 pass
```
Last full run, before that edit:
```
public tests: 30/30 pass
bench: 14.114 ms  1372.9 MB/s | output correct
```
The other full run on the new code gave 13.920 ms. The unmodified code took 13.984 ms on the same benchmark file.

**check.py runs:** 4 in total, 3 full and 1 quick. One failed: the deliberate baseline run on the untouched code (0/30, because the new behaviour was missing). Every run after the change passed.

**Hardest part:** muting is unpredictable per record and the 96-byte sensor struct has no spare room, so I kept the flags in a separate array and sent muted measurements to a dummy sensor that is never reported, which avoids a branch that would be mispredicted often.
