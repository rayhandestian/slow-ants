/* Per-cell visit counts for a multi-colour ant.
 *
 *   visits RULE STEPS LOG2SIDE OUT
 *
 * Same stepping convention as ant.c. Writes int64 {w, h, x0, y0} followed by
 * h*w uint64 counts for the bounding box of visited cells (x0, y0 relative to
 * the origin). Exits non-zero if the ant comes within 2 cells of the grid edge.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: visits RULE STEPS LOG2SIDE OUT\n"); return 2; }
    const char *rule = argv[1];
    int n = (int)strlen(rule);
    uint64_t steps = strtoull(argv[2], NULL, 10);
    int lg = atoi(argv[3]);
    if (n < 2 || n > 15 || lg < 6 || lg > 13) { fprintf(stderr, "bad arguments\n"); return 2; }
    size_t S = (size_t)1 << lg, H = S / 2;
    uint8_t *g = calloc(S * S, 1);
    uint64_t *cnt = calloc(S * S, sizeof(uint64_t));
    if (!g || !cnt) { fprintf(stderr, "out of memory\n"); return 1; }
    int turn[16];
    for (int i = 0; i < n; i++) turn[i] = rule[i] == 'R' ? 1 : 3;
    int64_t delta[4] = {-(int64_t)S, 1, (int64_t)S, -1};
    size_t pos = H * S + H;
    int dir = 0;
    for (uint64_t t = 0; t < steps; t++) {
        size_t x = pos & (S - 1), y = pos >> lg;
        if (x < 2 || y < 2 || x > S - 3 || y > S - 3) { fprintf(stderr, "ant left the grid at step %llu\n", (unsigned long long)t); return 1; }
        int c = g[pos];
        dir = (dir + turn[c]) & 3;
        g[pos] = (uint8_t)(c + 1 == n ? 0 : c + 1);
        cnt[pos]++;
        pos += delta[dir];
    }
    long x0 = (long)S, x1 = -1, y0 = (long)S, y1 = -1;
    for (size_t y = 0; y < S; y++)
        for (size_t x = 0; x < S; x++)
            if (cnt[y * S + x]) {
                if ((long)x < x0) x0 = (long)x;
                if ((long)x > x1) x1 = (long)x;
                if ((long)y < y0) y0 = (long)y;
                if ((long)y > y1) y1 = (long)y;
            }
    if (x1 < 0) { x0 = x1 = y0 = y1 = (long)H; }
    FILE *f = fopen(argv[4], "wb");
    if (!f) { perror(argv[4]); return 1; }
    int64_t hdr[4] = {x1 - x0 + 1, y1 - y0 + 1, x0 - (long)H, y0 - (long)H};
    fwrite(hdr, sizeof hdr, 1, f);
    for (long y = y0; y <= y1; y++) fwrite(cnt + (size_t)y * S + x0, sizeof(uint64_t), (size_t)(x1 - x0 + 1), f);
    fclose(f);
    return 0;
}
