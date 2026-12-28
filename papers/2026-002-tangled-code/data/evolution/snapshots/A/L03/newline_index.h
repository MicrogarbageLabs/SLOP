/* Stage 1: find line ends, one window of input at a time.
 *
 * Locating newlines ahead of scanning means the scanner never has to wait for one line's length
 * before it can start on the next, so the CPU can overlap several lines. */
#ifndef NEWLINE_INDEX_H
#define NEWLINE_INDEX_H

#include <immintrin.h>
#include "common.h"

enum
{
    BLOCK_BYTES = 64,

    /* Input handled per batch: small enough to keep all batch data in L1 beside the sensors. */
    WINDOW_BYTES = 32 * BLOCK_BYTES,

    /* Offsets are stored in groups of this size without checking how many are real. A block of
     * normal log text rarely has more lines than this, so the group loop is well predicted. */
    OFFSETS_PER_GROUP = 4
};

struct newline_index
{
    size_t count;
    uint32_t offsets[WINDOW_BYTES + OFFSETS_PER_GROUP];
};

ALWAYS_INLINE uint64_t newline_bits(const char *block)
{
    const __m256i newline = _mm256_set1_epi8('\n');
    __m256i low = _mm256_loadu_si256((const __m256i *)block);
    __m256i high = _mm256_loadu_si256((const __m256i *)(block + 32));
    uint32_t low_bits = _mm256_movemask_epi8(_mm256_cmpeq_epi8(low, newline));
    uint32_t high_bits = _mm256_movemask_epi8(_mm256_cmpeq_epi8(high, newline));
    return low_bits | (uint64_t)high_bits << 32;
}

/* Records the offset of every newline in window[0..bytes); bytes is a multiple of BLOCK_BYTES. */
ALWAYS_INLINE void index_newlines(struct newline_index *index, const char *window, size_t bytes)
{
    size_t count = 0;
    for (size_t block = 0; block < bytes; block += BLOCK_BYTES)
    {
        uint64_t bits = newline_bits(window + block);
        uint32_t *group = index->offsets + count;
        count += _mm_popcnt_u64(bits);
        do
        {
            /* Entries past the last set bit are junk; the next block overwrites them. */
            #pragma GCC unroll 4
            for (int i = 0; i < OFFSETS_PER_GROUP; i++)
            {
                group[i] = (uint32_t)(block + _tzcnt_u64(bits));
                bits = _blsr_u64(bits);
            }
            group += OFFSETS_PER_GROUP;
        }
        while (UNLIKELY(bits));
    }
    index->count = count;
}

#endif
