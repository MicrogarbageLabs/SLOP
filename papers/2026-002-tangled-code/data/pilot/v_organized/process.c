/* process.c - entry point: split the log into lines, apply each one to the
   log state, then write the report. */
#include "process.h"

#include <string.h>

#include "log_state.h"
#include "record.h"
#include "report.h"
#include "sensor.h"

static void apply_record(log_state *state, const record *rec)
{
    line_totals *totals = &state->totals;

    switch (sensor_update(&state->sensors[rec->sensor], rec))
    {
        case SENSOR_OUT_OF_RANGE:
            totals->range++;
            break;
        case SENSOR_STALE:
            totals->stale++;
            break;
        case SENSOR_ACCEPTED_AFTER_RESET:
            totals->resets++;
            totals->ok++;
            break;
        case SENSOR_ACCEPTED:
            totals->ok++;
            break;
    }
}

static void process_line(log_state *state, const char *line, const char *end)
{
    record rec;

    state->totals.lines++;
    switch (record_parse(line, end, &rec))
    {
        case PARSE_BAD_FORMAT:
            state->totals.bad++;
            break;
        case PARSE_BAD_CHECK:
            state->totals.crc++;
            break;
        case PARSE_OK:
            apply_record(state, &rec);
            break;
    }
}

size_t process(const char *in, size_t len, char *out, size_t cap)
{
    log_state state = { 0 };
    const char *line = in;
    const char *in_end = in + len;

    while (line < in_end)
    {
        const char *newline = memchr(line, '\n', (size_t)(in_end - line));
        const char *line_end = newline ? newline : in_end;

        process_line(&state, line, line_end);
        line = newline ? newline + 1 : in_end;
    }
    return report_write(&state, out, cap);
}
