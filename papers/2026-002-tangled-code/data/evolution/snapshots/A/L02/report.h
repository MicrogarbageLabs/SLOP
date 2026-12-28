/* Stage 5: write the final report. */
#ifndef REPORT_H
#define REPORT_H

#include "sensor_bank.h"

/* Writes the report to out, which must be large enough, and returns its length. */
size_t write_report(const struct sensor_bank *bank, char *out);

#endif
