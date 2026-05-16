#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif

static double now_seconds(void)
{
#ifdef _WIN32
    LARGE_INTEGER freq;
    LARGE_INTEGER tick;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&tick);
    return (double)tick.QuadPart / (double)freq.QuadPart;
#else
    struct timespec tick;
    clock_gettime(CLOCK_MONOTONIC, &tick);
    return (double)tick.tv_sec + (double)tick.tv_nsec * 1.0e-9;
#endif
}

static int idx(int i, int j, int n)
{
    return i * n + j;
}

static void initialize(double *grid, int n)
{
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            grid[idx(i, j, n)] = 0.0;
        }
    }
    for (int j = 0; j < n; j++) {
        grid[idx(0, j, n)] = 100.0;
    }
}

static double jacobi_sweep(const double *grid, double *next, int n)
{
    double max_delta = 0.0;
    for (int i = 1; i < n - 1; i++) {
        for (int j = 1; j < n - 1; j++) {
            double value = 0.25 * (
                grid[idx(i - 1, j, n)] +
                grid[idx(i + 1, j, n)] +
                grid[idx(i, j - 1, n)] +
                grid[idx(i, j + 1, n)]
            );
            double delta = fabs(value - grid[idx(i, j, n)]);
            if (delta > max_delta) {
                max_delta = delta;
            }
            next[idx(i, j, n)] = value;
        }
    }
    return max_delta;
}

static double checksum_grid(const double *grid, int n)
{
    double sum = 0.0;
    for (int i = 0; i < n * n; i++) {
        sum += grid[i] * 0.0001;
    }
    return sum;
}

int main(int argc, char **argv)
{
    int n = argc > 1 ? atoi(argv[1]) : 720;
    int steps = argc > 2 ? atoi(argv[2]) : 180;
    size_t cells = (size_t)n * (size_t)n;
    double *grid = (double *)calloc(cells, sizeof(double));
    double *next = (double *)calloc(cells, sizeof(double));
    if (!grid || !next) {
        free(grid);
        free(next);
        return 2;
    }
    initialize(grid, n);
    initialize(next, n);
    double start = now_seconds();
    double delta = 0.0;
    for (int step = 0; step < steps; step++) {
        delta = jacobi_sweep(grid, next, n);
        double *tmp = grid;
        grid = next;
        next = tmp;
    }
    double elapsed = now_seconds() - start;
    printf("SCENARIO=jacobi_heat\n");
    printf("CELLS=%d\n", n * n);
    printf("FINAL_DELTA=%.12e\n", delta);
    printf("TIME_SECONDS=%.6f\n", elapsed);
    printf("CHECKSUM=%.12e\n", checksum_grid(grid, n));
    free(grid);
    free(next);
    return 0;
}
