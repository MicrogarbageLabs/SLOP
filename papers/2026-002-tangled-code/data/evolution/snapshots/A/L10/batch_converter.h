/* Stage 3: turn the gathered text of a batch into numbers and verify separators, checks and ranges,
 * eight records at a time. */
#ifndef BATCH_CONVERTER_H
#define BATCH_CONVERTER_H

#include <immintrin.h>
#include "common.h"
#include "record_batch.h"

enum
{
    TIME_TOP_SHIFT = 14,        /* the ninth time digit travels above a 4-digit sensor */
    TIME_TOP_UNIT = 100000000
};

/* The range of values each kind may have. Temperatures outside it are limited to it, records of
 * other kinds are rejected. */
enum
{
    MIN_TEMPERATURE = -400,
    MAX_TEMPERATURE = 1500,
    MIN_PRESSURE = 0,
    MAX_PRESSURE = INT32_MAX,
    MIN_HUMIDITY = 0,
    MAX_HUMIDITY = 1000,
    MIN_VOLTAGE = 0,
    MAX_VOLTAGE = 5000,
    MIN_MUTE = 0,
    MAX_MUTE = 1
};

/* Limits eight values to the range of their kinds. Sets *rejected to all ones for each record
 * that must be rejected because its value was outside. */
ALWAYS_INLINE __m256i limit_values(__m256i value, __m256i kind, __m256i *rejected)
{
    /* Small tables indexed by kind. */
    const __m256i lowest = _mm256_setr_epi32(
        MIN_TEMPERATURE, MIN_PRESSURE, MIN_HUMIDITY, MIN_VOLTAGE, MIN_MUTE, 0, 0, 0);
    const __m256i highest = _mm256_setr_epi32(
        MAX_TEMPERATURE, MAX_PRESSURE, MAX_HUMIDITY, MAX_VOLTAGE, MAX_MUTE, 0, 0, 0);

    __m256i limited = _mm256_max_epi32(value, _mm256_permutevar8x32_epi32(lowest, kind));
    limited = _mm256_min_epi32(limited, _mm256_permutevar8x32_epi32(highest, kind));
    __m256i may_pass = _mm256_or_si256(
        _mm256_cmpeq_epi32(limited, value),
        _mm256_cmpeq_epi32(kind, _mm256_set1_epi32(KIND_TEMPERATURE)));
    *rejected = _mm256_xor_si256(may_pass, _mm256_set1_epi32(-1));
    return limited;
}

/* Converts the fields of two neighbouring records. Per record the result holds
 *     front lane: sensor | ninth time digit << TIME_TOP_SHIFT, lower eight time digits
 *     back lane:  check text (low 16 bits), value without sign */
ALWAYS_INLINE __m256i convert_pair(const __m256i *fields)
{
    /* Digits lose their '0', separators saturate to zero, and the check characters stay as they
     * are, with weights of 1 and 256. */
    const __m256i zero_digit = _mm256_setr_epi32(
        0x30303030, 0x3030ffff, 0x30303030, 0x30303030, 0, -1, 0x30303030, 0x30303030);
    const __m256i join_digits = _mm256_setr_epi64x(
        0x010a010a010a010a, 0x010a010a010a010a, 0x0001000100010001, 0x010a010a010a010a);
    const __m256i join_pairs = _mm256_setr_epi16(100, 1, 100, 1, 100, 1, 100, 1,
                                                 1, 256, 0, 0, 100, 1, 100, 1);
    const __m256i join_groups = _mm256_setr_epi16(
        1, 1 << TIME_TOP_SHIFT, 10000, 1, 1, 1 << TIME_TOP_SHIFT, 10000, 1,
        1, 0, 10000, 1, 1, 0, 10000, 1);

    __m256i groups[2];
    #pragma GCC unroll 2
    for (int i = 0; i < 2; i++)
    {
        /* Saturating subtraction leaves the zero fill at zero. */
        __m256i digits = _mm256_subs_epu8(fields[i], zero_digit);
        groups[i] = _mm256_madd_epi16(_mm256_maddubs_epi16(digits, join_digits), join_pairs);
    }
    return _mm256_madd_epi16(_mm256_packus_epi32(groups[0], groups[1]), join_groups);
}

/* Takes the even or odd 32-bit elements of a and b, in order within each lane. */
#define EVEN_ELEMENTS(a, b) _mm256_castps_si256(_mm256_shuffle_ps( \
    _mm256_castsi256_ps(a), _mm256_castsi256_ps(b), _MM_SHUFFLE(2, 0, 2, 0)))
#define ODD_ELEMENTS(a, b) _mm256_castps_si256(_mm256_shuffle_ps( \
    _mm256_castsi256_ps(a), _mm256_castsi256_ps(b), _MM_SHUFFLE(3, 1, 3, 1)))

/* Joins the front (or back) lanes of a and b. */
#define FRONT_LANES(a, b) _mm256_permute2x128_si256(a, b, 0x20)
#define BACK_LANES(a, b) _mm256_permute2x128_si256(a, b, 0x31)

/* Finishes the XOR of eight lines and spells each result as two lowercase hex characters, first
 * character lowest, in a 32-bit element. */
ALWAYS_INLINE __m256i expected_check_text(const uint64_t *partial_xor)
{
    const __m256i hex_digits = _mm256_broadcastsi128_si256(_mm_setr_epi8(
        '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f'));
    const __m256i low_nibble = _mm256_set1_epi32(0x0f);

    __m256i first = _mm256_load_si256((const __m256i *)partial_xor);
    __m256i second = _mm256_load_si256((const __m256i *)(partial_xor + 4));
    __m256i folded = _mm256_xor_si256(EVEN_ELEMENTS(first, second), ODD_ELEMENTS(first, second));
    folded = _mm256_permute4x64_epi64(folded, _MM_SHUFFLE(3, 1, 2, 0)); /* undo lane mixing */
    folded = _mm256_xor_si256(folded, _mm256_srli_epi32(folded, 16));
    folded = _mm256_xor_si256(folded, _mm256_srli_epi32(folded, 8));

    __m256i high = _mm256_and_si256(_mm256_srli_epi32(folded, 4), low_nibble);
    __m256i low = _mm256_and_si256(folded, low_nibble);
    __m256i nibbles = _mm256_or_si256(high, _mm256_slli_epi32(low, 8));
    __m256i text = _mm256_shuffle_epi8(hex_digits, nibbles);
    return _mm256_and_si256(text, _mm256_set1_epi32(0xffff));
}

/* Decodes the separators of eight records. Returns all ones for each record with a wrong one. */
ALWAYS_INLINE __m256i check_separators(const __m256i *fields, __m256i *kind, __m256i *sign)
{
    /* Collect the separator bytes, element 1 of each lane, of all records. */
    __m256i odd01 = ODD_ELEMENTS(fields[0], fields[1]);
    __m256i odd23 = ODD_ELEMENTS(fields[2], fields[3]);
    __m256i odd45 = ODD_ELEMENTS(fields[4], fields[5]);
    __m256i odd67 = ODD_ELEMENTS(fields[6], fields[7]);
    __m256i separators0 = EVEN_ELEMENTS(odd01, odd23);
    __m256i separators1 = EVEN_ELEMENTS(odd45, odd67);
    __m256i front = FRONT_LANES(separators0, separators1);
    __m256i back = BACK_LANES(separators0, separators1);

    /* Bits 1-3 of the letter, which permutevar8x32 uses alone after the shift, tell the types
     * apart: P is 0, T is 2, V is 3, H is 4 and M is 6. The letter found there must then be the
     * actual one; unused elements hold a letter that never leads to them, so they never match. */
    const __m256i kinds = _mm256_setr_epi32(KIND_PRESSURE, 0, KIND_TEMPERATURE, KIND_VOLTAGE,
                                            KIND_HUMIDITY, 0, KIND_MUTE, 0);
    const __m256i letters = _mm256_setr_epi32('P', 'T', 'T', 'V', 'H', 'T', 'M', 'T');
    __m256i kind_index = _mm256_srli_epi32(back, 1);
    __m256i letter = _mm256_permutevar8x32_epi32(letters, kind_index);
    *kind = _mm256_permutevar8x32_epi32(kinds, kind_index);

    /* The minus slot holds the first character of the value: a minus or a digit. */
    const __m256i minus_slot = _mm256_set1_epi32(0xff << 16);
    __m256i value_start = _mm256_and_si256(back, minus_slot);
    __m256i negative = _mm256_cmpeq_epi32(value_start, _mm256_set1_epi32('-' << 16));
    __m256i digit = _mm256_and_si256(
        _mm256_cmpgt_epi32(value_start, _mm256_set1_epi32(('0' - 1) << 16)),
        _mm256_cmpgt_epi32(_mm256_set1_epi32(('9' + 1) << 16), value_start));
    *sign = negative;

    const __m256i back_commas = _mm256_set1_epi32(',' << 8 | ',' << 24);
    __m256i back_expected = _mm256_or_si256(back_commas, letter);
    __m256i back_found = _mm256_andnot_si256(minus_slot, back);
    const __m256i front_commas = _mm256_set1_epi32(',' | ',' << 8);
    __m256i front_found = _mm256_and_si256(front, _mm256_set1_epi32(0xffff));
    __m256i valid = _mm256_and_si256(_mm256_cmpeq_epi32(back_found, back_expected),
                                     _mm256_cmpeq_epi32(front_found, front_commas));
    valid = _mm256_and_si256(valid, _mm256_or_si256(negative, digit));
    return _mm256_xor_si256(valid, _mm256_set1_epi32(-1));
}

ALWAYS_INLINE __m256i flag_where(__m256i condition, enum suspicion flag)
{
    return _mm256_and_si256(condition, _mm256_set1_epi32(flag));
}

ALWAYS_INLINE void convert_group(struct record_batch *batch, size_t at)
{
    const __m256i *fields = batch->fields + at;
    __m256i pair0 = convert_pair(fields);
    __m256i pair1 = convert_pair(fields + 2);
    __m256i pair2 = convert_pair(fields + 4);
    __m256i pair3 = convert_pair(fields + 6);

    __m256i even0 = EVEN_ELEMENTS(pair0, pair1);
    __m256i even1 = EVEN_ELEMENTS(pair2, pair3);
    __m256i odd0 = ODD_ELEMENTS(pair0, pair1);
    __m256i odd1 = ODD_ELEMENTS(pair2, pair3);

    __m256i sensor_and_top = FRONT_LANES(even0, even1);
    __m256i sensor =
        _mm256_and_si256(sensor_and_top, _mm256_set1_epi32((1 << TIME_TOP_SHIFT) - 1));
    __m256i time_top = _mm256_srli_epi32(sensor_and_top, TIME_TOP_SHIFT);
    __m256i time = _mm256_add_epi32(
        FRONT_LANES(odd0, odd1), _mm256_mullo_epi32(time_top, _mm256_set1_epi32(TIME_TOP_UNIT)));

    __m256i kind, sign, out_of_range;
    __m256i bad_separator = check_separators(fields, &kind, &sign);
    __m256i value = _mm256_sub_epi32(_mm256_xor_si256(BACK_LANES(odd0, odd1), sign), sign);
    value = limit_values(value, kind, &out_of_range);

    __m256i sensor_excess = _mm256_cmpgt_epi32(sensor, _mm256_set1_epi32(MAX_SENSOR));
    __m256i check_text = _mm256_and_si256(BACK_LANES(even0, even1), _mm256_set1_epi32(0xffff));
    __m256i check_matches =
        _mm256_cmpeq_epi32(check_text, expected_check_text(batch->partial_xor + at));

    __m256i suspect = _mm256_andnot_si256(check_matches, _mm256_set1_epi32(SUSPECT_CHECK));
    suspect = _mm256_or_si256(suspect, flag_where(out_of_range, SUSPECT_RANGE));
    suspect = _mm256_or_si256(
        suspect, flag_where(_mm256_or_si256(bad_separator, sensor_excess), SUSPECT_FORMAT));

    _mm256_store_si256((__m256i *)(batch->kind + at), kind);
    _mm256_store_si256((__m256i *)(batch->time + at), time);
    _mm256_store_si256((__m256i *)(batch->sensor + at), sensor);
    _mm256_store_si256((__m256i *)(batch->value + at), value);
    _mm256_store_si256((__m256i *)(batch->check_text + at), check_text);
    _mm256_store_si256((__m256i *)(batch->suspect + at), suspect);
}

ALWAYS_INLINE void convert_batch(struct record_batch *batch, size_t count)
{
    /* The last group may include stale entries past the count; their results are never used. */
    for (size_t at = 0; at < count; at += CONVERT_GROUP)
        convert_group(batch, at);
}

ALWAYS_INLINE bool is_lower_hex(uint8_t c)
{
    return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
}

enum fault
{
    FAULT_MALFORMED,
    FAULT_CHECK,
    FAULT_RANGE
};

/* Tells what is wrong with a suspect record; the first fault that applies counts. */
ALWAYS_INLINE enum fault diagnose_suspect(const struct record_batch *batch, size_t i)
{
    uint8_t first = (uint8_t)batch->check_text[i];
    uint8_t second = (uint8_t)(batch->check_text[i] >> 8);
    if ((batch->suspect[i] & SUSPECT_FORMAT) || !is_lower_hex(first) || !is_lower_hex(second))
        return FAULT_MALFORMED;
    if (batch->suspect[i] & SUSPECT_CHECK)
        return FAULT_CHECK;
    return FAULT_RANGE;
}

#endif
