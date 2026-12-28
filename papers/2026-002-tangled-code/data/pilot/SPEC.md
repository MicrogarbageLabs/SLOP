# Sensor log processor

Implement in C11 (gcc, x86-64, GNU extensions and intrinsics allowed, single thread, no heap needed):

    #include <stddef.h>
    size_t process(const char *in, size_t len, char *out, size_t cap);

Reads `len` bytes of log text, writes the report to `out`, returns its length. `cap` is always
large enough (1 MiB). `in` must not be modified and nothing past `in+len` may be read. `process`
is called repeatedly and must give the same result each time.

## Input
Lines end in `\n`; the last may lack it. Nothing after a final `\n` is not a line. An empty line is a line.
Format: `time,sensor,type,value,check`
- time: 1-9 decimal digits. sensor: 1-3 digits, value <= 255. Leading zeros are allowed in all numbers.
- type: one of `T` `P` `H`. value: optional `-`, then 1-6 digits.
- check: exactly 2 lowercase hex digits, the XOR of all bytes of the line before the last comma.

## Each line, first match wins
1. Not in the format above: count `bad`.
2. Check differs: count `crc`.
3. Range: type P with value < 0, or type H with value outside 0..1000: count `range`.
4. Let `last` be the time of this sensor's last accepted record of any type, if any.
   If time <= last and last - time <= 1000000: count `stale`.
   If last - time > 1000000: clock reset. Count `resets`, forget the ema of all three of this
   sensor's types and turn its alarm off, then go on to accept.
5. Accept: count `ok`; set last = time. Type T values are clamped to -400..1500.
   Update n, min, max for the sensor and type (with the clamped value; resets do not clear them).
   ema: if there is none, ema = value; else ema += (value - ema) / 8, C integer division.
   Type T only: if the alarm is off and ema >= 900, turn it on and count one alarm for the sensor;
   if it is on and ema < 850, turn it off.

## Output
For each sensor ascending, for each type in the order T, P, H with n > 0:
`s<sensor> <type> n=<n> min=<min> max=<max> ema=<ema>` (ema is `-` if forgotten and not set since),
then for T only ` alarms=<count>`, then `\n`. Last line:
`lines=<all lines> ok=<> bad=<> crc=<> range=<> stale=<> resets=<>` and `\n`.
