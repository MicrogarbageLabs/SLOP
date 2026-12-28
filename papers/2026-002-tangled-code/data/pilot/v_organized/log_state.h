/* log_state.h - everything accumulated while reading one log. */
#ifndef LOG_STATE_H
#define LOG_STATE_H

#include <stdint.h>

#include "record.h"
#include "sensor.h"

#define SENSOR_COUNT (MAX_SENSOR_ID + 1)

/* How many lines met each outcome. A reset line is also counted as ok. */
typedef struct
{
    uint64_t lines;
    uint64_t ok;
    uint64_t bad;
    uint64_t crc;
    uint64_t range;
    uint64_t stale;
    uint64_t resets;
} line_totals;

typedef struct
{
    sensor sensors[SENSOR_COUNT];
    line_totals totals;
} log_state;

#endif
