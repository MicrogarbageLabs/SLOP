#include <stdio.h>
#include <stdlib.h>
#include <windows.h>
size_t process(const char *in, size_t len, char *out, size_t cap);
/* harness in.txt out.txt reps : input ends at a guard page, so over-reads crash */
int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb"); fseek(f, 0, SEEK_END); size_t n = ftell(f); rewind(f);
    size_t pg = 4096, sz = (n + pg - 1) / pg * pg; DWORD old;
    char *m = VirtualAlloc(0, sz + pg, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    char *in = m + sz - n; if (n) fread(in, 1, n, f);
    fclose(f);
    VirtualProtect(m + sz, pg, PAGE_NOACCESS, &old);
    static char out[1 << 20]; size_t k = 0; double best = 1e9; LARGE_INTEGER a, b, q;
    QueryPerformanceFrequency(&q);
    for (int i = 0; i < atoi(v[3]); i++)
    {
        QueryPerformanceCounter(&a); k = process(in, n, out, sizeof out); QueryPerformanceCounter(&b);
        double t = (double)(b.QuadPart - a.QuadPart) / q.QuadPart; if (t < best) best = t;
    }
    f = fopen(v[2], "wb"); fwrite(out, 1, k, f); fclose(f);
    printf("%.3f ms  %.1f MB/s\n", best * 1e3, n / best / 1e6);
    return 0;
}
