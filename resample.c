/* Per-cell visit counts for a "resampled" ant.
 *
 *   resample RULE STEPS LOG2SIDE OUT KEEP SEED
 *
 * The ordinary ant remembers each cell's colour c. This one remembers only which of the chosen
 * letters (KEEP: L, R or LR) has occurred an odd number of times among the first c letters of the
 * rule, and before each visit redraws c uniformly among the values that agree with that. A letter
 * can be kept only if it occurs an even number of times in the rule. Stepping, grid and output
 * format are those of visits.c. The random numbers are splitmix64 started from SEED.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t rng_state;
static inline uint64_t next_u64(void) {
    uint64_t z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "usage: resample RULE STEPS LOG2SIDE OUT KEEP SEED\n"); return 2; }
    const char *rule = argv[1];
    int n = (int)strlen(rule);
    uint64_t steps = strtoull(argv[2], NULL, 10);
    int lg = atoi(argv[3]);
    const char *keep = argv[5];
    rng_state = strtoull(argv[6], NULL, 10);
    if (n < 2 || n > 15 || lg < 6 || lg > 13) { fprintf(stderr, "bad arguments\n"); return 2; }
    int keepL = strchr(keep, 'L') != NULL, keepR = strchr(keep, 'R') != NULL;
    if (!*keep || strspn(keep, "LR") != strlen(keep)) { fprintf(stderr, "KEEP must be L, R or LR\n"); return 2; }
    int nL = 0, nR = 0;
    for (int i = 0; i < n; i++) {
        if (rule[i] == 'L') nL++; else if (rule[i] == 'R') nR++; else { fprintf(stderr, "bad rule\n"); return 2; }
    }
    if ((keepL && nL % 2) || (keepR && nR % 2)) { fprintf(stderr, "a kept letter occurs an odd number of times\n"); return 2; }

    /* class of each counter value, and the members of each class */
    int cls[16], members[4][16], size[4] = {0, 0, 0, 0}, turn[16];
    for (int c = 0, l = 0, r = 0; c < n; c++) {
        cls[c] = (keepL ? l : 0) | ((keepR ? r : 0) << 1);
        members[cls[c]][size[cls[c]]++] = c;
        turn[c] = rule[c] == 'R' ? 1 : 3;
        if (rule[c] == 'L') l ^= 1; else r ^= 1;
    }

    size_t S = (size_t)1 << lg, H = S / 2;
    uint8_t *g = calloc(S * S, 1);
    uint64_t *cnt = calloc(S * S, sizeof(uint64_t));
    if (!g || !cnt) { fprintf(stderr, "out of memory\n"); return 1; }
    int64_t delta[4] = {-(int64_t)S, 1, (int64_t)S, -1};
    size_t pos = H * S + H;
    int dir = 0;
    for (uint64_t t = 0; t < steps; t++) {
        size_t x = pos & (S - 1), y = pos >> lg;
        if (x < 2 || y < 2 || x > S - 3 || y > S - 3) { fprintf(stderr, "ant left the grid at step %llu\n", (unsigned long long)t); return 1; }
        int k = g[pos];
        int c = members[k][((next_u64() >> 32) * (uint64_t)size[k]) >> 32];
        dir = (dir + turn[c]) & 3;
        g[pos] = (uint8_t)cls[c + 1 == n ? 0 : c + 1];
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
