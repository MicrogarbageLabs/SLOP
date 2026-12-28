/* sensor.c - range and time checks, statistics, and the temperature alarm. */
#include "sensor.h"

#define HUMIDITY_MIN    0
#define HUMIDITY_MAX    1000
#define PRESSURE_MIN    0
#define TEMPERATURE_MIN (-400)
#define TEMPERATURE_MAX 1500

/* A step back in time larger than this means the sensor's clock restarted;
   a smaller one is just a late or repeated record. */
#define MAX_STALE_AGE 1000000

/* The gap between the thresholds keeps the alarm from chattering. */
#define ALARM_ON_EMA  900
#define ALARM_OFF_EMA 850

#define EMA_DIVISOR 8

typedef enum
{
    TIME_ADVANCED,
    TIME_STALE,
    TIME_CLOCK_RESET
} time_status;

static bool value_in_range(const record *rec)
{
    switch (rec->type)
    {
        case TYPE_PRESSURE:
            return rec->value >= PRESSURE_MIN;
        case TYPE_HUMIDITY:
            return rec->value >= HUMIDITY_MIN && rec->value <= HUMIDITY_MAX;
        default:
            return true;    /* temperatures are clamped, never rejected */
    }
}

static time_status classify_time(const sensor *sen, int32_t time)
{
    if (!sen->has_last_time || time > sen->last_time)
        return TIME_ADVANCED;
    if (sen->last_time - time <= MAX_STALE_AGE)
        return TIME_STALE;
    return TIME_CLOCK_RESET;
}

/* Drops the state that depends on continuous time. Counts, minimums and
   maximums describe the whole log, so they are kept. */
static void forget_history(sensor *sen)
{
    for (int type = 0; type < TYPE_COUNT; type++)
        sen->channels[type].has_ema = false;
    sen->alarm_on = false;
}

static int32_t clamp_temperature(int32_t value)
{
    if (value < TEMPERATURE_MIN)
        return TEMPERATURE_MIN;
    if (value > TEMPERATURE_MAX)
        return TEMPERATURE_MAX;
    return value;
}

static void channel_add(channel *chan, int32_t value)
{
    if (chan->count == 0 || value < chan->min)
        chan->min = value;
    if (chan->count == 0 || value > chan->max)
        chan->max = value;
    chan->count++;

    if (chan->has_ema)
        chan->ema += (value - chan->ema) / EMA_DIVISOR;
    else
        chan->ema = value;
    chan->has_ema = true;
}

static void update_alarm(sensor *sen)
{
    int32_t ema = sen->channels[TYPE_TEMPERATURE].ema;

    if (!sen->alarm_on && ema >= ALARM_ON_EMA)
    {
        sen->alarm_on = true;
        sen->alarm_count++;
    }
    else if (sen->alarm_on && ema < ALARM_OFF_EMA)
        sen->alarm_on = false;
}

static void accept_record(sensor *sen, const record *rec)
{
    channel *chan = &sen->channels[rec->type];

    sen->last_time = rec->time;
    sen->has_last_time = true;

    if (rec->type == TYPE_TEMPERATURE)
    {
        channel_add(chan, clamp_temperature(rec->value));
        update_alarm(sen);
    }
    else
        channel_add(chan, rec->value);
}

sensor_result sensor_update(sensor *sen, const record *rec)
{
    if (!value_in_range(rec))
        return SENSOR_OUT_OF_RANGE;

    time_status status = classify_time(sen, rec->time);

    if (status == TIME_STALE)
        return SENSOR_STALE;
    if (status == TIME_CLOCK_RESET)
        forget_history(sen);

    accept_record(sen, rec);
    return status == TIME_CLOCK_RESET ? SENSOR_ACCEPTED_AFTER_RESET
                                      : SENSOR_ACCEPTED;
}
