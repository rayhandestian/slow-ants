/* mirror: an ant, with a running check of whether the board is its own mirror image.

   usage: mirror RULE CLASSES CHECKPOINTS SIDE RADIUS ant|plain|mirror|walled SEED OUT

   RULE, CLASSES, CHECKPOINTS, OUT as for reads.c. The board is open, of side SIDE, and the ant starts at
   its centre with heading up. The mirror line is the bottom side of the starting cell, so the cell
   (dx, dy) from the start is the mirror image of (dx, 1 - dy). A "return" is a step that begins with the
   ant in the starting cell with heading up; the first step is one. A run that comes within two cells of
   the edge stops and writes what it has (edge 1).

     ant     the rule as it is
     plain   before each read the cell's colour is redrawn uniformly within its class (the yardstick of reads.c)
     mirror  before a cell's first read since the last return, its colour is redrawn uniformly within its
             class and its mirror image is given the same colour
     walled  as mirror, but a cell that has never been read is left as it is (colour 0), as it is for the ant

   Lines written at each checkpoint:
     steps T / edge 1 / home H (steps on which the ant circles home) / returns R
     asymmetric A      returns at which some cell differs from its mirror image
     up_elsewhere U    steps entering the row of the start with heading up, not in the starting cell
     down D            steps entering the row below the start with heading down
     cells V           distinct cells read so far
     F1 dx dy d k      reads of the cell (dx, dy), arriving with heading d, within RADIUS of the start
     F2 h key d c k    reads of colour c by half (0: the start's row and above; 1: below), heading d and the
                       classes of the eight neighbours packed as in reads.c
     F3 d c0 c1 c2 c3 k  colours of the four cells around home on the steps that circle it (rules of at
                       most 12 letters) */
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

static int n, S, R, n4;
static uint64_t *F1, *F2, *F3;

static int dump(const char *out, int index, uint64_t steps, int edge, uint64_t home, uint64_t returns,
                uint64_t asymmetric, uint64_t up_elsewhere, uint64_t down, uint64_t cells) {
    char name[4096];
    snprintf(name, sizeof name, "%s.%d", out, index);
    FILE *f = fopen(name, "w");
    if (!f) { perror(name); return 1; }
    fprintf(f, "steps %llu\n", (unsigned long long)steps);
    if (edge) fprintf(f, "edge 1\n");
    fprintf(f, "home %llu\nreturns %llu\nasymmetric %llu\nup_elsewhere %llu\ndown %llu\ncells %llu\n", (unsigned long long)home,
            (unsigned long long)returns, (unsigned long long)asymmetric, (unsigned long long)up_elsewhere, (unsigned long long)down,
            (unsigned long long)cells);
    int w = 2 * R + 1;
    for (int j = 0; j < w; j++) for (int i = 0; i < w; i++) for (int d = 0; d < 4; d++) {
        uint64_t k = F1[((size_t)j * w + i) * 4 + d];
        if (k) fprintf(f, "F1 %d %d %d %llu\n", i - R, j - R, d, (unsigned long long)k);
    }
    for (int h = 0; h < 2; h++) for (size_t key = 0; key < 65536; key++) for (int d = 0; d < 4; d++) for (int c = 0; c < n; c++) {
        uint64_t k = F2[((((size_t)h << 16 | key) << 2) | d) * n + c];
        if (k) fprintf(f, "F2 %d %zu %d %d %llu\n", h, key, d, c, (unsigned long long)k);
    }
    if (F3) for (int d = 0; d < 4; d++) for (int j = 0; j < n4; j++) {
        uint64_t k = F3[(size_t)d * n4 + j];
        if (k) fprintf(f, "F3 %d %d %d %d %d %llu\n", d, j % n, j / n % n, j / (n * n) % n, j / (n * n * n), (unsigned long long)k);
    }
    return fclose(f) != 0;
}

int main(int argc, char **argv) {
    if (argc != 9) { fprintf(stderr, "usage: mirror RULE CLASSES CHECKPOINTS SIDE RADIUS ant|plain|mirror|walled SEED OUT\n"); return 2; }
    const char *rule = argv[1], *classes = argv[2], *out = argv[8];
    n = (int)strlen(rule);
    if (n < 1 || n > 15 || (int)strlen(classes) != n) { fprintf(stderr, "bad rule or classes\n"); return 2; }
    int turn[16], next[16], cls[16], members[4][16], size[4] = {0, 0, 0, 0};
    for (int c = 0; c < n; c++) {
        if ((rule[c] != 'R' && rule[c] != 'L') || classes[c] < '0' || classes[c] > '3') { fprintf(stderr, "bad rule or classes\n"); return 2; }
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
    R = atoi(argv[5]);
    int mode = !strcmp(argv[6], "ant") ? 0 : !strcmp(argv[6], "plain") ? 1 : !strcmp(argv[6], "mirror") ? 2 : !strcmp(argv[6], "walled") ? 3 : -1;
    rng_state = strtoull(argv[7], NULL, 10);
    if (ncheck < 1 || S < 8 || S > 8192 || R < 0 || mode < 0) { fprintf(stderr, "bad arguments\n"); return 2; }

    int x0 = S / 2, y0 = S / 2, w = 2 * R + 1;
    uint8_t *g = calloc((size_t)S * S, 1), *seen = calloc((size_t)S * S, 1);
    uint32_t *stamp = mode >= 2 ? calloc((size_t)S * S, sizeof(uint32_t)) : NULL;
    n4 = n * n * n * n;
    F1 = calloc((size_t)w * w * 4, sizeof(uint64_t));
    F2 = calloc((size_t)2 * 65536 * 4 * n, sizeof(uint64_t));
    F3 = n <= 12 ? calloc((size_t)4 * n4, sizeof(uint64_t)) : NULL;
    if (!g || !seen || !F1 || !F2 || (mode >= 2 && !stamp) || (n <= 12 && !F3)) { fprintf(stderr, "out of memory\n"); return 1; }
    const int dx[4] = {0, 1, 0, -1}, dy[4] = {-1, 0, 1, 0};
    const int hx[4] = {x0, x0 + 1, x0 + 1, x0}, hy[4] = {y0, y0, y0 + 1, y0 + 1};
    size_t hp[4];
    for (int d = 0; d < 4; d++) hp[d] = (size_t)hy[d] * S + hx[d];

    int x = x0, y = y0, d = 0, edge = 0;
    uint64_t t = 0, home = 0, returns = 0, asymmetric = 0, up_elsewhere = 0, down = 0, cells = 0;
    int64_t differing = 0;              /* pairs of mirror-image cells with different colours */
    uint32_t tour = 0;
    for (int k = 0; k < ncheck && !edge; k++) {
        while (t < checkpoints[k]) {
            size_t p = (size_t)y * S + x, m = (size_t)(2 * y0 + 1 - y) * S + x;
            if (x == x0 && y == y0 && d == 0) { returns++; tour++; asymmetric += differing != 0; }
            else if (y == y0 && d == 0) up_elsewhere++;
            if (y == y0 + 1 && d == 2) down++;
            int fresh = !seen[p];
            if (fresh) { seen[p] = 1; cells++; }
            int c = g[p];
            if (mode == 1) {
                int q = cls[c];
                if (size[q] > 1) {
                    differing -= g[p] != g[m];
                    c = members[q][splitmix64() % (uint64_t)size[q]];
                    g[p] = (uint8_t)c;
                    differing += g[p] != g[m];
                }
            } else if (mode >= 2 && stamp[p] != tour) {
                int q = cls[c];
                if (size[q] > 1 && !(mode == 3 && fresh)) {
                    differing -= g[p] != g[m];
                    c = members[q][splitmix64() % (uint64_t)size[q]];
                    g[p] = g[m] = (uint8_t)c;
                }
                stamp[p] = stamp[m] = tour;
            }
            size_t key = (size_t)cls[g[p - S - 1]] | (size_t)cls[g[p - S]] << 2 | (size_t)cls[g[p - S + 1]] << 4
                       | (size_t)cls[g[p - 1]] << 6 | (size_t)cls[g[p + 1]] << 8
                       | (size_t)cls[g[p + S - 1]] << 10 | (size_t)cls[g[p + S]] << 12 | (size_t)cls[g[p + S + 1]] << 14;
            F2[((((size_t)(y > y0) << 16 | key) << 2) | (size_t)d) * n + c]++;
            int ex = x - x0, ey = y - y0;
            if (ex >= -R && ex <= R && ey >= -R && ey <= R) F1[((size_t)(ey + R) * w + (ex + R)) * 4 + d]++;
            if (x == hx[d] && y == hy[d]) {
                home++;
                if (F3) F3[(size_t)d * n4 + g[hp[0]] + n * (g[hp[1]] + n * (g[hp[2]] + n * g[hp[3]]))]++;
            }
            differing -= g[p] != g[m];
            g[p] = (uint8_t)next[c];
            differing += g[p] != g[m];
            d = (d + turn[c]) & 3;
            x += dx[d];
            y += dy[d];
            t++;
            if (x < 2 || y < 2 || x >= S - 2 || y >= S - 2) { edge = 1; break; }
        }
        if (dump(out, k, t, edge, home, returns, asymmetric, up_elsewhere, down, cells)) return 1;
    }
    return 0;
}
