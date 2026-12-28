# Reader of the control version, no. 1

Final answers as returned. File paths replaced.

Source read: `[path]/a.c` (the only file). Nothing was run. "Proven" means visible in the code. "Guess" means it depends on the external `y`.

**Q1 (confidence 95)**
`process` parses a text buffer of newline-terminated sensor readings: time, device/zone id 0-255, kind T/P/H, integer value, XOR checksum. It validates each line, rejects bad or non-increasing-time ones, and keeps running statistics per id and kind. It returns the length of a text report:
- One line per non-empty (id, kind), by id then T, P, H: `z<id> <T|P|H> a=count b=min c=max d=smoothed average`, plus `e=high-alarm count` on T lines.
- A totals line, `f=… l=…`.

The code is a SIMD, four-stream fast path. Unusual lines go to `y`.

Guess on the domain: environmental telemetry (temperature, pressure, humidity), with T and H probably in tenths (alarm 90.0, clear 85.0, humidity max 100.0 %).

**Q2 (confidence 93)**
Format: `time,id,kind,value,cc\n`. There are exactly 4 commas, no spaces and no CR.
- **time:** 1-9 decimal digits (0-999999999).
- **id:** 1-3 decimal digits. Only 0-255 has a real slot; 256-999 is handed to `y`. Leading zeros are fine.
- **kind:** one character, exactly `T`, `P` or `H` (uppercase).
- **value:** 1-6 decimal digits. The field may be up to 7 characters, but 7 characters starting with a digit is malformed. So 7 fits only `-` plus 6 digits. Any value whose first character is not a digit goes to `y`; that `-` means a negative number is a strong inference, not visible.
- **cc:** exactly 2 lowercase hex digits, high nibble first. It is the 8-bit XOR of every raw byte before the last comma. That includes the first three commas and excludes the fourth comma.

The longest valid line is 26 characters plus newline. Range limits (Q3) are separate from being well formed. How a final line without `\n` is treated is up to `y`.

**Q3 (confidence 80 overall; the order of the visible parts is about 90)**
1. **Malformed, counter `h`.**
   - Proven: wrong field count or lengths (time not 1-9, id not 1-3, kind not 1, value not 1-7, cc not 2), a non-digit in a numeric field, a 7-character value starting with a digit, or a checksum character beyond the lowercase-hex range (e.g. uppercase).
   - Handed to `y`, presumably also `h`: 31 or more characters before the newline, junk after a leading `-`, an unknown kind, id > 255. For id > 255 the code deliberately avoids the range counter, so `h` is likely but could be another counter. Its order relative to the checksum is not visible.
2. **Checksum mismatch.** Proven: it is not accepted on the fast path, not counted in `h` there, and is sent to `y`. Guess: counter `i`, the only partition counter left unused.
3. **Value out of range, counter `j`.** Proven: H > 1000 (1000 is fine). T and P have a nominal limit of 999999, which 6 digits cannot exceed. T > 1500 is not rejected; it is clamped to 1500. Guess: lower limits live in `y` and are unknown. Negative H is probably rejected; negative P or very low T is undetermined.
4. **Stale or duplicate time, counter `k`.** Proven: rejected if time ≤ the id's last accepted time and is behind it by 0 to 1,000,000 inclusive. The clock is shared by that id's T, P and H.
   - If it is behind by more than 1,000,000 (≥ 1,000,001), the line goes to `y`. Guess: it is treated as a clock restart/wrap, accepted, the clock is set to the new time, and `l` is incremented.
   - Evidence: the total is `f = g+h+i+j+k` and omits `l`, so `l` looks informational rather than a rejection class.
   - There is no limit on forward jumps.

`g` is the number of accepted lines.

**Q4 (confidence 92 for visible rules, 85 for first-sample rules)**

State is reset at each call. Rejected lines change nothing.

Per id:
- **Last time:** starts at -1, so time 0 is acceptable. Set to the line's time on every accepted line of any kind.
- **Alarm count (`e=`):** starts at 0.

Per id and kind (T, P, H):
- **Count (`a=`):** starts at 0, +1 per accepted line.
- **Min (`b=`) and max (`c=`):** start at INT_MAX and INT_MIN. Updated with the value after T is clamped to at most 1500.
- **Smoothed average (`d=`):** starts "unset" (INT_MIN, would print `-`). The first sample of each kind goes to `y`; guess: avg = first value. After that, proven: `avg += (value − avg)/8`, integer division truncating toward zero. It therefore stalls once within 7 of a constant input.

Alarm state, T only, per id, starts off. It is evaluated on the updated average, not the raw value:
- Off, and avg ≥ 900: turn on, alarm count +1.
- On, and avg < 850: turn off, no count change.
- 850-899 holds the current state. P and H never alarm.

Guess: the same alarm check runs on the first sample inside `y`.

**Q5 (confidence 93)**
`a=1000001 b=800 c=900 d=893 e=0`
- The count is 1 + 1,000,000. If "a million" includes the first line, a=1000000.
- The average climbs from 800 and stalls at 893, because (900−893)/8 truncates to 0. It never reaches 900, so there is no alarm.
- The only assumption is that `y` seeds the average with the first value, 800.

**Q6 (confidence 92)**
`a=1+N b=849 c=1000 d=856 e=1`, where N is the number of 849 lines (a=1000001 for a million).
- The average falls from 1000 and stalls at 856, because (849−856)/8 truncates to 0.
- The alarm is raised once and never clears, since 856 ≥ 850. The internal state stays on.
- e=1 holds even if `y` skips the alarm check on the first sample, because the next average is 982 ≥ 900.
- The only assumption is again that the average is seeded with the first value.
