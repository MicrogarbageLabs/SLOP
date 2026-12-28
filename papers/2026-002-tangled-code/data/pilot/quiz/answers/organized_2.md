# Reader of the organized version, no. 2

Final answers as returned. File paths replaced.

**Q1 (confidence 97).** `process` reads an in-memory text log of environmental sensor readings: timestamped temperature (T), pressure (P) and humidity (H) samples from up to 256 sensors, one per line. It validates each line (format, XOR checksum, value range, time order) and keeps per-sensor, per-type statistics: count, min, max and an exponential moving average (EMA). It also counts high-temperature alarms with hysteresis and detects sensor clock resets. It writes a text report to `out` and returns the report's length. The report has one line per sensor/type with at least one accepted reading, ordered by sensor id then T, P, H. T lines also show the alarm count. A final line gives totals: lines, ok, bad, crc, range, stale, resets. No state persists between calls. The temperature and humidity limits suggest tenths of a unit (inferred, not stated).

**Q2 (confidence 98).** The form is `time,sensor,type,value,check`, separated by single commas. Lines are split on `\n`; the last line may lack one. No spaces, `+`, `\r` or trailing characters are allowed.
- **time:** 1-9 decimal digits, unsigned (0..999999999). Leading zeros are allowed.
- **sensor:** 1-3 decimal digits, value 0..255. Leading zeros are allowed within the 3 digits.
- **type:** exactly one uppercase letter, `T`, `P` or `H`.
- **value:** optional single `-`, then 1-6 decimal digits (-999999..999999). `-0` is legal.
- **check:** exactly two hex digits, `0-9a-f` (lowercase only), high nibble first, then end of line. It is the 8-bit XOR (initial value 0) of every byte from the start of the line through the last character of value. The first three commas are included; the comma before check is not.

**Q3 (confidence 98).** The first match wins, and each rejected line increments one counter:
1. **Bad format (`bad`):** any violation of the Q2 syntax, including sensor > 255, too many digits, uppercase hex, an empty line, or trailing characters such as `\r`.
2. **Checksum mismatch (`crc`):** well formed, but the XOR differs from check.
3. **Out of range (`range`):** P value < 0 (no upper limit beyond the 6 digits), or H value < 0 or > 1000. T is never rejected; it is clamped to [-400, 1500].
4. **Stale (`stale`):** the sensor has a previous accepted time `last`, and `time <= last` with `last - time <= 1000000`. This includes equal times (difference 0) and exactly 1000000.

Not a failure: a backward step of more than 1000000 (>= 1000001) is a clock reset. The line is accepted and counted in both `ok` and `resets`. Range is checked before time, so an out-of-range line never triggers a reset or updates the time. Every line, including an empty one, increments `lines`.

**Q4 (confidence 97).** There are 256 sensors, all zero/false at the start of each call. Rejected lines change no sensor state.

*Per sensor (shared by all three types):*
- **last_time / has_last_time:** set to the record's time / true on every accepted record of any type, including a reset, where time moves backward. Staleness is therefore judged across types, not per type.
- **alarm_on:** updated only after an accepted T record, using the just-updated T EMA. If off and EMA >= 900, it turns on. If on and EMA < 850, it turns off. Otherwise it is unchanged. A clock reset forces it off.
- **alarm_count:** +1 on each off-to-on transition. Never cleared, so a reset followed by a hot reading counts a new alarm.

*Per sensor and type (T, P, H):*
- **count:** +1 per accepted record.
- **min / max:** set to the value on the first accepted record (count == 0), then the running min/max. T uses the clamped value.
- **ema / has_ema:** if has_ema is false, ema = value and has_ema = true. Otherwise `ema += (value - ema) / 8`, in C integer division truncating toward zero, so a difference with magnitude < 8 leaves it unchanged. T uses the clamped value [-400, 1500].

*Clock reset* (`last_time - time > 1000000`), applied before the triggering record is processed:
- has_ema is cleared for all three types and alarm_on is set to false.
- count, min, max and alarm_count are kept.
- The triggering record is then accepted normally. It seeds its own type's EMA, sets last_time, and if it is T with a clamped value >= 900 it raises an alarm immediately.
- Types with no reading since the reset are reported as `ema=-`.

---

**P1 (99).**
- **Time 4000000:** the step back is exactly 1000000, which is not more than the limit. Rejected as stale: `stale` +1, source state unchanged (last time stays 5000000).
- **Time 3999999:** the step back is 1000001, so it is a clock reset. All three EMAs are forgotten and the alarm is forced off, then the line is accepted. `ok` and `resets` both +1, last time becomes 3999999, and the reading seeds its type's EMA.

**P2 (98).** `s<id> T n=10 min=950 max=950 ema=- alarms=1`
- Count, min, max and alarm count survive the reset. The EMA is forgotten, and a P line does not re-seed T.
- The single alarm came from the first 950. It is now off internally, which the report does not show.
- Assumes those 10 are the source's only T readings.

**P3 (98).** `ema=893 alarms=0`. The EMA climbs from 800 until the gap to 900 is 7. Then 7/8 truncates to 0 and it sticks at 893, never reaching 900.

**P4 (98).** `ema=856 alarms=1`, and the alarm is **on** at the end. The first reading seeds the EMA at 1000 and raises the alarm. The EMA then falls until the gap is -7 (856) and sticks. Turning off needs an EMA below 850.

**P5 (99).** Yes, accepted (given valid format and check). T values are clamped, not rejected, so min = max = ema = 1500. It also raises the alarm at once (`alarms=1`).

**P6 (99).** `crc`. The check is verified before the range, so `range` does not change.

**P7 (97).** Each line, including the last, ends with `\n`:
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
- **Line 2:** -900 is clamped to -400. EMA = 950 + (-1350/8 = -168) = 782, which turns the alarm off.
- **Line 3:** its time equals the source's last time (shared across types), so it is stale and there is no P line.
- **Line 5:** a negative P is out of range, so source 3 does not appear.

**P8 (95).**

*Changes needed:*
1. **`sensor.h`, struct `sensor`:** add a per-sensor streak counter, e.g. `uint8_t hot_streak`, beside `alarm_on`. It does not belong in `channel`, because only T uses it.
2. **`sensor.c`, constants:** add `#define ALARM_ON_COUNT 3`.
3. **`sensor.c`, `update_alarm`:** if EMA >= 900, increment the streak, saturating at 3; otherwise set it to 0. Turn on and increment `alarm_count` when the alarm is off and the streak has reached 3. The turn-off rule (EMA < 850) stays the same.
4. **`sensor.c`, `forget_history`:** set the streak to 0 on a clock reset, alongside `alarm_on = false`. Otherwise readings from before the reset would count towards the three.

*Where the streak resets:*
- On any accepted T reading that leaves the EMA < 900, including 850-899.
- On a clock reset.
- At the start of each `process` call, already covered by `log_state state = { 0 }`.
- Turning off needs no extra reset, because EMA < 850 already zeroes the streak.

*What must not touch it:* P and H lines, and rejected lines (bad, crc, range, stale). This already holds, because `update_alarm` runs only after an accepted T.

*Obstacles:* none of substance; there is no packed state or layout trick. Two things to watch:
- The streak must be updated before, and outside, the existing `if / else if`, whose branches only handle transitions.
- An unsaturated `uint8_t` would wrap; saturating avoids that.

`process.c`, `record.c` and `report.c` need no change. Any expected outputs with alarm counts would change.

**P9 (97).** Yes. `ema += (value - ema) / 8` uses integer division that truncates toward zero, and the lost remainder is not carried over. Any difference of 7 or less in magnitude has no effect, so the EMA can stop up to 7 units short of a constant input, on the side it came from.
- **Depends on history:** with a steady input of 900, the EMA settles at 893 coming from 800, but at 907 coming from 1000.
- **Missed alarm:** approaching from below, a steady 900-906 never raises the alarm (906 stalls at 899). It takes a steady 907 to reach 900.
- **Alarm stuck on:** approaching from above, a steady 843-849 never clears it (849 stalls at 856, 843 at 850). It takes 842 or lower.
- **Small signals vanish:** H=0 followed by H=7 forever reports `ema=0`.

Two related points:
- The first reading, or the first after a reset, seeds the EMA at full weight, so a single T spike >= 900 there raises an alarm immediately.
- Smoothing is per reading and ignores the time between readings.

Overflow is not a concern: values have at most 6 digits, so differences fit easily in 32 bits. A fix would be to store the EMA scaled up (e.g. by 8 or 256) or carry the remainder; rounding to nearest only shrinks the dead band.
