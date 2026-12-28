/* report.c - one line per active sensor channel, then the line totals. */
#include "report.h"

#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>

typedef struct
{
    char *buffer;
    size_t capacity;
    size_t length;
} text_writer;

/* Appends formatted text. The caller of process() guarantees enough room. */
__attribute__((format(gnu_printf, 2, 3)))
static void append(text_writer *writer, const char *format, ...)
{
    va_list args;

    va_start(args, format);
    writer->length += (size_t)vsnprintf(writer->buffer + writer->length,
                                        writer->capacity - writer->length,
                                        format, args);
    va_end(args);
}

static void write_channel(text_writer *writer, int sensor_id,
                          const sensor *sen, record_type type)
{
    const channel *chan = &sen->channels[type];

    append(writer, "s%d %c n=%" PRIu64 " min=%" PRId32 " max=%" PRId32,
           sensor_id, record_type_letter(type),
           chan->count, chan->min, chan->max);

    if (chan->has_ema)
        append(writer, " ema=%" PRId32, chan->ema);
    else
        append(writer, " ema=-");

    if (type == TYPE_TEMPERATURE)
        append(writer, " alarms=%" PRIu64, sen->alarm_count);
    append(writer, "\n");
}

static void write_totals(text_writer *writer, const line_totals *totals)
{
    append(writer,
           "lines=%" PRIu64 " ok=%" PRIu64 " bad=%" PRIu64 " crc=%" PRIu64
           " range=%" PRIu64 " stale=%" PRIu64 " resets=%" PRIu64 "\n",
           totals->lines, totals->ok, totals->bad, totals->crc,
           totals->range, totals->stale, totals->resets);
}

size_t report_write(const log_state *state, char *out, size_t cap)
{
    text_writer writer = { out, cap, 0 };

    for (int id = 0; id < SENSOR_COUNT; id++)
    {
        const sensor *sen = &state->sensors[id];

        for (int type = 0; type < TYPE_COUNT; type++)
        {
            if (sen->channels[type].count > 0)
                write_channel(&writer, id, sen, (record_type)type);
        }
    }
    write_totals(&writer, &state->totals);
    return writer.length;
}
