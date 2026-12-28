# Reader of the tangled version, no. 1

Final answers as returned. File paths replaced.

All source is one file, `a.c`. `y()` is the scalar per-line parser. The AVX2 code in `process` is a 4-stream bulk version of the same rules and defers unusual lines to `y()`. I checked the two for equivalence by reading only.

**Q1 (confidence 96)**
`process(I, N, O, C)` parses a newline-separated text log of checksummed sensor telemetry: timestamp, sensor ID 0–255, channel T/P/H, integer value, checksum. T/P/H are presumably temperature, pressure and humidity, with T and H apparently in tenths. It validates each line, drops bad, stale or duplicate readings, and detects clock resets. For each sensor and channel it keeps count, min, max and a 1/8-weight moving average, plus a high-temperature alarm count with hysteresis. It writes a text report and returns its length:
- one line per sensor/channel with data: `s<ID> <T|P|H> n= min= max= ema=`, plus `alarms=` for T
- a final line: `lines= ok= bad= crc= range= stale= resets=`

State is reinitialised on every call. The output capacity `C` is ignored.

**Q2 (confidence 97)**
Format: `<time>,<sensor>,<type>,<value>,<ck>`, ended by `\n`; the last line may end at end of input instead. No spaces, CR, `+` or trailing characters are allowed.
- **time:** 1–9 decimal digits (0–999999999).
- **sensor:** 1–3 decimal digits, value ≤ 255.
- **type:** exactly one uppercase character: `T`, `P` or `H`.
- **value:** optional single `-`, then 1–6 decimal digits (−999999 to 999999). The minus is syntactically legal for every type.
- **ck:** exactly 2 lowercase hex digits (`0-9a-f`), high nibble first. It is the 8-bit XOR of every byte before the final comma. That includes the three earlier commas, the type letter and any minus sign, and excludes the final comma.

Leading zeros are allowed within the digit limits. `-0` is legal and equals 0.

**Q3 (confidence 96)**
The first match wins, and each rejected line increments exactly one counter:
1. **bad:** any violation of the Q2 syntax. This includes an empty line, too many digits, sensor > 255, an unknown type, a checksum field that is not exactly 2 characters, and uppercase or non-hex checksum characters.
2. **crc:** the checksum is well formed but does not equal the computed XOR.
3. **range:** P with value < 0, or H with value < 0 or > 1000. P has no upper limit beyond 6 digits. T is never range-rejected; it is clamped later.
4. **stale:** time ≤ the sensor's last accepted time, and last − time ≤ 1,000,000. Equal timestamps are therefore stale, even on a different channel, because the clock is shared by the sensor's T/P/H.

If last − time > 1,000,000, the line is not rejected. It counts as a clock reset (`resets`++) and is accepted. Rejected lines change no sensor state, including the last time.

**Q4 (confidence 95)**

Per sensor (256 of them):
- **Last time**, initially −1, so time 0 is acceptable. It is set to the line's time on every accepted line, including a backward jump on a reset.
- **Alarm count**, initially 0. It is never cleared by a reset.
- **Alarm active flag**, T channel only, initially off. It is encoded in the T channel's `a`/`b` window fields. The same fields for P and H are 0/0 and never fire.

Per sensor and channel (T, P, H):
- **n** = 0, **min** = INT_MAX, **max** = INT_MIN, **ema** = unset (INT_MIN sentinel).

Update order for a line that passes the syntax, checksum and range checks:
1. If time ≤ last: when last − time ≤ 1,000,000 the line is stale, so stop. Otherwise it is a reset: global `resets`++, ema of all three channels becomes unset, and the alarm flag goes off. n, min, max and the alarm count are kept.
2. last = time.
3. T only: clamp the value to [−400, 1500]. The clamped value is used for everything below.
4. n++; min and max are updated.
5. If ema is unset, ema = value. Otherwise ema += (value − ema) / 8, using C integer division that truncates toward zero. An ema within 7 of the value therefore does not move.
6. T only, using the new ema:
   - flag off and ema ≥ 900: flag on, alarm count++
   - flag on and ema < 850: flag off, no count change
   - otherwise no change

   There is at most one transition per accepted line. The first reading, or the first after a reset, can trigger the alarm immediately.

In the report, channels with n = 0 are omitted. An ema still unset after a reset prints as `-`.


---

**P1 (98)**
- **Time 4000000:** the difference is exactly 1,000,000, so the line is stale. `stale`++ and no state changes; the last time stays 5000000.
- **Time 3999999:** the difference is 1,000,001, so it is a clock reset and the line is accepted.
  - `resets`++, the ema of all three channels is unset, and the alarm flag goes off.
  - The last time becomes 3999999, and the line's own channel gets n++, min/max updated and ema = its value.
  - n, min, max and the alarm count are otherwise kept.

**P2 (97)**
`s<ID> T n=10 min=950 max=950 ema=- alarms=1`

The reset unsets the T ema (printed as `-`) and turns the alarm off, but keeps n, min, max and the count. This assumes no later T line is accepted.

**P3 (97)**
ema=893, alarms=0. The ema stops once 900 − ema = 7, because 7/8 truncates to 0. It never reaches 900.

**P4 (97)**
ema=856, alarms=1, and the alarm is still **on** at the end. The ema sticks 7 above 849, and turning off needs ema < 850.

**P5 (98)**
Yes, it is accepted. T is never range-rejected, only clamped to 1500, so min=1500, max=1500, ema=1500. It also gives n=1 and turns the alarm on immediately (alarms=1).

**P6 (98)**
`crc`, provided the last field is two lowercase hex digits with the wrong value. The checksum is tested before the range. If the field is not two lowercase hex digits, `bad` goes up instead.

**P7 (97)**
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
- Every line ends with a newline.
- −900 is clamped to −400, and −1350/8 = −168, so ema = 950 − 168 = 782.
- The P line for sensor 7 is stale because time 11 was already used by its T line.
- Sensor 3 is range-rejected, so it has no line.

**P8 (91)**

**New state:** one streak counter per source, for T only.

**Rule, on each accepted T reading, after the ema update:**
- Alarm off and ema ≥ 900: streak++. When it reaches 3, turn the alarm on, do `c`++ and set the streak to 0.
- Alarm off and ema < 900: streak = 0.
- Alarm on: the off rule (ema < 850) is unchanged, and the streak stays 0.

P/H lines and rejected lines must neither advance nor break the streak.

**Places that must change:**
1. `y()`, line 68: the scalar alarm step.
2. `process`, line 155: the duplicate alarm step in the fast loop. Both must change identically, because which one handles a line depends on input size and line shape.
3. `y()`, line 64: the clock-reset branch must zero the streak. The resetting line, if T with ema ≥ 900, then counts as 1. This is the only reset code, since the fast loop sends resets to `y()`.
4. `process`, line 98: per-call initialisation to 0.
5. The `S`/`R` structs, if a field is added (see layout below).

The report code needs no change.

**What gets in the way:**
- **Fused window test.** `(u)(ema - a) < b` encodes both the alarm flag and the threshold, and fires only on a transition. An ema < 900 while the alarm is off does not enter the branch, so there is nowhere to clear the streak. An extra test is needed on the common path.
- **Stale lines run the same code.** In the fast loop the `cmov` asm turns a stale line into a no-op by setting v = old ema, and it still reaches line 155. That is harmless today, but a stale T line would wrongly advance the streak. Gate it on `Z`, which is −1 for accepted and 0 for stale after the shift.
- **P/H share the code.** They are excluded only by `b` = 0. The streak update, especially the clear, needs an explicit T test such as `s == z->s`.
- **Hard-coded layout.** `S` is 24 bytes and `R` is exactly 80 with no padding. Growing `R` means changing:
  - the ×80 stride, written as `<<6` plus `<<4` (line 133)
  - the `80000` and `h<81` constants in `UN` (line 93)
  - `d5`'s 0/24/48 channel offsets (line 33), if `S` changes size or order

**Easiest way round the layout:** store the streak in the P channel's unused `a` field (`s[1].a`). With `b` = 0 its window never fires whatever `a` holds, and line 98 already zeroes it. Alternatively, use a separate 256-entry array.

**P9 (96)**

Yes. The ema is an integer and `(value − ema)/8` truncates toward zero, so any difference of 7 or less produces no movement. The ema stalls up to 7 units short of a steady input, on whichever side it approached from. The result depends on history and does not converge to the input.

- **Missed alarm:** T=800, then 900 forever, stalls at 893 and never alarms (P3). Approaching from below, a steady input must be at least 907 to trigger.
- **Alarm stuck on:** T=1000, then 849 forever, stalls at 856 and never clears (P4). A steady input must be 842 or lower to clear it.
- **Same input, different result:** a source whose first reading is 900 alarms at once with ema=900, while one that started at 800 reads 893 forever.
- **Small signals vanish:** P=0, then 7 forever, reports ema=0.

If the units are tenths, the error is up to 0.7 of a unit. The usual fix is to keep the ema in scaled fixed point (for example ×8 or ×256) and round only for output. Both copies of the arithmetic (lines 67 and 154) would need it, along with the alarm window constants and the stale-line trick that substitutes the old ema for the value.
