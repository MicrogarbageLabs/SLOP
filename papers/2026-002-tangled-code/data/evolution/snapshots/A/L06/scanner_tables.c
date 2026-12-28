/* Construction of the lookup tables used by line_scanner.h. */
#include "line_scanner.h"

struct scanner_tables scanner_tables;

enum
{
    SHUFFLE_BYTES = 16,
    SHUFFLE_ZERO = 0x80     /* pshufb writes zero for this index */
};

/* Routes text[start .. start + digits) to the bytes ending at slot_end. */
static void route_digits(uint8_t *shuffle, int slot_end, int start, int digits)
{
    for (int i = 0; i < digits; i++)
        shuffle[slot_end - digits + i] = (uint8_t)(start + i);
}

/* The front lane is loaded from the start of the line: time, comma, sensor, comma. */
static void build_front_shuffle(int time_digits, int sensor_digits)
{
    int first_comma = time_digits;
    int second_comma = first_comma + 1 + sensor_digits;
    uint8_t shuffle[SHUFFLE_BYTES];
    memset(shuffle, SHUFFLE_ZERO, sizeof shuffle);
    route_digits(shuffle, TIME_SLOT_END, 0, time_digits);
    route_digits(shuffle, SENSOR_SLOT_END, first_comma + 1, sensor_digits);
    shuffle[TIME_COMMA_SLOT] = (uint8_t)first_comma;
    shuffle[SENSOR_COMMA_SLOT] = (uint8_t)second_comma;
    memcpy(&scanner_tables.front_shuffle[second_comma][first_comma], shuffle, sizeof shuffle);
}

/* The back lane is loaded from the type letter on: letter, comma, value, comma, check. */
static void build_back_shuffle(int negative, int value_digits)
{
    enum { LETTER_AT = 1 };     /* offset of the lane from the second comma */
    int value = TAIL_VALUE - LETTER_AT;
    int check_comma = value + negative + value_digits;
    uint8_t shuffle[SHUFFLE_BYTES];
    memset(shuffle, SHUFFLE_ZERO, sizeof shuffle);
    shuffle[KIND_SLOT] = 0;
    shuffle[KIND_COMMA_SLOT] = 1;
    shuffle[MINUS_SLOT] = (uint8_t)value;
    route_digits(shuffle, VALUE_SLOT_END, value + negative, value_digits);
    shuffle[CHECK_COMMA_SLOT] = (uint8_t)check_comma;
    shuffle[CHECK_SLOT_1] = (uint8_t)(check_comma + 1);
    shuffle[CHECK_SLOT_2] = (uint8_t)(check_comma + 2);

    int comma_letter_comma = 7;
    int tail_pattern = comma_letter_comma | negative << TAIL_VALUE
                     | 1 << (LETTER_AT + check_comma);
    memcpy(&scanner_tables.back_shuffle[tail_pattern], shuffle, sizeof shuffle);
}

__attribute__((constructor)) static void build_scanner_tables(void)
{
    /* Whatever is not set below gathers nothing, which marks the record as malformed. */
    memset(scanner_tables.front_shuffle, SHUFFLE_ZERO, sizeof scanner_tables.front_shuffle);
    memset(scanner_tables.back_shuffle, SHUFFLE_ZERO, sizeof scanner_tables.back_shuffle);

    for (int time_digits = 1; time_digits <= MAX_TIME_DIGITS; time_digits++)
        for (int sensor_digits = 1; sensor_digits <= MAX_SENSOR_DIGITS; sensor_digits++)
            build_front_shuffle(time_digits, sensor_digits);

    for (int negative = 0; negative <= 1; negative++)
        for (int value_digits = 1; value_digits <= MAX_VALUE_DIGITS; value_digits++)
            build_back_shuffle(negative, value_digits);

    memset(scanner_tables.prefix_mask, 0xff, TEXT_BYTES);
}
