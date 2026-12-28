/* The records of one window of input, stored as columns.
 *
 * The line scanner fills the first group of columns, the batch converter turns those into the
 * second group several records at a time, and the sensor bank consumes the result. */
#ifndef RECORD_BATCH_H
#define RECORD_BATCH_H

#include <immintrin.h>
#include "common.h"
#include "newline_index.h"

enum
{
    MIN_LINE = sizeof "1,1,T,1,00" - 1,

    /* Records converted together. */
    CONVERT_GROUP = 8,

    /* Enough for all lines ending in one window: one begun earlier, then valid ones packed as
     * tightly as possible, rounded up to whole groups. */
    BATCH_RECORDS =
        (1 + WINDOW_BYTES / (MIN_LINE + 1) + CONVERT_GROUP) / CONVERT_GROUP * CONVERT_GROUP
};

/* Where the scanner puts the characters of a line in `fields`, whose front lane is bytes 0-15 and
 * back lane bytes 16-31. Numbers are right-aligned and unused bytes are zero. In each lane, bytes
 * 4-7 hold the separators (and the rarely used ninth time digit):
 *     front:  s s s s   , , 0 t   t t t t   t t t t
 *     back:   c 0 c 0   K , m ,   0 0 v v   v v v v
 * where c is a check digit, K the type letter and m the first character of the value: its minus,
 * or else a second copy of its first digit.
 * Numbers thus fall into 4-digit groups and the check digits into 16-bit units. */
enum field_slots
{
    /* front lane */
    SENSOR_SLOT_END = 4,
    TIME_COMMA_SLOT = 4,
    SENSOR_COMMA_SLOT = 5,
    TIME_SLOT_END = 16,

    /* back lane */
    CHECK_SLOT_1 = 0,
    CHECK_SLOT_2 = 2,
    KIND_SLOT = 4,
    KIND_COMMA_SLOT = 5,
    MINUS_SLOT = 6,
    CHECK_COMMA_SLOT = 7,
    VALUE_SLOT_END = 16
};

/* Reasons, as bit flags, not to accept a record without a closer look. */
enum suspicion
{
    SUSPECT_FORMAT = 1,
    SUSPECT_CHECK = 2,
    SUSPECT_RANGE = 4
};

struct record_batch
{
    /* Written by the scanner. */
    __m256i fields[BATCH_RECORDS];
    _Alignas(32) uint64_t partial_xor[BATCH_RECORDS];   /* XOR of its bytes = line's check */

    /* Written by the converter. */
    _Alignas(32) uint32_t kind[BATCH_RECORDS];          /* enum record_kind */
    _Alignas(32) int32_t time[BATCH_RECORDS];
    _Alignas(32) uint32_t sensor[BATCH_RECORDS];
    _Alignas(32) int32_t value[BATCH_RECORDS];          /* limited to the kind's range */
    _Alignas(32) uint32_t check_text[BATCH_RECORDS];    /* the two characters, first lowest */
    _Alignas(32) uint32_t suspect[BATCH_RECORDS];       /* enum suspicion flags */
};

#endif
