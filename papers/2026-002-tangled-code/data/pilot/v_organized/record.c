/* record.c - parsing of "time,sensor,type,value,check" lines. */
#include "record.h"

#define MAX_TIME_DIGITS   9
#define MAX_SENSOR_DIGITS 3
#define MAX_VALUE_DIGITS  6

static const char type_letters[TYPE_COUNT] =
{
    [TYPE_TEMPERATURE] = 'T',
    [TYPE_PRESSURE]    = 'P',
    [TYPE_HUMIDITY]    = 'H'
};

/* The unread part of a line. Each parse_* helper below consumes what it
   recognises and returns false if the text does not match. */
typedef struct
{
    const char *pos;
    const char *end;
} cursor;

static bool parse_char(cursor *cur, char expected)
{
    if (cur->pos == cur->end || *cur->pos != expected)
        return false;
    cur->pos++;
    return true;
}

/* Reads 1 to max_digits digits. A longer run of digits is left partly unread,
   so the caller's check for the following separator rejects it. */
static bool parse_number(cursor *cur, int max_digits, int32_t *number)
{
    int32_t total = 0;
    int digits = 0;

    while (digits < max_digits && cur->pos < cur->end
           && *cur->pos >= '0' && *cur->pos <= '9')
    {
        total = total * 10 + (*cur->pos - '0');
        cur->pos++;
        digits++;
    }
    *number = total;
    return digits > 0;
}

static bool parse_sensor(cursor *cur, uint8_t *sensor)
{
    int32_t id;

    if (!parse_number(cur, MAX_SENSOR_DIGITS, &id) || id > MAX_SENSOR_ID)
        return false;
    *sensor = (uint8_t)id;
    return true;
}

static bool parse_type(cursor *cur, record_type *type)
{
    for (int i = 0; i < TYPE_COUNT; i++)
    {
        if (parse_char(cur, type_letters[i]))
        {
            *type = (record_type)i;
            return true;
        }
    }
    return false;
}

static bool parse_value(cursor *cur, int32_t *value)
{
    bool negative = parse_char(cur, '-');

    if (!parse_number(cur, MAX_VALUE_DIGITS, value))
        return false;
    if (negative)
        *value = -*value;
    return true;
}

static bool parse_hex_digit(cursor *cur, uint8_t *digit)
{
    if (cur->pos == cur->end)
        return false;

    char c = *cur->pos;

    if (c >= '0' && c <= '9')
        *digit = (uint8_t)(c - '0');
    else if (c >= 'a' && c <= 'f')
        *digit = (uint8_t)(c - 'a' + 10);
    else
        return false;
    cur->pos++;
    return true;
}

static bool parse_check(cursor *cur, uint8_t *check)
{
    uint8_t high;
    uint8_t low;

    if (!parse_hex_digit(cur, &high) || !parse_hex_digit(cur, &low))
        return false;
    *check = (uint8_t)(high << 4 | low);
    return true;
}

static uint8_t xor_bytes(const char *start, const char *end)
{
    uint8_t sum = 0;

    for (const char *p = start; p < end; p++)
        sum ^= (uint8_t)*p;
    return sum;
}

char record_type_letter(record_type type)
{
    return type_letters[type];
}

parse_result record_parse(const char *line, const char *end, record *rec)
{
    cursor cur = { line, end };
    uint8_t expected_check;

    if (!parse_number(&cur, MAX_TIME_DIGITS, &rec->time)
        || !parse_char(&cur, ',')
        || !parse_sensor(&cur, &rec->sensor)
        || !parse_char(&cur, ',')
        || !parse_type(&cur, &rec->type)
        || !parse_char(&cur, ',')
        || !parse_value(&cur, &rec->value))
        return PARSE_BAD_FORMAT;

    /* The check covers everything before the last comma. */
    const char *checked_end = cur.pos;

    if (!parse_char(&cur, ',')
        || !parse_check(&cur, &expected_check)
        || cur.pos != cur.end)
        return PARSE_BAD_FORMAT;

    if (xor_bytes(line, checked_end) != expected_check)
        return PARSE_BAD_CHECK;
    return PARSE_OK;
}
