/* Like pilot/harness.c, but prints every repetition: retime in.txt out.txt reps */
#include <stdio.h>
#include <stdlib.h>
#include <windows.h>
size_t process(const char *in, size_t len, char *out, size_t cap);
int main(int c, char **v)
{
    SetPriorityClass(GetCurrentProcess(), HIGH_PRIORITY_CLASS); SetProcessAffinityMask(GetCurrentProcess(), 1 << 10);
    FILE *f = fopen(v[1], "rb"); fseek(f, 0, SEEK_END); size_t n = ftell(f); rewind(f);
    size_t pg = 4096, sz = (n + pg - 1) / pg * pg; DWORD old;
    char *m = VirtualAlloc(0, sz + pg, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE), *in = m + sz - n;
    fread(in, 1, n, f); fclose(f); VirtualProtect(m + sz, pg, PAGE_NOACCESS, &old);
    static char out[1 << 22]; size_t k = 0; LARGE_INTEGER a, b, q; QueryPerformanceFrequency(&q);
    for (int i = 0; i < atoi(v[3]); i++)
    {
        QueryPerformanceCounter(&a); k = process(in, n, out, sizeof out); QueryPerformanceCounter(&b);
        printf("%.4f\n", (double)(b.QuadPart - a.QuadPart) / q.QuadPart * 1e3);
    }
    f = fopen(v[2], "wb"); fwrite(out, 1, k, f); fclose(f);
    return 0;
}
