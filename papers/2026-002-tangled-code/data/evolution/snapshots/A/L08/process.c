/* Sensor log processor (see SPEC.md).
 *
 * The input is handled in windows small enough for the L1 cache. Each window passes through
 *     newline_index.h -> line_scanner.h -> batch_converter.h -> sensor_bank.h
 * and report.c writes the result at the end. Splitting the work into short loops over batches lets
 * number conversion use SIMD across lines, and keeps a mispredicted branch in one stage from
 * discarding work of the others. */
#include "batch_converter.h"
#include "common.h"
#include "line_scanner.h"
#include "newline_index.h"
#include "record_batch.h"
#include "report.h"
#include "sensor_bank.h"

static inline void count_fault(struct tally *tally, enum fault fault)
{
    switch (fault)
    {
        case FAULT_MALFORMED: tally->bad++; break;
        case FAULT_CHECK: tally->crc++; break;
        case FAULT_RANGE: tally->range++; break;
    }
}

/* How far ahead of the line being scanned to fetch input. The newline index runs through a window
 * far faster than memory delivers it, so the windows after it are requested while there is other
 * work to do. The hardware prefetcher alone falls behind and stops at every page boundary. */
enum { PREFETCH_BYTES = 2 * WINDOW_BYTES };

/* Converts and applies the `count` records that scan_line put in the batch. */
ALWAYS_INLINE void finish_batch(struct sensor_bank *bank, struct record_batch *batch, size_t count)
{
    convert_batch(batch, count);
    for (size_t i = 0; i < count; i++)
    {
        if (UNLIKELY(batch->suspect[i]))
            count_fault(&bank->tally, diagnose_suspect(batch, i));
        else
            apply_record(bank, batch->sensor[i], batch->kind[i], batch->time[i], batch->value[i]);
    }
}

/* Handles whole blocks of input whose lines can be over-read safely. Returns the start of the first
 * line that was not processed. */
static const char *process_body(struct sensor_bank *bank, struct record_batch *batch,
                                const char *in, size_t len)
{
    struct newline_index index;
    const char *line = in;
    size_t safe = len < SCAN_READ_BYTES ? 0 : len - SCAN_READ_BYTES;
    size_t body = safe / BLOCK_BYTES * BLOCK_BYTES;

    for (size_t at = 0; at < body; at += WINDOW_BYTES)
    {
        const char *window = in + at;
        index_newlines(&index, window, body - at < WINDOW_BYTES ? body - at : WINDOW_BYTES);

        size_t scanned = 0;
        for (size_t i = 0; i < index.count; i++)
        {
            const char *line_end = window + index.offsets[i];
            _mm_prefetch(line_end + PREFETCH_BYTES, _MM_HINT_T0); /* harmless past the end */
            scanned += scan_line(line, (size_t)(line_end - line), batch, scanned);
            line = line_end + 1;
        }
        bank->tally.lines += index.count;
        bank->tally.bad += index.count - scanned;
        finish_batch(bank, batch, scanned);
    }
    return line;
}

/* Handles the lines near the end of the input through a padded copy, so nothing past the end is
 * read. */
static void process_tail(struct sensor_bank *bank, struct record_batch *batch,
                         const char *line, const char *end)
{
    size_t lines = 0;
    size_t scanned = 0; /* cannot fill the batch: two blocks or a single line are left */
    while (line < end)
    {
        const char *newline = memchr(line, '\n', (size_t)(end - line));
        const char *line_end = newline ? newline : end;
        size_t length = (size_t)(line_end - line);

        /* An overlong line is rejected by its length alone, so a truncated copy is enough. */
        char padded[SCAN_READ_BYTES] = {0};
        memcpy(padded, line, length < sizeof padded ? length : sizeof padded);
        scanned += scan_line(padded, length, batch, scanned);
        lines++;
        line = line_end + 1;
    }
    bank->tally.lines += lines;
    bank->tally.bad += lines - scanned;
    finish_batch(bank, batch, scanned);
}

size_t process(const char *in, size_t len, char *out, size_t cap)
{
    (void)cap; /* the caller guarantees room for the largest report */
    struct sensor_bank bank;
    init_sensor_bank(&bank);
    struct record_batch batch;
    const char *rest = process_body(&bank, &batch, in, len);
    process_tail(&bank, &batch, rest, in + len);
    return write_report(&bank, out);
}
