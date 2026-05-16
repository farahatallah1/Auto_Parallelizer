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

static int mandelbrot_escape(double cx, double cy, int max_iter)
{
    double zx = 0.0;
    double zy = 0.0;
    int iter = 0;
    while (zx * zx + zy * zy <= 4.0 && iter < max_iter) {
        double nx = zx * zx - zy * zy + cx;
        double ny = 2.0 * zx * zy + cy;
        zx = nx;
        zy = ny;
        iter++;
    }
    return iter;
}

static void render_mandelbrot(int *image, int width, int height, int max_iter)
{
    for (int y = 0; y < height; y++) {
        for (int x = 0; x < width; x++) {
            double cx = -2.2 + 3.2 * (double)x / (double)(width - 1);
            double cy = -1.35 + 2.7 * (double)y / (double)(height - 1);
            image[y * width + x] = mandelbrot_escape(cx, cy, max_iter);
        }
    }
}

static long long checksum_image(const int *image, int width, int height)
{
    long long sum = 0;
    for (int i = 0; i < width * height; i++) {
        sum += image[i];
    }
    return sum;
}

int main(int argc, char **argv)
{
    int width = argc > 1 ? atoi(argv[1]) : 900;
    int height = argc > 2 ? atoi(argv[2]) : 620;
    int max_iter = argc > 3 ? atoi(argv[3]) : 700;
    int *image = (int *)calloc((size_t)width * (size_t)height, sizeof(int));
    if (!image) {
        return 2;
    }
    double start = now_seconds();
    render_mandelbrot(image, width, height, max_iter);
    double elapsed = now_seconds() - start;
    printf("SCENARIO=mandelbrot\n");
    printf("PIXELS=%d\n", width * height);
    printf("TIME_SECONDS=%.6f\n", elapsed);
    printf("CHECKSUM=%lld\n", checksum_image(image, width, height));
    free(image);
    return 0;
}
