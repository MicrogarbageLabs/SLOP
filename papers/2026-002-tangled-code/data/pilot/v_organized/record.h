/* record.h - parsing one line of log text into a record. */
#ifndef RECORD_H
#define RECORD_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define MAX_SENSOR_ID 255

/* The order of the types is the order they appear in the report. */
typedef enum
{
    TYPE_TEMPERATURE,
    TYPE_PRESSURE,
    TYPE_HUMIDITY,
    TYPE_COUNT
} record_type;

typedef struct
{
    int32_t time;
    int32_t value;
    uint8_t sensor;
    record_type type;
} record;

typedef enum
{
    PARSE_OK,
    PARSE_BAD_FORMAT,
    PARSE_BAD_CHECK
} parse_result;

/* The letter used for a type in both the log and the report. */
char record_type_letter(record_type type);

/* Parses the line [line, end), which excludes the newline. `rec` is only
   meaningful when PARSE_OK is returned. */
parse_result record_parse(const char *line, const char *end, record *rec);

#endif
