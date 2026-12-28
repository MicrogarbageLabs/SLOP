/* sensor.h - per-sensor state and the rules for accepting records into it. */
#ifndef SENSOR_H
#define SENSOR_H

#include <stdbool.h>
#include <stdint.h>

#include "record.h"

/* Statistics for one type of reading from one sensor. min and max are only
   meaningful when count > 0, and ema only when has_ema is set. */
typedef struct
{
    uint64_t count;
    int32_t min;
    int32_t max;
    int32_t ema;
    bool has_ema;
} channel;

/* An all-zero sensor is one that has not reported yet. */
typedef struct
{
    channel channels[TYPE_COUNT];
    int32_t last_time;
    bool has_last_time;
    bool alarm_on;
    uint64_t alarm_count;
} sensor;

typedef enum
{
    SENSOR_ACCEPTED,
    SENSOR_ACCEPTED_AFTER_RESET,
    SENSOR_OUT_OF_RANGE,
    SENSOR_STALE
} sensor_result;

/* Applies a well-formed record to its sensor. Rejected records leave the
   sensor unchanged. */
sensor_result sensor_update(sensor *sen, const record *rec);

#endif
