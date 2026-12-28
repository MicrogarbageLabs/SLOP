/* Stage 2: locate the fields of each line and gather them into a batch.
 *
 * Field lengths vary unpredictably from line to line, so nothing here branches on them. A line is
 * reduced to a bit mask of its non-digits, and two parts of that mask directly select the pshufb
 * controls that move every field to its fixed place. Masks that no valid line has select a control
 * that gathers nothing; the batch converter then finds the commas missing and rejects the record.
 * So does any wrong character, as all separators are gathered and compared there. */
#ifndef LINE_SCANNER_H
#define LINE_SCANNER_H

#include <immintrin.h>
#include "common.h"
#include "record_batch.h"

enum
{
    MAX_TIME_DIGITS = 9,
    MAX_SENSOR_DIGITS = 4,
    MAX_VALUE_DIGITS = 6,

    CHECK_DIGITS = 2,
    CHECK_FIELD = 1 + CHECK_DIGITS, /* last comma and the check */

    /* Longest valid line, including the '\r' that a CRLF file leaves at its end. */
    MAX_LINE = sizeof "123456789,1234,T,-123456,00\r" - 1,

    TEXT_BYTES = 32,                /* loaded at once; holds any valid line */

    /* scan_line may read this many bytes from the start of the line, whatever its length: the
     * back lane is loaded from wherever the second comma seems to be. */
    SCAN_READ_BYTES = 64,

    /* The tail pattern is the non-digit mask from the second comma to the check comma. In valid
     * lines these are ",K," then perhaps a minus, digits, and the check comma. */
    TAIL_VALUE = 3,                 /* offset of the value, sign included */
    MAX_TAIL_BITS = TAIL_VALUE + 1 + MAX_VALUE_DIGITS + 1,
    TAIL_PATTERNS = 1 << MAX_TAIL_BITS
};

struct scanner_tables
{
    /* Controls for the lanes described in enum field_slots. Sparse, but the few entries that
     * occur in practice are close together. */
    __m128i front_shuffle[TEXT_BYTES + 1][TEXT_BYTES];  /* [second comma offset][first] */
    __m128i back_shuffle[TAIL_PATTERNS];

    /* 32 bytes of 0xff then 32 of zero: loading at 32 - n gives a mask of the first n bytes. */
    uint8_t prefix_mask[2 * TEXT_BYTES];
};

/* Built once, before main; read-only afterwards. */
extern struct scanner_tables scanner_tables;

ALWAYS_INLINE uint32_t bits_not_digit(__m256i text)
{
    /* Shift '0'..'9' to the ten lowest signed bytes so one signed compare tests the range. */
    __m256i shifted = _mm256_add_epi8(text, _mm256_set1_epi8((char)(INT8_MIN - '0')));
    return _mm256_movemask_epi8(_mm256_cmpgt_epi8(shifted, _mm256_set1_epi8(INT8_MIN + 9)));
}

/* XORs the first `count` bytes of text down to 8 bytes; the batch stage folds those to one. */
ALWAYS_INLINE __m128i xor_prefix_to_8_bytes(__m256i text, size_t count)
{
    const uint8_t *mask = scanner_tables.prefix_mask + TEXT_BYTES - count;
    __m256i kept = _mm256_and_si256(text, _mm256_loadu_si256((const __m256i *)mask));
    __m128i half = _mm_xor_si128(_mm256_castsi256_si128(kept), _mm256_extracti128_si256(kept, 1));
    return _mm_xor_si128(half, _mm_unpackhi_epi64(half, half));
}

/* Returns the length of a non-empty line without the '\r' of a CRLF line end, if it has one.
 * Computed without a branch, so files with mixed line ends are no slower. */
ALWAYS_INLINE size_t drop_carriage_return(const char *line, size_t length)
{
    return length - (line[length - 1] == '\r');
}

/* Stores the line in the given slot of the batch and returns true, or returns false if it is
 * already known to be malformed. The line may still end in the '\r' of a CRLF line end.
 * SCAN_READ_BYTES must be readable at line. */
ALWAYS_INLINE bool scan_line(const char *line, size_t length,
                             struct record_batch *batch, size_t slot)
{
    if (UNLIKELY(length - MIN_LINE > MAX_LINE - MIN_LINE))
        return false;

    /* This can leave a line one byte too short, and one without a '\r' can be one byte too long.
     * Neither has the fields of a valid line, so the steps below reject both. */
    length = drop_carriage_return(line, length);
    __m256i text = _mm256_loadu_si256((const __m256i *)line);

    /* The check comma is taken for granted here, and verified with the other separators. */
    size_t check_comma = length - CHECK_FIELD;
    uint32_t separators = _bzhi_u32(bits_not_digit(text), (uint32_t)check_comma);
    separators |= 1u << check_comma;

    uint32_t after_time = _blsr_u32(separators);
    uint32_t first_comma = _tzcnt_u32(separators);
    uint32_t second_comma = _tzcnt_u32(after_time);     /* 32 if there is none, */
    uint32_t tail_pattern = after_time >> (second_comma & 31);  /* and then this is zero */
    if (UNLIKELY(tail_pattern >= TAIL_PATTERNS))
        return false;

    const __m128i *front_shuffle = &scanner_tables.front_shuffle[second_comma][first_comma];
    const __m128i *back_shuffle = &scanner_tables.back_shuffle[tail_pattern];
    __m256i shuffle = _mm256_inserti128_si256(
        _mm256_castsi128_si256(_mm_load_si128(front_shuffle)), _mm_load_si128(back_shuffle), 1);
    const __m128i *back_text = (const __m128i *)(line + second_comma + 1);
    __m256i lanes = _mm256_inserti128_si256(text, _mm_loadu_si128(back_text), 1);

    _mm256_store_si256(&batch->fields[slot], _mm256_shuffle_epi8(lanes, shuffle));
    _mm_storel_epi64((__m128i *)&batch->partial_xor[slot],
                     xor_prefix_to_8_bytes(text, check_comma));
    return true;
}

#endif
