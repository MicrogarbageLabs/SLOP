/* Stage 4: apply converted records to the per-sensor state. */
#ifndef SENSOR_BANK_H
#define SENSOR_BANK_H

#include "common.h"

enum
{
    SENSOR_COUNT = 256,
    NO_TIME = -1,               /* below every valid time, so a first record is always newer */
    NO_EMA = INT32_MIN,
    CLOCK_RESET_STEP = 1000000, /* going back further than this means the clock was reset */
    EMA_DIVISOR = 8,
    ALARM_ON_EMA = 900,
    ALARM_OFF_EMA = 850
};

/* Statistics of one record type on one sensor. */
struct channel
{
    uint32_t count;
    int32_t min;
    int32_t max;
    int32_t ema;
};

/* Exactly one cache line. */
struct sensor
{
    _Alignas(64) int32_t last_time;
    uint32_t alarm_count;
    uint8_t alarm_on[KIND_COUNT];   /* only the temperature entry can ever become 1 */
    struct channel channels[KIND_COUNT];
};
_Static_assert(sizeof(struct sensor) == 64, "a sensor should fill one cache line");

struct tally
{
    uint64_t lines, bad, crc, range, stale, resets;
};

struct sensor_bank
{
    struct sensor sensors[SENSOR_COUNT];
    struct tally tally;
};

/* The alarm is on after a record if ema >= ALARM_THRESHOLD[kind][alarm was on]. Types without an
 * alarm get an unreachable threshold, which spares a branch on the unpredictable type. */
static const int32_t ALARM_THRESHOLD[KIND_COUNT][2] =
{
    [KIND_TEMPERATURE] = {ALARM_ON_EMA, ALARM_OFF_EMA},
    [KIND_PRESSURE] = {INT32_MAX, INT32_MAX},
    [KIND_HUMIDITY] = {INT32_MAX, INT32_MAX}
};

static inline void init_sensor_bank(struct sensor_bank *bank)
{
    memset(bank, 0, sizeof *bank);
    for (int s = 0; s < SENSOR_COUNT; s++)
    {
        bank->sensors[s].last_time = NO_TIME;
        for (int kind = 0; kind < KIND_COUNT; kind++)
            bank->sensors[s].channels[kind] =
                (struct channel){.min = INT32_MAX, .max = INT32_MIN, .ema = NO_EMA};
    }
}

static inline void forget_averages(struct sensor *sensor)
{
    for (int kind = 0; kind < KIND_COUNT; kind++)
    {
        sensor->channels[kind].ema = NO_EMA;
        sensor->alarm_on[kind] = 0;
    }
}

/* Folds a value into the channel and returns the new ema. */
ALWAYS_INLINE int32_t update_channel(struct channel *channel, int32_t value)
{
    channel->count++;
    /* New extremes soon become rare, so these predict better than unconditional updates cost. */
    if (UNLIKELY(value < channel->min))
        channel->min = value;
    if (UNLIKELY(value > channel->max))
        channel->max = value;

    int32_t ema = channel->ema;
    if (UNLIKELY(ema == NO_EMA))
        ema = value;
    else
        ema += (value - ema) / EMA_DIVISOR;
    channel->ema = ema;
    return ema;
}

ALWAYS_INLINE void update_alarm(struct sensor *sensor, uint32_t kind, int32_t ema)
{
    uint32_t was_on = sensor->alarm_on[kind];
    uint32_t is_on = ema >= ALARM_THRESHOLD[kind][was_on];
    if (UNLIKELY(is_on != was_on))
    {
        sensor->alarm_on[kind] = (uint8_t)is_on;
        sensor->alarm_count += is_on;
    }
}

/* Accepts the record unless it is stale. Its value must already be checked and clamped. */
ALWAYS_INLINE void apply_record(struct sensor_bank *bank, uint32_t sensor_id,
                                uint32_t kind, int32_t time, int32_t value)
{
    struct sensor *sensor = &bank->sensors[sensor_id];
    KEEP_ADDRESS(sensor);
    if (UNLIKELY(time <= sensor->last_time))
    {
        if (sensor->last_time - time <= CLOCK_RESET_STEP)
        {
            bank->tally.stale++;
            return;
        }
        bank->tally.resets++;
        forget_averages(sensor);
    }

    sensor->last_time = time;
    struct channel *channel = &sensor->channels[kind];
    KEEP_ADDRESS(channel);
    int32_t ema = update_channel(channel, value);
    update_alarm(sensor, kind, ema);
}

#endif
