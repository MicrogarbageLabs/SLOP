#include "report.h"

static const char KIND_LETTER[CHANNEL_COUNT] =
{
    [KIND_TEMPERATURE] = 'T',
    [KIND_PRESSURE] = 'P',
    [KIND_HUMIDITY] = 'H',
    [KIND_VOLTAGE] = 'V'
};

/* Each put_* function writes at `out` and returns the position after what it wrote. */

static char *put_text(char *out, const char *text)
{
    size_t length = strlen(text);
    memcpy(out, text, length);
    return out + length;
}

static char *put_number(char *out, int64_t number)
{
    char reversed[20];
    int digits = 0;
    uint64_t rest = number < 0 ? -(uint64_t)number : (uint64_t)number;
    if (number < 0)
        *out++ = '-';
    do
    {
        reversed[digits++] = (char)('0' + rest % 10);
        rest /= 10;
    }
    while (rest);
    while (digits)
        *out++ = reversed[--digits];
    return out;
}

static char *put_field(char *out, const char *label, int64_t number)
{
    return put_number(put_text(out, label), number);
}

static char *put_channel(char *out, int sensor_id, const struct sensor *sensor, int kind)
{
    const struct channel *channel = &sensor->channels[kind];
    out = put_field(out, "s", sensor_id);
    *out++ = ' ';
    *out++ = KIND_LETTER[kind];
    out = put_field(out, " n=", channel->count);
    out = put_field(out, " min=", channel->min);
    out = put_field(out, " max=", channel->max);
    out = put_field(out, " mean=", sensor->value_sum[kind] / (int64_t)channel->count);
    if (channel->scaled_ema == NO_EMA)
        out = put_text(out, " ema=-");
    else
        out = put_field(out, " ema=", channel->scaled_ema / EMA_SCALE);
    out = put_field(out, " last=", sensor->last_value[kind]);
    if (kind < ALARM_KIND_COUNT)
        out = put_field(out, " alarms=", sensor->alarm_count[kind]);
    *out++ = '\n';
    return out;
}

static char *put_tally(char *out, const struct tally *tally)
{
    uint64_t ok = tally->lines - tally->bad - tally->crc - tally->range - tally->stale
                  - tally->duplicate;
    out = put_field(out, "lines=", tally->lines);
    out = put_field(out, " ok=", ok);
    out = put_field(out, " bad=", tally->bad);
    out = put_field(out, " crc=", tally->crc);
    out = put_field(out, " range=", tally->range);
    out = put_field(out, " stale=", tally->stale);
    out = put_field(out, " dup=", tally->duplicate);
    out = put_field(out, " resets=", tally->resets);
    out = put_field(out, " muted=", tally->muted);
    *out++ = '\n';
    return out;
}

size_t write_report(const struct sensor_bank *bank, char *out)
{
    char *end = out;
    for (int s = 0; s < SENSOR_COUNT; s++)
        for (int kind = 0; kind < CHANNEL_COUNT; kind++)
            if (bank->sensors[s].channels[kind].count)
                end = put_channel(end, s, &bank->sensors[s], kind);
    end = put_tally(end, &bank->tally);
    return (size_t)(end - out);
}
