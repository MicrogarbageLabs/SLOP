# Reader of the control version, no. 2

Final answers as returned. File paths replaced.

I read all of the source, one file: `[path]/a.c`. "Proven" means it follows from the visible code. "Guess" means it depends on the external `y`.

Caveat that applies throughout: the visible fast path only runs while more than 12,288 bytes of input remain. The tail of the input, and any small input entirely, goes to `y` line by line. I assume `y` follows the same rules there.

## Q1 (confidence 93; units 70)
`process` parses a newline-separated text log of sensor readings: time, zone/device id, type T/P/H, integer value, checksum. It is a SIMD, four-stream parser.
- It validates each line and rejects bad, out-of-range or stale ones.
- It keeps per-id, per-type count, min, max and smoothed value, plus a count of high-temperature alarms with hysteresis.
- It writes a text report to `O` and returns its length. The capacity `C` is ignored.

Report lines (ids ascending; T, P, H order; only channels with count > 0):
- `z<id> <T|P|H> a=count b=min c=max d=smoothed`, plus ` e=alarms` on T lines only
- `f=total g=accepted h= i= j= k= l=`, where f = g+h+i+j+k (l is excluded)

Guess: temperature, pressure and humidity telemetry. T is probably in 0.1 °C, H in 0.1 %, P in Pa.

## Q2 (confidence 93; negatives 75)
Format: `time,id,type,value,cc\n`. There are exactly four commas, no spaces and no CR.

| Field | Rule |
|---|---|
| time | 1–9 decimal digits, 0–999999999 |
| id | 1–3 digits; must be 0–255 to be usable; leading zeros are fine |
| type | one character: `T`, `P` or `H` |
| value | 1–6 digits, 0–999999. Seven characters fit only if the first is not a digit, i.e. `-` plus 6 digits |
| cc | exactly two **lowercase** hex digits, high nibble first |

- **Checksum:** `cc` is the XOR of every byte before the last comma. That includes the first three commas and excludes the fourth.
- **Negative values:** proven that a line whose first value character is not a digit goes to `y`. Guess: `y` accepts `-` plus 1–6 digits.

## Q3 (confidence 85 overall; steps 3–4 about 60)
1. **Malformed → `h` (proven).**
   - Wrong comma/newline layout or field lengths. This includes blank lines, CRLF, a 10+ digit time, a 4+ digit id, a value over 7 characters, or a missing field.
   - A non-digit in time, id or value.
   - A 7-digit unsigned value.
   - A non-ASCII type byte.
   - Checksum characters such as uppercase hex or `g`.
   - These sub-cases go to `y` instead, presumably also ending in `h` if not a valid negative:
     - newline not within the first 31 bytes (31 or more characters)
     - first value character not a digit
     - the hundreds digit of time not a digit
     - some other non-hex checksum characters, e.g. a space
2. **Checksum mismatch → `y`.** Guess: counted in `i`, which the visible code never increments itself.
3. **Type not T/P/H → `y`.** Guess: malformed (`h`). Its order relative to the checksum test is not visible.
4. **id > 255 (256–999) → `y`.** It is tested ahead of value range: the visible code counts `j` only when id < 256. Guess: it is therefore counted somewhere other than `j`, most likely `h`. Its order relative to the checksum is not visible.
5. **Value out of range → `j`.**
   - Proven: H > 1000 is rejected (1000 is accepted).
   - Proven: non-negative P and T have no reachable upper rejection, since the limit is 999999. T above 1500 is **clamped to 1500 and accepted**, not rejected.
   - Lower limits for negative values are in `y` and unknown. Guess: negative H and P are rejected, and T has some lower limit or clamp.
6. **Stale → `k` (proven).** Time ≤ the last accepted time for that id, across all three types. Equal times are stale.
   - Exception: if last − time > 1,000,000, the line goes to `y`. Exactly 1,000,000 back is still stale.
   - Guess: `y` treats that as a clock reset or wrap, accepts the line, resets the last time and increments `l`.

Rejected lines change no per-id state.

## Q4 (confidence 92 for visible rules; 80 for first-sample handling)
There are 256 ids, all reinitialised on each call.

**Per id**
- **last time:** starts at −1. Shared by T, P and H. Set to the line's time on every accepted line.
- **alarm count:** starts at 0. Driven by T only.

**Per id and type (T, P, H)**
- **count:** starts at 0; +1 per accepted line.
- **min / max:** start at INT_MAX / INT_MIN. Updated with the raw value, after the T clamp to 1500, not with the smoothed value.
- **smoothed value `e`:** starts at the sentinel INT_MIN, meaning "none" (printed as `-`). Afterwards `e += (v − e) / 8`, integer division **truncating toward zero**. It therefore stops moving once |v − e| ≤ 7.
- **first sample of each channel:** handled by `y`. Guess: it sets e = v, count = 1, min = max = v, sets the last time, and runs the alarm test.

**Alarm state (T only; starts off)**
- Tested on the smoothed value after each update.
- Off → on when e ≥ 900; alarm count +1.
- On → off when e < 850; no count.
- Between 850 and 899 the state holds.
- P and H have an empty trigger window, so they never alarm.

## Q5 (confidence 93)
Smoothed path: 800, 812, 823, 832, 840, 847, 853, 858, 863, 867, 871, 874, 877, 879, 881, 883, 885, 886, … 893. It sticks at 893 because (900 − 893)/8 = 0. It never reaches 900, so there is no alarm.

`z<id> T a=1000001 b=800 c=900 d=893 e=0`

- a = 1 + 1,000,000 later lines. If the million includes the first line, a = 1000000.
- Proven: the update rule and the sticking point. Assumed: `y` seeds e = 800 and counts the first line. d = 893 and e = 0 hold for any seed of 893 or less.

## Q6 (confidence 92)
Smoothed path: 1000, 982, … falling to 856. It sticks at 856 because (849 − 856)/8 = 0. The alarm turns on once and never clears, because 856 is not below 850.

`z<id> T a=1000001 b=849 c=1000 d=856 e=1`

- a = 1 + the number of 849 lines, shown here for a million.
- e = 1 whether or not `y` tests the alarm on the first sample, because the second smoothed value (982) is still ≥ 900.
- Assumed: `y` seeds e = 1000 and counts the first line.
