# Reader of the tuned version, no. 1

Final answers as returned. File paths replaced.

**Q1.** (confidence 97)
`process` parses a newline-separated text log of sensor readings. Each line holds a timestamp, a sensor id 0-255, a type (T temperature, P pressure, H humidity), an integer value and an XOR checksum. It validates each line, drops stale ones, detects clock resets, and keeps statistics per sensor and type: count, min, max, a smoothed average (EMA), plus a temperature alarm count with hysteresis. It writes a text report to `out` and returns its length:
- One line per sensor/type with at least one accepted record, ordered by sensor, then T, P, H: `s<id> <K> n= min= max= ema=` (`ema=-` if none), plus ` alarms=` for T only.
- A final line: `lines= ok= bad= crc= range= stale= resets=`.

`cap` is ignored.

**Q2.** (confidence 96)
Format: `time,sensor,type,value,check`. There are exactly four commas, no spaces, no `+` and no trailing CR. Total length is 10-26 bytes, excluding the newline.
- **time:** 1-9 decimal digits, unsigned (0-999999999).
- **sensor:** 1-3 digits, numeric value 0-255.
- **type:** exactly one uppercase `T`, `P` or `H`.
- **value:** optional `-`, then 1-6 digits (-999999 to 999999). `-0` is legal.
- **check:** exactly two lowercase hex characters (`0-9a-f`), high nibble first. It is the XOR of all bytes of the line before the last comma. That includes the first three commas but excludes the last comma, the check itself and the newline.

Leading zeros are allowed in the numeric fields, within the digit limits. Lines end with `\n`. A last line without `\n` is still processed, and a final `\n` does not create an extra line. An empty line counts as a line and is malformed.

**Q3.** (confidence 96)
The first match wins, and each failing line is counted in exactly one tally.
1. **bad (malformed):** any breach of Q2:
   - length <10 or >26
   - wrong, missing or extra separator, or a non-digit in a number
   - time not 1-9 digits, sensor not 1-3 digits, or value not 1-6 digits
   - sensor >255
   - type not T/P/H
   - check characters not lowercase hex (uppercase hex lands here, not in crc)
2. **crc:** the check is well-formed hex but does not equal the computed XOR.
3. **range:** P with value <0, or H with value <0 or >1000. P has no upper limit beyond its 6 digits (999999). T is never rejected for range; it is clamped to [-400, 1500].
4. **stale:** time <= the sensor's last accepted time and (last - time) <= 1,000,000. An equal time is stale, and going back exactly 1,000,000 is stale. Going back 1,000,001 or more is not a failure: it is a clock reset and the line is accepted.

ok = lines - bad - crc - range - stale. Resets are counted separately and those lines are included in ok.

**Q4.** (confidence 96)
There are 256 sensors. Only accepted records change sensor state; bad, crc, range and stale lines change nothing but their tallies.

Per sensor:
- **last_time:** starts at -1, so the first record is always newer. It is shared by all three types. Set to the record's time on every accepted record, including after a reset (so it can move backwards).
- **alarm_on:** starts at 0; effectively temperature only (an array of 3 exists, but P and H thresholds are INT32_MAX and unreachable).
- **alarm_count:** starts at 0; never reset.

Per sensor and type (T, P, H):
- **count:** starts at 0.
- **min:** starts at INT32_MAX.
- **max:** starts at INT32_MIN.
- **ema:** starts at "none" (INT32_MIN).

Rules for a record that passes checks 1-3, in order:
1. If time <= last_time: when last_time - time <= 1,000,000, count it as stale and stop. Otherwise it is a clock reset: global resets++, and for all three types of that sensor ema becomes "none" and alarm_on becomes 0. Count, min, max and alarm_count are kept.
2. last_time = time.
3. For the record's type: count++, min = min(min, v), max = max(max, v). For T, v is the clamped value.
4. If ema is "none", ema = v. Otherwise ema += (v - ema) / 8, using C integer division truncating toward zero (so differences under 8 in magnitude cause no change).
5. T only, using the new ema:
   - alarm off: turns on if ema >= 900, and alarm_count++.
   - alarm on: stays on while ema >= 850, and turns off if ema < 850 (no count change).

   The first T value, or the first after a reset, can raise the alarm immediately. An alarm cleared by a reset is counted again if it re-triggers.

---

**P1.** (confidence 98)
- Time 4000000: the step back is exactly 1,000,000, so the line is stale. stale++, and no sensor state changes (last_time stays 5000000).
- Time 3999999: the step back is 1,000,001, so it is a clock reset. The line is accepted and resets++. All three emas of that sensor become "none" and its alarm goes off. last_time becomes 3999999 and the reading is applied, so its own type's ema = its value. Counts, min, max and alarm count are kept.

**P2.** (confidence 97)
`s<id> T n=10 min=950 max=950 ema=- alarms=1`
The P line's reset cleared the T ema and switched the alarm off, but the alarm count stays. This assumes no later T reading.

**P3.** (confidence 97)
ema=893, alarms=0. The ema stops once the difference is 7, because 7/8 truncates to 0. It never reaches 900.

**P4.** (confidence 97)
ema=856, alarms=1, and the alarm is still ON at the end. It turned on at the first reading. The ema sticks at 849+7 = 856, which is >= 850, so it never clears.

**P5.** (confidence 98)
Yes, it is accepted, with the value clamped to 1500. min = max = ema = 1500. The alarm also turns on at once (alarms=1). It is not counted in range.

**P6.** (confidence 96)
`crc`, provided the wrong field is still two lowercase hex characters; the check is tested before range. If the field is not lowercase hex, `bad` goes up instead. `range` never does.

**P7.** (confidence 96)
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
Each line ends with a newline.
- -900 is clamped to -400, and ema = 950 + trunc(-1350/8) = 950 - 168 = 782.
- The P line at time 11 is stale because last_time is shared across types.
- Sensor 3 gets no line because its only record was rejected for range.

**P8.** (confidence 91)

All functional changes are in `sensor_bank.h`.

*New state:* a per-sensor streak of consecutive accepted T readings with ema >= 900 while the alarm is off (0-2 is enough).

*Places to change:*
1. **`struct sensor`:** add the streak, e.g. `uint8_t alarm_streak`.
2. **Constants:** add one for the required 3 readings.
3. **`update_alarm`:** the main change. When off: if ema >= 900, streak++, else streak = 0. At 3, set alarm_on = 1, alarm_count++ and streak = 0. When on: unchanged, turns off if ema < 850.
4. **`forget_averages`:** zero the streak (clock reset).
5. **`ALARM_THRESHOLD` and its comment** ("on after a record if ema >= threshold"): no longer the whole rule.

*Where the streak must be zero:*
- At init. The `memset` in `init_sensor_bank` already does this.
- On a clock reset triggered by any type.
- On any accepted T reading with ema < 900 while off.
- When the alarm turns on, so it is clean once the alarm turns off again.

It must not change on P or H readings, or on stale, crc, range or bad lines. Those rejected lines never reach `update_alarm`, so they need no code.

*What gets in the way:*
- **`update_alarm` runs for every type without a branch.** P and H are disabled only by an INT32_MAX threshold, so they yield is_on = 0. A single per-sensor streak updated naively would be zeroed by every interleaved P or H line. Guard on `kind == KIND_TEMPERATURE`, or index the streak by kind.
- **The body runs only when `is_on != was_on`.** The streak must also be reset when off and ema < 900, where the two are equal, so that logic must sit outside this test.
- **`alarm_on` is used directly as the index into a 2-column table** and is_on is a 0/1 comparison result that is also added to alarm_count. Storing a streak in alarm_on would read out of bounds unless the table gets 4 columns ({900, 900, 900, 850} for T) and the transition and counting logic is rewritten.
- **`struct sensor` is asserted to be exactly 64 bytes.** It holds 60 bytes of data and padding: 1 padding byte after `alarm_on[3]` and 4 at the end. One uint8_t fits in the first gap. A uint8_t[3] also fits, since channels then move from offset 12 to 16 and the total is still 64. Three uint32_t would break the assert.

The scanner, converter, `process.c` and `report.c` need no change, since the report only prints alarm_count. The SPEC.md mentioned in `process.c` is not in the folder but would need updating.

**P9.** (confidence 95)
Yes. `ema += (value - ema) / 8` is integer division truncating toward zero, and no remainder is kept. Any difference of 7 or less changes nothing, so the ema has a dead band of +/-7 and a steady input never converges fully. It stops 7 short, on the side it came from, so the result depends on history.

Examples:
- H = 0 once, then 7 forever: ema stays 0.
- T = 800, then 900 forever: ema sticks at 893 and the alarm never fires. Approached from more than 7 below, a constant T must be at least 907 to trigger it.
- T = 1000, then 849 forever: ema sticks at 856 and the alarm never clears. A constant T must be 842 or lower to clear it.

The effective alarm limits for steady inputs are therefore about 907 and 842, not 900 and 850. Also, the first reading (or the first after a clock reset) seeds the ema directly, so a single T spike >= 900 there raises an alarm with no smoothing. There is no overflow risk, as values are limited to 6 digits.

A fix would be to store the ema at higher precision (scaled, e.g. x8 or more) or round the step, but this changes reported results.
