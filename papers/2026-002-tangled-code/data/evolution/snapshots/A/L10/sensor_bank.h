/* Stage 4: apply converted records to the per-sensor state. */
#ifndef SENSOR_BANK_H
#define SENSOR_BANK_H

#include "common.h"

enum
{
    SENSOR_COUNT = MAX_SENSOR + 1,
    CACHE_LINE_BYTES = 64,
    NO_TIME = -1,               /* below every valid time, so a first record is always newer */
    NO_EMA = INT32_MIN,
    CLOCK_RESET_STEP = 1000000, /* going back further than this means the clock was reset */
    EMA_SCALE = 16,             /* emas are kept in 1/16 units, to get close to a steady input */
    EMA_DIVISOR = 8,

    /* The temperature alarm turns on after a run of records with emas of at least the first limit,
     * and off below the second. */
    HOT_ON_SCALED_EMA = 900 * EMA_SCALE,
    HOT_STAY_SCALED_EMA = 850 * EMA_SCALE,
    HOT_RUN = 3,

    /* The pressure alarm turns on at an ema of at most the first limit, and off above the second. */
    LOW_PRESSURE_ON_SCALED_EMA = 9900 * EMA_SCALE,
    LOW_PRESSURE_STAY_SCALED_EMA = 10000 * EMA_SCALE,
    LOW_PRESSURE_RUN = 1,

    ALARM_KIND_COUNT = KIND_PRESSURE + 1 /* the types with an alarm come first */
};

/* The level of an alarm that is on is ALARM_ON. Otherwise it is lower by the number of consecutive
 * records still needed to turn the alarm on, so an alarm idles at ALARM_ON minus its run length. */
enum alarm_level
{
    ALARM_ON = HOT_RUN, /* the longest run */
    ALARM_LEVELS
};

/* Statistics of one measurement type on one sensor. Its latest value and the sum of its values are
 * in struct sensor instead, which keeps this at 16 bytes. */
struct channel
{
    uint32_t count;
    int32_t min;
    int32_t max;
    int32_t scaled_ema;     /* in units of 1 / EMA_SCALE, or NO_EMA */
};

/* Fills exactly two cache lines, the channels being the second, so a measurement touches no more
 * than two. Kept this compact because the sensors are too many for L1 and should take up little of
 * L2. */
struct sensor
{
    _Alignas(CACHE_LINE_BYTES) int32_t last_time;
    int32_t last_value[CHANNEL_COUNT];  /* of the latest applied record; kept on clock resets */
    uint32_t alarm_count[ALARM_KIND_COUNT];     /* times the alarm turned on */
    uint8_t alarm_level[CHANNEL_COUNT]; /* never changes for types without an alarm */
    int64_t value_sum[CHANNEL_COUNT];   /* of all values counted; kept on clock resets */
    _Alignas(CACHE_LINE_BYTES) struct channel channels[CHANNEL_COUNT];
};
_Static_assert(sizeof(struct sensor) == 2 * CACHE_LINE_BYTES,
               "a sensor should have no needless padding");

struct tally
{
    uint64_t lines, bad, crc, range, stale, duplicate, resets;
    uint64_t muted;     /* measurements accepted but ignored because their sensor was muted */
};

struct sensor_bank
{
    struct sensor sensors[SENSOR_COUNT];
    struct sensor ignored;      /* takes the measurements of muted sensors; never reported */
    bool muted[SENSOR_COUNT];   /* not in struct sensor, which has no room left */
    struct tally tally;
};

/* A record raises the alarm level, or keeps it at ALARM_ON, if
 * direction * scaled_ema >= threshold[level]; otherwise the level drops to idle_level. */
struct alarm_rule
{
    int32_t direction;      /* 1 if high emas are alarming, -1 if low ones are */
    uint32_t idle_level;
    int32_t threshold[ALARM_LEVELS];
};

/* Types without an alarm get an unreachable threshold, which spares a branch on the unpredictable
 * type. */
#define NO_ALARM_RULE {.direction = 1, .threshold = {[0 ... ALARM_ON] = INT32_MAX}}

static const struct alarm_rule ALARM_RULES[CHANNEL_COUNT] =
{
    [KIND_TEMPERATURE] =
    {
        .direction = 1,
        .idle_level = ALARM_ON - HOT_RUN,
        .threshold = {[0 ... ALARM_ON - 1] = HOT_ON_SCALED_EMA, [ALARM_ON] = HOT_STAY_SCALED_EMA}
    },
    [KIND_PRESSURE] =
    {
        .direction = -1,
        .idle_level = ALARM_ON - LOW_PRESSURE_RUN,
        .threshold =
        {
            [0 ... ALARM_ON - 1] = -LOW_PRESSURE_ON_SCALED_EMA,
            [ALARM_ON] = -LOW_PRESSURE_STAY_SCALED_EMA
        }
    },
    [KIND_HUMIDITY] = NO_ALARM_RULE,
    [KIND_VOLTAGE] = NO_ALARM_RULE
};

/* Forgets the history that a clock reset invalidates: averages, alarms and runs towards an alarm. */
static inline void forget_history(struct sensor *sensor)
{
    for (int kind = 0; kind < CHANNEL_COUNT; kind++)
    {
        sensor->channels[kind].scaled_ema = NO_EMA;
        sensor->alarm_level[kind] = (uint8_t)ALARM_RULES[kind].idle_level;
    }
}

static inline void init_sensor_bank(struct sensor_bank *bank)
{
    memset(bank, 0, sizeof *bank);
    for (int s = 0; s < SENSOR_COUNT; s++)
    {
        struct sensor *sensor = &bank->sensors[s];
        sensor->last_time = NO_TIME;
        for (int kind = 0; kind < CHANNEL_COUNT; kind++)
        {
            sensor->channels[kind].min = INT32_MAX;
            sensor->channels[kind].max = INT32_MIN;
        }
        forget_history(sensor);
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
    const struct alarm_rule *rule = &ALARM_RULES[kind];
    uint32_t old_level = sensor->alarm_level[kind];
    uint32_t raised_level = old_level + (old_level != ALARM_ON);
    bool alarming = rule->direction * scaled_ema >= rule->threshold[old_level];
    uint32_t level = alarming ? raised_level : rule->idle_level;
    if (UNLIKELY(level != old_level))
    {
        sensor->alarm_level[kind] = (uint8_t)level;
        sensor->alarm_count[kind] += level == ALARM_ON;
    }
}

/* Applies an accepted measurement to the statistics of a sensor. */
ALWAYS_INLINE void apply_measurement(struct sensor *sensor, uint32_t kind, int32_t value)
{
    sensor->last_value[kind] = value;
    sensor->value_sum[kind] += value;
    struct channel *channel = &sensor->channels[kind];
    KEEP_ADDRESS(channel);
    int32_t scaled_ema = update_channel(channel, value);
    update_alarm(sensor, kind, scaled_ema);
}

/* Accepts the record unless it is stale or repeats the last accepted time. Its value must already
 * be checked and clamped. Mute records and clock resets change whether the sensor is muted. */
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
        bank->muted[sensor_id] = false;
    }

    sensor->last_time = time;
    if (UNLIKELY(kind == KIND_MUTE))
    {
        bank->muted[sensor_id] = value;
        return;
    }

    /* Whether a sensor is muted is hard to predict, so instead of branching on it, measurements of
     * muted sensors go to a sensor that nobody looks at. */
    bool muted = bank->muted[sensor_id];
    bank->tally.muted += muted;
    apply_measurement(muted ? &bank->ignored : sensor, kind, value);
}

#endif
