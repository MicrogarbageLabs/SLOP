/* report.h - formatting the final report. */
#ifndef REPORT_H
#define REPORT_H

#include <stddef.h>

#include "log_state.h"

/* Writes the report to `out` and returns its length. */
size_t report_write(const log_state *state, char *out, size_t cap);

#endif
