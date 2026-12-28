/* Small helpers shared by every stage. */
#ifndef COMMON_H
#define COMMON_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define ALWAYS_INLINE static inline __attribute__((always_inline))

/* Marks conditions that are rare in healthy logs, keeping the common path straight. */
#define UNLIKELY(condition) __builtin_expect(!!(condition), 0)

/* Makes the compiler hold a computed address in a register. Without it, GCC rebuilds the address
 * from the array index at every access. Emits no instruction. */
#define KEEP_ADDRESS(pointer) __asm__("" : "+r"(pointer))

/* Highest valid sensor id. */
enum { MAX_SENSOR = 1023 };

/* Record types. Those that are measurements, with a channel of statistics each, come first and are
 * numbered in report order. */
enum record_kind
{
    KIND_TEMPERATURE,
    KIND_PRESSURE,
    KIND_HUMIDITY,
    KIND_VOLTAGE,
    CHANNEL_COUNT,
    KIND_MUTE = CHANNEL_COUNT   /* value 1 mutes the sensor, 0 unmutes it */
};

#endif
