# Reader of the organized version, no. 1

Final answers as returned. File paths replaced.

**Q1** (confidence 97)
`process` makes one stateless pass over a text log of sensor readings and writes a text summary to `out`, returning its length. Each line holds a timestamp, sensor ID, type (T temperature, P pressure, H humidity), integer value and XOR check. It validates each line, drops corrupt, out-of-range and stale ones, detects sensor clock resets, and keeps statistics per sensor and type. The report has one line per sensor/type with accepted readings, by sensor ID and then T, P, H: `s<id> <type> n= min= max= ema=`, plus `alarms=` for T. `ema=-` means there has been no reading of that type since a reset. A final line gives `lines= ok= bad= crc= range= stale= resets=`. Units are not stated; the limits suggest tenths (-40.0 to 150.0 degrees, 0 to 100.0 % humidity).

**Q2** (confidence 98)
The format is `time,sensor,type,value,check`, with nothing else on the line: no spaces, no `+`, no trailing characters. A CR before the LF makes the line bad. Lines are split on `\n`, and the last line may lack one.
- **time**: 1-9 decimal digits, 0 to 999999999. Leading zeros are allowed.
- **sensor**: 1-3 decimal digits, value 0 to 255. Leading zeros are allowed.
- **type**: exactly one uppercase letter, `T`, `P` or `H`.
- **value**: optional `-`, then 1-6 decimal digits, -999999 to 999999. `-0` is allowed.
- **check**: exactly two hex digits, `0-9` or lowercase `a-f`, high nibble first. It is the 8-bit XOR (starting at 0) of every byte from the start of the line through the last character of value. That includes the first three commas and excludes the comma before the check.

A syntactically valid line with the wrong check value is counted as `crc`, not `bad`.

**Q3** (confidence 98)
The first match wins. Each line increments `lines` and at most one failure counter.
1. **bad**: any format violation from Q2, including an empty line, sensor > 255, too many digits, uppercase hex or trailing characters.
2. **crc**: the format is valid but the computed XOR differs from the check field.
3. **range**: P with value < 0 (no upper limit beyond the 6 digits), or H with value < 0 or > 1000. T is never rejected for range; it is clamped instead.
4. **stale**: the sensor already has an accepted time, time <= last_time, and last_time - time <= 1000000. This includes equal times and a step back of exactly 1000000.

A step back of 1000001 or more is not a failure. It is a clock reset: the line is accepted and counts in both `ok` and `resets`. Range is checked before time, so an out-of-range line never triggers a reset or counts as stale. Rejected lines change no sensor state.

**Q4** (confidence 97)
There are 256 sensors (IDs 0-255), all starting zeroed. State changes only on accepted lines.

Per sensor (shared by T, P and H):
- **last_time / has_last_time**: set to the record's time and true on every accepted line of any type, including a reset, where it moves backwards.
- **alarm_on**: evaluated only after an accepted T reading, using the updated T EMA. Off to on when EMA >= 900. On to off when EMA < 850. Otherwise unchanged. A clock reset forces it off.
- **alarm_count**: +1 on each off-to-on transition. It is never cleared, so an alarm can count again after a reset.

Per sensor and type (three channels):
- **count**: +1 per accepted reading.
- **min / max**: set to the first accepted value, then the running minimum and maximum.
- **ema / has_ema**: if has_ema is false, ema = value and has_ema = true. Otherwise ema += (value - ema) / 8, using C integer division that truncates toward zero, so a difference under 8 in magnitude changes nothing.

T values are clamped to [-400, 1500] before min, max, EMA and alarm use. P and H values are used as is.

Clock reset (last_time - time > 1000000), applied before the triggering record is added:
- has_ema is cleared on all three channels and alarm_on is set to false.
- count, min, max and alarm_count are kept.
- The triggering record is then processed normally, so it seeds its own channel's EMA. If it is a T reading with clamped value >= 900, it raises the alarm at once and increments alarm_count.
- The other channels have no EMA until their next accepted reading (reported as `ema=-`).

---

**P1** (confidence 99)
- Time 4000000: the step back is exactly 1000000, which is not more than the limit. The line is rejected as stale (`stale`+1) and sensor state is unchanged.
- Time 3999999: the step back is 1000001, so this is a clock reset. The EMAs of all three types are forgotten and the alarm is forced off. The line is then accepted (`ok`+1 and `resets`+1), last_time becomes 3999999, and the reading seeds its channel's EMA. Counts, min, max and alarm_count are kept.
- This assumes 5000000 is still the sensor's last accepted time and the value is in range.

**P2** (confidence 98)
`s<id> T n=10 min=950 max=950 ema=- alarms=1`
- n, min, max and alarms survive the reset. The alarm fired once, on the first 950.
- `ema=-` because the reset cleared has_ema for T and no T reading has followed.
- The internal alarm state is now off, but the report does not show it.

**P3** (confidence 98)
`ema=893`, `alarms=0`. The EMA climbs until the gap is 7, then (900-893)/8 truncates to 0 and it sticks. It never reaches 900.

**P4** (confidence 98)
`ema=856`, `alarms=1`, and the alarm is still **on** at the end. The first reading seeds EMA=1000 and fires the alarm. The EMA then falls until (849-856)/8 = -7/8 truncates to 0. 856 is not below 850, so the alarm never clears.

**P5** (confidence 99)
Yes, it is accepted. The value is clamped to 1500, so min = max = ema = 1500. The alarm also fires at once (`alarms=1`).

**P6** (confidence 99)
`crc` only. The check is verified before the range. This assumes the last field is still two lowercase hex digits; if it is malformed, `bad` goes up instead.

**P7** (confidence 97)
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
Each line ends in `\n`.
- -900 is clamped to -400, and 950 + (-1350/8 = -168) = 782.
- The P line for sensor 7 repeats time 11, so it is stale.
- Sensor 3's P=-1 is out of range, so sensor 3 has no output line.

**P8** (confidence 94)

*New state:* one small per-sensor counter in `sensor` (sensor.h), for example `uint8_t alarm_streak`, next to `alarm_on`. Existing zero-initialisation (`log_state state = { 0 }`) covers its starting value.

*Changes, all in sensor.h and sensor.c:*
1. `sensor` struct: add the counter.
2. A new constant, for example `ALARM_ON_READINGS 3`.
3. `update_alarm()`: if ema >= 900, increment the counter, saturating at 3 so it cannot wrap; otherwise set it to 0. Turn on (and do `alarm_count++`) only when the alarm is off and the counter has reached 3. The off rule (ema < 850) is unchanged.
4. `forget_history()`: set the counter to 0, because a clock reset breaks EMA continuity. This must happen on a reset caused by any type, including P or H, and this function already runs for all of them.

*Where the counter resets:* on any accepted T that leaves ema < 900, and on a clock reset. No separate reset is needed at turn-off, since ema < 850 already zeroes it.

*No change needed:* `accept_record` (it calls `update_alarm` only for accepted T, so P, H, stale, range, crc and bad lines neither advance nor break the streak), parsing, `process.c` and the report format.

*Obstacles:* none. There are no packed fields, sentinels or shared encodings in the way; `has_ema`, `alarm_on` and `alarm_count` are separate plain fields. One behaviour change: a first reading >= 900 no longer fires the alarm immediately.

**P9** (confidence 96)
Yes. `ema += (value - ema) / 8` uses integer division that truncates toward zero and discards the remainder. Any difference of 7 or less has no effect, so the EMA has a dead band and stops up to 7 units short of a steady input, on whichever side it approached from.
- **Missed alarm:** 800 followed by 900 forever settles at 893 and never alarms. Approaching from below, a steady input must be at least 907 to reach 900. Yet a *first* reading of 900 alarms at once, because it seeds the EMA directly.
- **Stuck alarm:** 1000 followed by 849 forever settles at 856, so the alarm stays on. Coming from above, a steady input must be 842 or lower to clear it.
- **History dependence:** the same steady input of 900 can report 893 (from below), 907 (from above) or 900 (seeded).
- **Slow drift or small noise** within ±7 of the EMA is ignored entirely.

This affects T, P and H alike. Overflow is not a concern, given the 6-digit value limit. A typical fix is to keep the EMA scaled (for example ×8 or more) and round only for output and threshold tests; that would change existing report values.
