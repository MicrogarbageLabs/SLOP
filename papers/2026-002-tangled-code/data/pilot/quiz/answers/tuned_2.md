# Reader of the tuned version, no. 2

Final answers as returned. File paths replaced.

**Q1 (confidence 97)**
`process` parses a newline-separated text log of sensor readings: timestamp, sensor id 0–255, type T/P/H (temperature, pressure, humidity), integer value and an XOR checksum. It validates each line, drops bad, corrupt, out-of-range or stale ones, and keeps running statistics per sensor and type. It then writes a text report to `out` and returns its length (`cap` is ignored).
- One row per sensor/type with at least one accepted record, by sensor id, then T, P, H: `s<id> <K> n= min= max= ema=` (T rows add `alarms=`). `ema=-` means no average.
- A final row: `lines= ok= bad= crc= range= stale= resets=`.

Values look like tenths of a unit (e.g. -40.0..150.0 °C, 0..100.0 %); that is inferred, not stated in the code.

**Q2 (confidence 96)**
Form: `time,sensor,type,value,check`. There are exactly four commas and no spaces, `+`, CR or other extra characters. Total length is 10–26 bytes, excluding the newline.
- **time**: 1–9 decimal digits, unsigned (0..999999999).
- **sensor**: 1–3 digits, numerically 0..255.
- **type**: exactly one uppercase `T`, `P` or `H`.
- **value**: optional single `-`, then 1–6 digits (-999999..999999 syntactically).
- **check**: exactly two lowercase hex characters (`0-9a-f`), high nibble first. It is the 8-bit XOR of every byte of the line before the last comma. That includes the first three commas and any minus, and excludes the last comma and the check itself.

Leading zeros are allowed within the digit limits, and `-0` is allowed (equals 0). The last line may lack a trailing newline. A trailing newline does not create an extra line, but blank lines elsewhere count as lines and are malformed.

**Q3 (confidence 97)**
The first match wins, and each rejected line is counted once:
1. **Malformed (`bad`)**: any violation of Q2's form.
   - length <10 or >26
   - wrong or missing separators, or illegal characters
   - time not 1–9 digits
   - sensor not 1–3 digits, or >255
   - type not T/P/H
   - value not `-`? plus 1–6 digits
   - check not two lowercase hex characters (uppercase hex is `bad`, not `crc`)
2. **Checksum mismatch (`crc`)**: the check is valid lowercase hex but differs from the computed XOR.
3. **Out of range (`range`)**:
   - P: value < 0. The coded upper limit is INT32_MAX, so 999999 is the practical maximum.
   - H: value < 0 or > 1000.
   - T: never rejected for range. It is clamped to -400..1500 and accepted.
4. **Stale (`stale`)**: time <= the sensor's last accepted time, and last - time <= 1,000,000. An equal timestamp is stale, and so is going back exactly 1,000,000.

Going back by more than 1,000,000 (at least 1,000,001) is not a rejection. It counts as a clock reset (`resets`) and the record is accepted. ok = lines - bad - crc - range - stale.

**Q4 (confidence 97)**
Entities are 256 sensors. Only accepted records change their state; rejected lines (bad, crc, range, stale) change nothing in it.

*Per sensor, shared by all three types:*
- **last_time**: starts at -1, so the first record is always newer. Set to the record's time on every accepted record, including a backwards one after a reset.

*Per sensor, temperature only in effect:*
- **alarm_on**: starts off. It is stored per type, but the P and H thresholds are INT32_MAX, so those never turn on. It is evaluated after each accepted T record using the newly updated T ema:
  - if off, it turns on when ema >= 900
  - if on, it stays on while ema >= 850 and turns off when ema < 850
- **alarm_count**: starts at 0. +1 on each off→on transition. Never decremented or cleared.

*Per sensor and type (T, P, H channels):*
- **count**: starts at 0, +1 per accepted record.
- **min / max**: start at INT32_MAX / INT32_MIN. Updated with the value (for T, the clamped value).
- **ema**: starts at "none" (INT32_MIN).
  - If none, ema = value.
  - Otherwise ema += (value - ema) / 8, in integer division truncating toward zero. A difference of magnitude under 8 therefore changes nothing.

*Clock reset* (last_time - time > 1,000,000), applied before the record itself is processed:
- The global `resets` counter goes up by 1.
- For that sensor, the ema of all three types becomes "none" and the alarm is switched off.
- count, min, max and alarm_count are kept.
- The record is then applied normally: last_time = time, and its type's ema = value. If it is a T value >= 900, the alarm turns on again at once and is counted again.
- The other types' ema stays "none" (reported as `-`) until their next accepted record.

*Order for an accepted record:* staleness/reset check → last_time → count, min, max → ema → alarm.

---

**P1 (99)**
- Time 4000000: the step back is exactly 1,000,000, which does not exceed the limit. The line is rejected as stale (`stale`+1) and no sensor state changes.
- Time 3999999: the step back is 1,000,001, so it is a clock reset and the line is accepted. `resets`+1. The ema of all three types is cleared and the alarm is switched off. Counts, min, max and alarm count are kept. Then last_time = 3999999, and the line's own type restarts with ema = value.

**P2 (98)**
`n=10 min=950 max=950 ema=- alarms=1`
The alarm fired on the first reading. The reset cleared the T ema and the alarm-on flag, but not the statistics or the alarm count. The P line does not add to T's n.

**P3 (98)**
ema=893, alarms=0. The ema climbs until the gap is 7, and 7/8 truncates to 0. It sticks at 893 and never reaches 900.

**P4 (98)**
ema=856, alarms=1, and the alarm is still **on** at the end. The first reading turns it on. The ema falls until the gap is -7, and -7/8 truncates to 0. It sticks at 856, which is >= 850.

**P5 (99)**
Yes, it is accepted. The value is clamped to 1500, so min = max = ema = 1500, n=1, and the alarm turns on (alarms=1).

**P6 (98)**
`crc`, because the checksum is tested before the range. This assumes the wrong field is still two lowercase hex characters; otherwise the line counts as `bad`.

**P7 (98)**
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
- -900 is clamped to -400, and the ema becomes 950 + (-1350/8 = -168) = 782.
- The P line for sensor 7 is stale because its time equals the last one.
- Sensor 3 has no accepted record, so it has no row.
- Each row, including the last, ends with a newline.

**P8 (93)**
*New state:* one small counter per sensor, e.g. `uint8_t alarm_streak`, holding consecutive accepted T readings with ema >= 900.

*Changes, all in `sensor_bank.h`:*
1. **`struct sensor`**: add the counter.
2. **`update_alarm`**: the main change, for T only.
   - Alarm off and ema >= 900: increment the streak. At 3, turn the alarm on, do `alarm_count++` and set the streak to 0.
   - Alarm off and ema < 900: set the streak to 0.
   - Alarm on: keep the existing rule (turn off when ema < 850). The streak stays 0.
   - If you count while the alarm is on instead, saturate the counter at 3 so that it cannot wrap.
3. **`forget_averages`**: set the streak to 0 on a clock reset, or a streak would carry across it.
4. **`ALARM_THRESHOLD`, its comment and the enum**: add a constant for 3. The comment "on after a record if ema >= threshold[was on]" is no longer true.

`init_sensor_bank` needs no change, because its memset already zeroes the counter. `apply_record` needs none if `update_alarm` keeps its signature. The scanner, converter and report need none. `SPEC.md`, which `process.c` mentions, is not in the folder but would need updating.

*Must not reset or advance the streak:* accepted P/H lines, and rejected or stale lines. Rejected and stale lines never reach `update_alarm`.

*What gets in the way:*
- **The threshold-table trick.** `update_alarm` runs for every type without a type branch, using INT32_MAX for P/H, and the new state is a pure function of ema and old state. That no longer holds. A single per-sensor streak updated naively would be zeroed by every P/H line. Either branch on type or keep a streak per type, indexed like `alarm_on[kind]`.
- **The `is_on != was_on` fast path.** It does nothing when the state is unchanged, but the streak must be updated or cleared exactly in those cases. That code has to sit outside the branch.
- **The 64-byte cache-line layout and its `_Static_assert`.** The fields currently use 60 bytes: 4+4+3, 1 of padding, then 48 of channels. One byte fits in the padding after `alarm_on`. `uint8_t alarm_streak[3]` also fits, bringing the struct to exactly 64. Three `uint32_t` counters would not fit; the struct would grow to 128 and the assert would fail.

**P9 (97)**
Yes. `ema += (value - ema) / 8` truncates toward zero and keeps no remainder, so there is a dead band: any difference of 7 or less changes nothing. The ema of a constant input stops 7 short of it, on whichever side it came from. The result depends on history and is not the true average.
- **Missed alarm:** 800 once, then 900 forever, sticks at 893 and never alarms. After starting lower, a constant input must be at least 907 to bring the ema to 900. A first-ever reading of 900 alarms at once, because it seeds the ema directly.
- **Alarm that never clears:** 1000 once, then 849 forever, sticks at 856 and stays on. A constant input must be 842 or less to clear it.
- **Small signals vanish:** a humidity channel seeded at 0 and then fed 7 forever reports ema=0.

A related effect is that the T ema uses clamped values, so extreme readings are understated. I see no integer overflow, since values have at most 6 digits. A fix would be to store the ema with extra fractional bits (scaled by 8 or more). Rounding to nearest only narrows the dead band.
