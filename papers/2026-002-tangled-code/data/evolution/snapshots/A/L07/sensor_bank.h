/* Stage 4: apply converted records to the per-sensor state. */
#ifndef SENSOR_BANK_H
#define SENSOR_BANK_H

#include "common.h"

enum
{
    SENSOR_COUNT = MAX_SENSOR + 1,
    NO_TIME = -1,               /* below every valid time, so a first record is always newer */
    NO_EMA = INT32_MIN,
    CLOCK_RESET_STEP = 1000000, /* going back further than this means the clock was reset */
    EMA_SCALE = 16,             /* emas are kept in 1/16 units, to get close to a steady input */
    EMA_DIVISOR = 8,
    ALARM_ON_SCALED_EMA = 900 * EMA_SCALE,
    ALARM_OFF_SCALED_EMA = 850 * EMA_SCALE
};

/* An alarm's level counts the consecutive records, up to now, that left the ema high enough to turn
 * it on. The run that reaches ALARM_ON turns it on, and it keeps that level until it turns off. */
enum alarm_level
{
    ALARM_IDLE = 0,
    ALARM_ON = 3,
    ALARM_LEVELS
};

/* Statistics of one record type on one sensor. Its latest value is in struct sensor instead, which
 * keeps this at 16 bytes. */
struct channel
{
    uint32_t count;
    int32_t min;
    int32_t max;
    int32_t scaled_ema;     /* in units of 1 / EMA_SCALE, or NO_EMA */
};

/* Kept compact rather than padded to whole cache lines, so that the sensors, which are too many for
 * L1, take up little of L2. The alignments keep each channel, and the members before the channels
 * together, within one cache line. */
struct sensor
{
    _Alignas(32) int32_t last_time;
    int32_t last_value[KIND_COUNT];     /* of the latest accepted record; kept on clock resets */
    uint32_t alarm_count;
    uint8_t alarm_level[KIND_COUNT];    /* only the temperature entry ever leaves ALARM_IDLE */
    _Alignas(16) struct channel channels[KIND_COUNT];
};
_Static_assert(sizeof(struct sensor) == 96, "a sensor should have no needless padding");

struct tally
{
    uint64_t lines, bad, crc, range, stale, duplicate, resets;
};

struct sensor_bank
{
    struct sensor sensors[SENSOR_COUNT];
    struct tally tally;
};

/* A record raises the alarm level, or keeps it at ALARM_ON, if
 * scaled_ema >= ALARM_THRESHOLD[kind][level]; otherwise the level drops to ALARM_IDLE. Types
 * without an alarm get an unreachable threshold, which spares a branch on the unpredictable type. */
static const int32_t ALARM_THRESHOLD[KIND_COUNT][ALARM_LEVELS] =
{
    [KIND_TEMPERATURE] =
    {
        [ALARM_IDLE ... ALARM_ON - 1] = ALARM_ON_SCALED_EMA,
        [ALARM_ON] = ALARM_OFF_SCALED_EMA
    },
    [KIND_PRESSURE] = {[ALARM_IDLE ... ALARM_ON] = INT32_MAX},
    [KIND_HUMIDITY] = {[ALARM_IDLE ... ALARM_ON] = INT32_MAX},
    [KIND_VOLTAGE] = {[ALARM_IDLE ... ALARM_ON] = INT32_MAX}
};

static inline void init_sensor_bank(struct sensor_bank *bank)
{
    memset(bank, 0, sizeof *bank);
    for (int s = 0; s < SENSOR_COUNT; s++)
    {
        bank->sensors[s].last_time = NO_TIME;
        for (int kind = 0; kind < KIND_COUNT; kind++)
            bank->sensors[s].channels[kind] =
                (struct channel){.min = INT32_MAX, .max = INT32_MIN, .scaled_ema = NO_EMA};
    }
}

/* Forgets what a clock reset invalidates: averages, alarms and runs towards an alarm. */
static inline void forget_history(struct sensor *sensor)
{
    for (int kind = 0; kind < KIND_COUNT; kind++)
    {
        sensor->channels[kind].scaled_ema = NO_EMA;
        sensor->alarm_level[kind] = ALARM_IDLE;
    }
}

/* Folds a value into the channel and returns the new scaled ema. */
ALWAYS_INLINE int32_t update_channel(struct channel *channel, int32_t value)
{
    channel->count++;
    /* New extremes soon become rare, so these predict better than unconditional updates cost. */
    if (UNLIKELY(value < channel->min))
        channel->min = value;
    if (UNLIKELY(value > channel->max))
        channel->max = value;

    int32_t scaled_value = value * EMA_SCALE; /* cannot overflow: values have at most 6 digits */
    int32_t scaled_ema = channel->scaled_ema;
    if (UNLIKELY(scaled_ema == NO_EMA))
        scaled_ema = scaled_value;
    else
        scaled_ema += (scaled_value - scaled_ema) / EMA_DIVISOR;
    channel->scaled_ema = scaled_ema;
    return scaled_ema;
}

ALWAYS_INLINE void update_alarm(struct sensor *sensor, uint32_t kind, int32_t scaled_ema)
{
    uint32_t old_level = sensor->alarm_level[kind];
    uint32_t raised_level = old_level + (old_level != ALARM_ON);
    uint32_t level = scaled_ema >= ALARM_THRESHOLD[kind][old_level] ? raised_level : ALARM_IDLE;
    if (UNLIKELY(level != old_level))
    {
        sensor->alarm_level[kind] = (uint8_t)level;
        sensor->alarm_count += level == ALARM_ON;
    }
}

/* Accepts the record unless it is stale or repeats the last accepted time. Its value must already
 * be checked and clamped. */
ALWAYS_INLINE void apply_record(struct sensor_bank *bank, uint32_t sensor_id,
                                uint32_t kind, int32_t time, int32_t value)
{
    struct sensor *sensor = &bank->sensors[sensor_id];
    KEEP_ADDRESS(sensor);
    if (UNLIKELY(time <= sensor->last_time))
    {
        if (sensor->last_time - time <= CLOCK_RESET_STEP)
        {
            bool repeats_time = time == sensor->last_time;
            bank->tally.duplicate += repeats_time;
            bank->tally.stale += !repeats_time;
            return;
        }
        bank->tally.resets++;
        forget_history(sensor);
    }

    sensor->last_time = time;
    sensor->last_value[kind] = value;
    struct channel *channel = &sensor->channels[kind];
    KEEP_ADDRESS(channel);
    int32_t scaled_ema = update_channel(channel, value);
    update_alarm(sensor, kind, scaled_ema);
}

#endif
