/* First-arrival times: the step count at which the ant first stands on each
 * new extreme row or column.
 *
 *   reach RULE STEPS LOG2SIDE
 *
 * Prints lines "U k t", "D k t", "L k t", "R k t": after t steps the ant is,
 * for the first time, k cells above / below / left / right of the origin row
 * or column. Same stepping convention as ant.c.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: reach RULE STEPS LOG2SIDE\n"); return 2; }
    const char *rule = argv[1];
    int n = (int)strlen(rule);
    uint64_t steps = strtoull(argv[2], NULL, 10);
    int lg = atoi(argv[3]);
    if (n < 2 || n > 250 || lg < 6 || lg > 13) { fprintf(stderr, "bad arguments\n"); return 2; }
    long S = 1L << lg, H = S / 2;
    uint8_t *g = calloc((size_t)S * S, 1);
    int turn[256];
    for (int i = 0; i < n; i++) turn[i] = rule[i] == 'R' ? 1 : 3;
    const int DX[4] = {0, 1, 0, -1}, DY[4] = {-1, 0, 1, 0};
    long x = H, y = H, up = 0, down = 0, left = 0, right = 0;
    int dir = 0;
    for (uint64_t t = 1; t <= steps; t++) {
        uint8_t *cell = g + y * S + x;
        int c = *cell;
        dir = (dir + turn[c]) & 3;
        *cell = (uint8_t)(c + 1 == n ? 0 : c + 1);
        x += DX[dir];
        y += DY[dir];
        if (dir & 1) {
            if (x - H > right) { right = x - H; printf("R %ld %llu\n", right, (unsigned long long)t); }
            else if (H - x > left) { left = H - x; printf("L %ld %llu\n", left, (unsigned long long)t); }
        } else {
            if (H - y > up) { up = H - y; printf("U %ld %llu\n", up, (unsigned long long)t); }
            else if (y - H > down) { down = y - H; printf("D %ld %llu\n", down, (unsigned long long)t); }
        }
        if (x < 2 || y < 2 || x > S - 3 || y > S - 3) { fprintf(stderr, "ant left the grid at step %llu\n", (unsigned long long)t); return 1; }
    }
    return 0;
}
