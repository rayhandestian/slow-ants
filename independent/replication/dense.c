// dense.c -- deliberately simple second implementation: fixed dense grid,
// bounding box of visited cells tracked on every step. Aborts if the ant nears the edge.
// usage: dense RULE STEPS [checkpoint ...]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define G 4096
static unsigned char col[G][G];
static unsigned char seen[G][G];
int main(int argc, char **argv) {
    const char *w = argv[1]; int n = strlen(w);
    unsigned long long T = strtoull(argv[2], 0, 10), t;
    int x = G / 2, y = G / 2, dir = 0; // 0 up,1 right,2 down,3 left
    int minx = x, maxx = x, miny = y, maxy = y; // box of cells on which a step was executed
    int have = 0, ci = 3;
    for (t = 0; t <= T; t++) {
        if (ci < argc && t == strtoull(argv[ci], 0, 10)) {
            int a = minx, b = maxx, c = miny, d = maxy;
            if (!have) { a = b = x; c = d = y; }
            int a2 = a < x ? a : x, b2 = b > x ? b : x, c2 = c < y ? c : y, d2 = d > y ? d : y;
            printf("t=%llu ant=(%d,%d) stepped box=%dx%d incl_ant box=%dx%d\n", t, x - G / 2, y - G / 2,
                   b - a + 1, d - c + 1, b2 - a2 + 1, d2 - c2 + 1);
            ci++;
        }
        if (t == T) break;
        if (x < 2 || y < 2 || x > G - 3 || y > G - 3) { printf("edge reached at t=%llu\n", t); return 2; }
        int c = col[y][x];
        if (w[c] == 'R') dir = (dir + 1) % 4; else dir = (dir + 3) % 4;
        col[y][x] = (c + 1) % n;
        if (!seen[y][x]) { seen[y][x] = 1; }
        if (!have) { have = 1; minx = maxx = x; miny = maxy = y; }
        if (x < minx) minx = x; if (x > maxx) maxx = x;
        if (y < miny) miny = y; if (y > maxy) maxy = y;
        if (dir == 0) y++; else if (dir == 1) x++; else if (dir == 2) y--; else x--;
    }
    return 0;
}
