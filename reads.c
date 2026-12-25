/* reads: what a generalised Langton's ant reads, and in which situation.

   usage: reads RULE CLASSES CHECKPOINTS SIDE open|wrap RADIUS SEED OUT

   RULE         letters over {L,R}; must start with R (the census convention), at most 15 letters
   CLASSES      one digit 0..3 per colour: the colour's class under the conserved parities
   CHECKPOINTS  comma-separated, increasing numbers of steps; counts so far are written at each
   SIDE         side of the board. open: the ant starts at the centre and the run fails (exit 3)
                if it comes within two cells of the edge. wrap: the board wraps around, SIDE is
                even, the ant starts at (0,0), and a return to the empty start ends the run.
   RADIUS       open only: per-cell counts are kept for cells within RADIUS of the start
   SEED         0: the ant. Otherwise the yardstick: before each read the cell's colour is redrawn
                uniformly among the colours of its class (splitmix64 seeded with SEED).
   OUT          counts at checkpoint i (from 0) are written to OUT.i as lines of text:
                  steps T / home H / period P
                  F1 dx dy d c k      k reads of colour c at the cell (dx,dy) from the start, arriving with heading d
                  F2 key d c k        the same by situation: key packs the classes of the eight neighbours, two bits
                                      each, in the order (-1,-1) (0,-1) (1,-1) (-1,0) (1,0) (-1,1) (0,1) (1,1)
                  F3 d c0 c1 c2 c3 k  the colours of the four cells around home, (0,0) (1,0) (1,1) (0,1) from the
                                      start, at a step on which the ant circles home (rules of at most 8 letters)

   Conventions as in ant.c: heading 0 = up (y-1), 1 = right, 2 = down, 3 = left; each step reads the
   colour c, turns by RULE[c] (R clockwise), recolours to c+1 mod n and moves one cell. Every count is
   taken before the turn, with the heading the ant arrived with. Home is the corner the ant circles
   first: the lower right corner of the starting cell. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t rng_state;
static inline uint64_t splitmix64(void) {
    uint64_t z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static int n, S, R, wrap, x0, y0, n4;
static uint64_t *F1, *F2, *F3;

static int dump(const char *out, int index, uint64_t steps, uint64_t home, uint64_t period) {
    char name[4096];
    snprintf(name, sizeof name, "%s.%d", out, index);
    FILE *f = fopen(name, "w");
    if (!f) { perror(name); return 1; }
    fprintf(f, "steps %llu\nhome %llu\n", (unsigned long long)steps, (unsigned long long)home);
    if (period) fprintf(f, "period %llu\n", (unsigned long long)period);
    if (F1) {
        int w = 2 * R + 1;
        for (int j = 0; j < w; j++) for (int i = 0; i < w; i++) for (int d = 0; d < 4; d++) for (int c = 0; c < n; c++) {
            uint64_t k = F1[(((size_t)j * w + i) * 4 + d) * n + c];
            if (k) fprintf(f, "F1 %d %d %d %d %llu\n", i - R, j - R, d, c, (unsigned long long)k);
        }
    }
    for (size_t key = 0; key < 65536; key++) for (int d = 0; d < 4; d++) for (int c = 0; c < n; c++) {
        uint64_t k = F2[((key << 2) | d) * n + c];
        if (k) fprintf(f, "F2 %zu %d %d %llu\n", key, d, c, (unsigned long long)k);
    }
    if (F3) {
        for (int d = 0; d < 4; d++) for (int j = 0; j < n4; j++) {
            uint64_t k = F3[(size_t)d * n4 + j];
            if (k) fprintf(f, "F3 %d %d %d %d %d %llu\n", d, j % n, j / n % n, j / (n * n) % n, j / (n * n * n), (unsigned long long)k);
        }
    }
    return fclose(f) != 0;
}

int main(int argc, char **argv) {
    if (argc != 9) { fprintf(stderr, "usage: reads RULE CLASSES CHECKPOINTS SIDE open|wrap RADIUS SEED OUT\n"); return 2; }
    const char *rule = argv[1], *classes = argv[2], *out = argv[8];
    n = (int)strlen(rule);
    if (n < 1 || n > 15 || rule[0] != 'R' || (int)strlen(classes) != n) { fprintf(stderr, "bad rule or classes\n"); return 2; }
    int turn[16], next[16], cls[16], members[4][16], size[4] = {0, 0, 0, 0};
    for (int c = 0; c < n; c++) {
        if (rule[c] != 'R' && rule[c] != 'L') { fprintf(stderr, "bad rule\n"); return 2; }
        if (classes[c] < '0' || classes[c] > '3') { fprintf(stderr, "bad classes\n"); return 2; }
        turn[c] = rule[c] == 'R' ? 1 : 3;
        next[c] = (c + 1) % n;
        cls[c] = classes[c] - '0';
        members[cls[c]][size[cls[c]]++] = c;
    }
    uint64_t checkpoints[64];
    int ncheck = 0;
    for (char *s = argv[3]; *s && ncheck < 64;) {
        checkpoints[ncheck++] = strtoull(s, &s, 10);
        if (*s == ',') s++;
    }
    for (int i = 1; i < ncheck; i++) if (checkpoints[i] <= checkpoints[i - 1]) { fprintf(stderr, "checkpoints must increase\n"); return 2; }
    S = atoi(argv[4]);
    wrap = strcmp(argv[5], "wrap") == 0;
    if (!wrap && strcmp(argv[5], "open") != 0) { fprintf(stderr, "mode must be open or wrap\n"); return 2; }
    R = atoi(argv[6]);
    uint64_t seed = strtoull(argv[7], NULL, 10);
    rng_state = seed;
    if (ncheck < 1 || S < 4 || S > 8192 || R < 0 || (wrap && S % 2)) { fprintf(stderr, "bad arguments\n"); return 2; }

    x0 = y0 = wrap ? 0 : S / 2;
    uint8_t *g = calloc((size_t)S * S, 1);
    int *inc = malloc(sizeof(int) * S), *dec = malloc(sizeof(int) * S), *same = malloc(sizeof(int) * S);
    size_t *row = malloc(sizeof(size_t) * S);
    for (int i = 0; i < S; i++) {
        inc[i] = wrap ? (i + 1) % S : (i + 1 < S ? i + 1 : i);
        dec[i] = wrap ? (i + S - 1) % S : (i > 0 ? i - 1 : i);
        same[i] = i;
        row[i] = (size_t)i * S;
    }
    const int *xt[4] = {same, inc, same, dec}, *yt[4] = {dec, same, inc, same};
    int hx[4] = {x0, inc[x0], inc[x0], x0}, hy[4] = {y0, y0, inc[y0], inc[y0]};
    size_t hp[4];
    for (int d = 0; d < 4; d++) hp[d] = row[hy[d]] + hx[d];

    n4 = n * n * n * n;
    F2 = calloc((size_t)65536 * 4 * n, sizeof(uint64_t));
    F1 = wrap ? NULL : calloc((size_t)(2 * R + 1) * (2 * R + 1) * 4 * n, sizeof(uint64_t));
    F3 = n <= 8 ? calloc((size_t)4 * n4, sizeof(uint64_t)) : NULL;
    if (!g || !F2 || (!wrap && !F1) || (n <= 8 && !F3)) { fprintf(stderr, "out of memory\n"); return 1; }

    int x = x0, y = y0, d = 0, w = 2 * R + 1;
    uint64_t t = 0, home = 0, nonzero = 0;
    for (int k = 0; k < ncheck; k++) {
        while (t < checkpoints[k]) {
            size_t rm = row[dec[y]], r0 = row[y], rp = row[inc[y]], p = r0 + x;
            int xm = dec[x], xp = inc[x];
            int c = g[p];
            if (seed) {
                int q = cls[c];
                if (size[q] > 1) { c = members[q][splitmix64() % (uint64_t)size[q]]; g[p] = (uint8_t)c; }
            }
            size_t key = (size_t)cls[g[rm + xm]] | (size_t)cls[g[rm + x]] << 2 | (size_t)cls[g[rm + xp]] << 4
                       | (size_t)cls[g[r0 + xm]] << 6 | (size_t)cls[g[r0 + xp]] << 8
                       | (size_t)cls[g[rp + xm]] << 10 | (size_t)cls[g[rp + x]] << 12 | (size_t)cls[g[rp + xp]] << 14;
            F2[((key << 2) | (size_t)d) * n + c]++;
            if (F1) {
                int dx = x - x0, dy = y - y0;
                if (dx >= -R && dx <= R && dy >= -R && dy <= R) F1[(((size_t)(dy + R) * w + (dx + R)) * 4 + d) * n + c]++;
            }
            if (x == hx[d] && y == hy[d]) {
                home++;
                if (F3) F3[(size_t)d * n4 + g[hp[0]] + n * (g[hp[1]] + n * (g[hp[2]] + n * g[hp[3]]))]++;
            }
            int c2 = next[c];
            nonzero += (uint64_t)(c == 0) - (uint64_t)(c2 == 0);
            g[p] = (uint8_t)c2;
            d = (d + turn[c]) & 3;
            x = xt[d][x];
            y = yt[d][y];
            t++;
            if (wrap) {
                if (!seed && nonzero == 0 && x == x0 && y == y0 && d == 0) return dump(out, k, t, home, t);
            } else if (x < 2 || y < 2 || x >= S - 2 || y >= S - 2) {
                fprintf(stderr, "the ant reached the edge of the board after %llu steps\n", (unsigned long long)t);
                return 3;
            }
        }
        if (dump(out, k, t, home, 0)) return 1;
    }
    return 0;
}
