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

static void fill_image(double *src, int width, int height)
{
    for (int y = 0; y < height; y++) {
        for (int x = 0; x < width; x++) {
            src[y * width + x] = (double)((x * 17 + y * 31 + (x * y) % 97) % 255);
        }
    }
}

static void box_blur_kernel(const double *src, double *dst, int width, int height, int radius)
{
    int side = radius * 2 + 1;
    double scale = 1.0 / (double)(side * side);
    for (int y = radius; y < height - radius; y++) {
        for (int x = radius; x < width - radius; x++) {
            double total = 0.0;
            for (int dy = -radius; dy <= radius; dy++) {
                for (int dx = -radius; dx <= radius; dx++) {
                    total += src[(y + dy) * width + (x + dx)];
                }
            }
            dst[y * width + x] = total * scale;
        }
    }
}

static double checksum_image(const double *image, int width, int height)
{
    double sum = 0.0;
    for (int i = 0; i < width * height; i++) {
        sum += image[i] * 0.0001;
    }
    return sum;
}

int main(int argc, char **argv)
{
    int width = argc > 1 ? atoi(argv[1]) : 1200;
    int height = argc > 2 ? atoi(argv[2]) : 900;
    int radius = argc > 3 ? atoi(argv[3]) : 4;
    size_t cells = (size_t)width * (size_t)height;
    double *src = (double *)calloc(cells, sizeof(double));
    double *dst = (double *)calloc(cells, sizeof(double));
    if (!src || !dst) {
        free(src);
        free(dst);
        return 2;
    }
    fill_image(src, width, height);
    double start = now_seconds();
    box_blur_kernel(src, dst, width, height, radius);
    double elapsed = now_seconds() - start;
    printf("SCENARIO=box_blur\n");
    printf("PIXELS=%d\n", width * height);
    printf("TIME_SECONDS=%.6f\n", elapsed);
    printf("CHECKSUM=%.12e\n", checksum_image(dst, width, height));
    free(src);
    free(dst);
    return 0;
}
