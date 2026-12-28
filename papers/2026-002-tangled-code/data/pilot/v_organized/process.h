/* process.h - public interface of the sensor log processor. */
#ifndef PROCESS_H
#define PROCESS_H

#include <stddef.h>

/* Reads `len` bytes of log text from `in`, writes the report to `out` and
   returns the report's length. `cap` must be large enough for the report
   (1 MiB always is). Keeps no state between calls. */
size_t process(const char *in, size_t len, char *out, size_t cap);

#endif
