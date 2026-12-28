# Final report, version B, change 6

As returned. File paths replaced.

The CRLF change is done, in `[path]/a.c`. It passes all public cases and the benchmark output is correct.

Final `check.py` output:
```
public tests: 30/30 pass
bench: 12.215 ms  1598.2 MB/s | output correct
```

**check.py runs:** 4 in total, 3 full and 1 quick. 3 of them did not pass:
1. Full run on the untouched source. I lost its output through a shell redirect mistake. The original source fails the CRLF cases, so I count this run as failed.
2. Full run that stopped at a build failure: a missing declaration in my edit.
3. Quick run with 25/30 passing: a logic error in my first design.
4. Full run, the final one above: all passing.

**Extra checks outside check.py:**
- I ran 160 randomised old-versus-new comparisons: the new build on CRLF or mixed input against the original build on the same input with the `\r` stripped. There were no differences.
- I also ran the harness benchmark directly on both builds, 3 times each, outside `check.py`. The new build took 10.9–11.2 ms and the original 10.75–11.0 ms, so it is about 1–4% slower. The original treats CRLF lines as bad, so the two are not doing identical work.

**Hardest part:** the vectorised fast path silently counts any line under 32 bytes with an unexpected comma/newline layout as `bad` instead of sending it to the slow parser, so the `\r` had to be handled inside the vector newline mask, including a false match at byte 30 of the 32-byte window.

