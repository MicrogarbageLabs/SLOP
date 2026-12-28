# Reader of the tangled version, no. 2

Final answers as returned. File paths replaced.

All the source is in one file, `[path]/a.c`. The rules below come from its scalar parser `y()`. I read the AVX2 path in `process` as an equivalent fast version that falls back to `y()` in odd cases. I checked this by reading only and ran nothing.

**Q1. What it does (confidence 96; 85 on the physical units)**

`process(I, N, O, C)` parses a newline-separated text log of timestamped, checksummed sensor telemetry from up to 256 sensors. Each sensor has three channels: T, P and H, almost certainly temperature, pressure and humidity (T and H apparently in tenths). It validates each line, rejects bad ones by category, and keeps running statistics. It writes a text report to `O` and returns its length; the capacity `C` is ignored.
- One line per sensor/channel with at least one accepted reading: `s<id> <T|P|H> n= min= max= ema=`, plus ` alarms=` on T lines.
- A final line: `lines= ok= bad= crc= range= stale= resets=`.

All state is reinitialised on every call.

**Q2. Well-formed line (confidence 97)**

`<time>,<sensor>,<kind>,<value>,<cc>` followed by `\n` (the newline is optional on the last line of the input).

| Field | Rule |
|---|---|
| time | 1–9 decimal digits, unsigned (0–999999999) |
| sensor | 1–3 decimal digits, value 0–255 |
| kind | exactly one uppercase character: `T`, `P` or `H` |
| value | optional single `-`, then 1–6 decimal digits (−999999 to 999999) |
| cc | exactly two characters from `0-9a-f` (lowercase only) |

- Leading zeros are allowed and count towards the digit limits.
- No spaces, `+`, extra fields, trailing characters or `\r` are allowed. An empty line is malformed.
- `cc` is the 8-bit XOR of every byte before the final comma. That covers the digits, the kind letter, any `-`, and the first three commas. The 4th comma and `cc` itself are excluded. It is written as two lowercase hex digits, high nibble first.
- The code XORs in a single 0x2C, because three commas XOR to one.

**Q3. Rejection reasons, first match wins (confidence 97)**

1. **bad (malformed):** any violation of Q2. This includes sensor > 255, time over 9 digits, value over 6 digits, an unknown kind, and non-hex or uppercase checksum characters.
2. **crc:** the format is valid but `cc` does not equal the computed XOR.
3. **range:** P with value < 0, or H with value < 0 or > 1000. P has no upper limit beyond 6 digits. T is never range-rejected; it is clamped instead. `-0` counts as 0 and is fine.
4. **stale:** time ≤ the sensor's last accepted time, and (last − time) ≤ 1,000,000. Equal timestamps are therefore stale. The last time is shared by all three kinds of that sensor.

If time is behind by more than 1,000,000 (≥ 1,000,001), the line is **not** rejected. It counts as a reset and is accepted. Forward jumps of any size are accepted. Rejected lines change nothing except their own counter.

**Q4. Per-entity state and update rules (confidence 96)**

*Per sensor (256 of them):*
- **Last accepted time:** starts at −1, so time 0 is acceptable. It is set to the line's time on every accepted line of any kind, including after a reset (when it moves backwards).
- **Alarm count:** starts at 0. It is driven only by T and is never cleared by a reset.
- **Alarm state:** armed or active, starts armed. It is stored as a base/width pair in the T channel: 900 / 2^30 when armed, −2^20 / 2^20+850 when active. The P and H pairs are 0/0, so they never alarm.

*Per sensor and kind (T, P, H):*
- **n:** starts at 0, +1 per accepted line.
- **min / max:** start at INT32_MAX / INT32_MIN, updated with the value (clamped for T).
- **ema:** starts "unset" (INT32_MIN, printed as `-`).

*Order of updates for an accepted line:*
1. **Reset check:** if last − time > 1,000,000, the global `resets` counter goes up by 1. The ema of all three kinds of that sensor becomes unset, and the T alarm is re-armed. n, min, max and the alarm count are kept.
2. Last time = time.
3. If the kind is T, clamp the value to [−400, 1500]. P and H are used as they are.
4. n += 1, then update min and max.
5. **ema:** if unset, ema = value. Otherwise ema += (value − ema) / 8, using integer division that truncates toward zero. A difference smaller than 8 in magnitude therefore leaves it unchanged.
6. **Alarm (T only), evaluated on the new ema with hysteresis:**
   - Armed and ema ≥ 900: alarm count += 1 and the state becomes active.
   - Active and ema < 850 (≤ 849): the state becomes armed again, with no count.
   - At most one transition happens per line. The first reading after start or after a reset can trigger the alarm immediately if it is ≥ 900.

*Global counters, for completeness:* bad, crc, range, stale, resets. `ok` is the sum of all n, and `lines` = ok + bad + crc + range + stale. Resets are already included in ok.

---

P1–P7 and P9 follow from the code. P8 is a design answer. I ran nothing.

**P1 (confidence 98).**
- **4000000:** the gap is exactly 1,000,000, so the line is rejected as stale (`stale`+1). Nothing else changes, and the last time stays 5000000.
- **3999999:** the gap is 1,000,001, so this is a clock reset and the line is accepted.
  - `resets`+1, the ema of all three kinds is unset, and the T alarm is re-armed.
  - n, min, max and the alarm count are kept.
  - The last time becomes 3999999, and the reading is then processed normally, so its kind's ema equals its value (clamped if T).

**P2 (confidence 97).** `s<id> T n=10 min=950 max=950 ema=- alarms=1`
- **ema:** prints `-` because the reset unset it and no T reading has followed.
- **alarms:** the first 950 raised the alarm once. The reset re-arms it but keeps the count.

**P3 (confidence 96).** ema=893, alarms=0. The ema climbs 800, 812, 823, 832, … 892, 893. It then sticks, because (900−893)/8 truncates to 0.

**P4 (confidence 96).** ema=856, alarms=1, and the alarm is still **on**. The ema falls from 1000 and sticks at 856, because (849−856)/8 truncates to 0. It never gets below 850, so the alarm never clears.

**P5 (confidence 98).** Yes, it is accepted, since T is clamped rather than range-rejected. min = max = ema = 1500. The alarm also fires at once (alarms=1).

**P6 (confidence 98).** `crc` only, because the checksum is tested before the range.

**P7 (confidence 96).**
```
s7 T n=2 min=-400 max=950 ema=782 alarms=1
s7 H n=1 min=1000 max=1000 ema=1000
lines=5 ok=3 bad=0 crc=0 range=1 stale=1 resets=0
```
- −900 is clamped to −400, and the ema is 950 + trunc(−1350/8) = 950 − 168 = 782.
- The P line for sensor 7 is stale, because time 11 equals the last time, which all kinds share.
- Sensor 3's line is a range reject, so sensor 3 prints nothing.

**P8 (confidence 90).**

*New state:* one streak counter per sensor, counting consecutive accepted T readings with ema ≥ 900 while armed.

*Code that must change in `a.c`:*
1. **Struct `R` or `S` (lines 12–13):** add the counter, or use a separate array indexed by sensor.
2. **Scalar alarm test in `y()` (line 68):** on an accepted T while armed, ema ≥ 900 increments the streak, and reaching 3 fires the alarm. ema < 900 zeroes the streak.
3. **The duplicate alarm test in `process`'s fast loop (line 155):** same logic. Both paths handle the same sensors, so they must share the counter.
4. **Clock-reset code in `y()` (line 64):** zero the streak. This applies whichever kind of line caused the reset.
5. **Per-call initialisation (line 98):** zero the streak.
6. **If the struct size changes:** the hard-coded offsets. Line 133 computes sensor×80 as `(<<6)+(<<4)`, and `d5` (line 33) holds the kind offsets 0/24/48.

*Where the streak resets to 0:* at the start of each call, on a clock reset, on any accepted T with ema < 900, and when the alarm fires (or at the latest when it re-arms). P, H and rejected lines must leave it alone, except that a P or H line causing a clock reset does zero it.

*What gets in the way:*
- **No spare room:** `S` is 24 bytes and `R` is exactly 80, with no padding. Any added field silently breaks the vector-computed offsets. The simplest fixes are a separate array, or padding `R` to 96 and using `(<<6)+(<<5)`.
- **Stale lines run through the fast-path update:** they are neutralised by substituting the old ema and old time, and then still reach the alarm test. That is harmless today because re-testing an unchanged ema does nothing, but a counter would count them. Gate on `Z`, which after `Z>>=31` is −1 for accepted and 0 for stale.
- **Rejected lines also run through it:** bad and range lines go to dummy rows 1000 and 1001 with `Z`=0. The same gate covers them.
- **One combined window test:** `(u)(ema-a)<b` serves both "turn on" and "turn off", with `a==900` meaning armed. It is false when ema < 900 while armed, so there is currently no place to zero the streak. That case needs its own code.
- **P and H share the code:** they are disabled only by a=b=0. The new "below 900" branch must explicitly check for T (for example `s==z->s`).

**P9 (confidence 96).** Yes. The step is (value − ema)/8 in integers, truncated toward zero, so any difference of 7 or less is ignored forever. The ema can stall up to 7 units short of a steady input, on the side it came from. The final value therefore depends on history: a steady 900 settles at 893 from below but 907 from above.

Consequences:
- **Alarm may never turn on:** approaching from below, a steady T of 900–906 never triggers it. It takes a steady 907 or more. Example: 800, then 900 forever, gives ema 893 and alarms=0.
- **Alarm may never turn off:** approaching from above, a steady T of 843–849 never clears it. It takes 842 or less. Example: 1000, then 849 forever, sticks at 856 with the alarm on.
- **Small signals vanish on every channel:** P = 0, then 7 forever, reports ema=0 although max=7.

The first reading (or the first after a clock reset) also sets the ema directly. A single T spike of 900 or more at that point raises the alarm with no smoothing.
