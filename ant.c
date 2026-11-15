/* Multi-colour Langton's ant with highway detection.
 *
 *   ant RULE MAXSTEPS LOG2SIDE [DUMPPATH [MAXDIM]]
 *
 * Convention: heading 0=up, 1=right, 2=down, 3=left. Each step the ant reads
 * the colour c under it, turns by RULE[c] (R = clockwise), recolours the cell
 * to (c+1) mod n and moves one cell forward. Prints one JSON line.
 *
 * A highway is reported only when the (colour, heading) sequence has been
 * periodic, with non-zero drift per period, for a stretch during which the
 * ant pushed the all-time maximum radius from rb to at least 2*rb + 4*period.
 * Everything inside radius rb is old territory; beyond it the ant only meets
 * blank cells and its own recent trail, so the stretch is self-sustaining.
 */
#define _GNU_SOURCE
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define WLOG 23
#define W ((uint64_t)1 << WLOG)
#define WM (W - 1)
#define NT 64
#define VIS 0x80
#define WRAP 0x40 /* cell has been through all n colours at least once */
#define CHUNK 256
#define MARGIN 300

static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {-1, 0, 1, 0};

static int n, lg;
static size_t S, Hh, origin;
static uint8_t *g;
static int turn[16];
static uint8_t nxt[16];
static int64_t delta[4];

/* Hot-loop tables indexed by (heading << 8) | raw cell byte, so a step is
 * one grid load and one table load on the critical path. */
static int32_t t_delta[4 * 256];
static uint16_t t_head[4 * 256];
static uint8_t t_code[4 * 256];
static uint8_t t_next[256];

static void build_tables(void) {
    for (int v = 0; v < 256; v++) {
        int c = v & 0x0f;
        t_next[v] = c < n ? (uint8_t)(nxt[c] | (v & WRAP) | (c == n - 1 ? WRAP : 0)) : 0;
        for (int d = 0; d < 4; d++) {
            int nd = c < n ? (d + turn[c]) & 3 : d;
            t_delta[(d << 8) | v] = (int32_t)delta[nd];
            t_head[(d << 8) | v] = (uint16_t)(nd << 8);
            t_code[(d << 8) | v] = (uint8_t)((c << 2) | nd);
        }
    }
}

static double thr[NT];
static uint64_t tcross[NT];
static int ncross;

/* Re-run T steps from a blank grid and find where p-periodicity last broke. */
static uint64_t exact_onset(uint64_t T, uint64_t p) {
    free(g);
    g = calloc(S * S, 1);
    uint8_t *ring = malloc(p);
    size_t pos = origin;
    unsigned head = 0;
    uint64_t idx = 0, last_break = UINT64_MAX;
    for (uint64_t t = 0; t < T; t++) {
        uint8_t v = g[pos];
        unsigned k = head | v;
        g[pos] = t_next[v];
        uint8_t cur = t_code[k];
        if (t >= p && ring[idx] != cur) last_break = t;
        ring[idx] = cur;
        if (++idx == p) idx = 0;
        pos += t_delta[k];
        head = t_head[k];
    }
    free(ring);
    return last_break == UINT64_MAX ? 0 : last_break - p + 1;
}

/* Upper bound on the all-time maximum radius reached before `onset`. */
static double radius_before(uint64_t onset) {
    for (int k = 0; k < NT; k++)
        if (k >= ncross || tcross[k] >= onset + CHUNK) return thr[k];
    return thr[NT - 1];
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: ant RULE MAXSTEPS LOG2SIDE [DUMPPATH [MAXDIM]]\n");
        return 2;
    }
    const char *rule = argv[1];
    n = (int)strlen(rule);
    if (n < 2 || n > 15) { fprintf(stderr, "rule length must be 2..15\n"); return 2; }
    uint64_t maxsteps = strtoull(argv[2], NULL, 10);
    lg = atoi(argv[3]);
    if (lg < 10 || lg > 16) { fprintf(stderr, "LOG2SIDE must be 10..16\n"); return 2; }
    const char *dump = argc > 4 ? argv[4] : NULL;
    long maxdim = argc > 5 ? atol(argv[5]) : 2048;

    S = (size_t)1 << lg;
    Hh = S / 2;
    origin = Hh * S + Hh;
    g = calloc(S * S, 1);
    uint8_t *tail = malloc(W);
    if (!g || !tail) { fprintf(stderr, "out of memory\n"); return 1; }
    for (int i = 0; i < n; i++) {
        if (rule[i] != 'R' && rule[i] != 'L') { fprintf(stderr, "rule must be R/L\n"); return 2; }
        turn[i] = rule[i] == 'R' ? 1 : 3;
        nxt[i] = (uint8_t)(((i + 1) % n) | VIS);
    }
    delta[0] = -(int64_t)S; delta[1] = 1; delta[2] = (int64_t)S; delta[3] = -1;
    for (int k = 0; k < NT; k++) thr[k] = 16.0 * pow(2.0, k / 4.0);
    build_tables();

    /* ---- pass 1 ---- */
    size_t pos = origin;
    unsigned head = 0;
    uint64_t t = 0, nret = 0, lastret = 0;
    int rmax = 0, escaped = 0;
    const int redge = (int)Hh - MARGIN;
    int sx0 = (int)Hh, sx1 = (int)Hh, sy0 = (int)Hh, sy1 = (int)Hh;

    while (t < maxsteps) {
        uint64_t chunk = maxsteps - t < CHUNK ? maxsteps - t : CHUNK;
        for (uint64_t i = 0; i < chunk; i++) {
            uint8_t v = g[pos];
            unsigned k = head | v;
            g[pos] = t_next[v];
            tail[t & WM] = t_code[k];
            pos += t_delta[k];
            head = t_head[k];
            t++;
            if (pos == origin) { nret++; lastret = t; }
        }
        int x = (int)(pos & (S - 1)), y = (int)(pos >> lg);
        if (x < sx0) sx0 = x;
        if (x > sx1) sx1 = x;
        if (y < sy0) sy0 = y;
        if (y > sy1) sy1 = y;
        int ax = abs(x - (int)Hh), ay = abs(y - (int)Hh);
        int r = ax > ay ? ax : ay;
        if (r > rmax) {
            rmax = r;
            while (ncross < NT && r >= thr[ncross]) tcross[ncross++] = t;
        }
        if (r >= redge) { escaped = 1; break; }
    }
    const uint64_t T = t;
    const size_t endpos = pos;
    const int enddir = (int)(head >> 8);

    /* ---- periodicity of the tail ---- */
    int highway = 0, bdx = 0, bdy = 0;
    uint64_t bp = 0, bonset = 0, bstretch = 0;
    uint64_t L = T < W ? T : W;
    if (L >= 12) {
        uint8_t *a = malloc(L);
        uint32_t *z = malloc(L * sizeof(uint32_t));
        for (uint64_t i = 0; i < L; i++) a[i] = tail[(T - 1 - i) & WM];
        z[0] = (uint32_t)L;
        uint64_t l = 0, r = 0;
        for (uint64_t i = 1; i < L; i++) {
            uint64_t zi = 0;
            if (i < r) { zi = z[i - l]; if (zi > r - i) zi = r - i; }
            while (i + zi < L && a[zi] == a[i + zi]) zi++;
            z[i] = (uint32_t)zi;
            if (i + zi > r) { l = i; r = i + zi; }
        }
        int ncand = 0;
        for (uint64_t p = 1; p * 6 <= L && ncand < 4000; p++) {
            if ((uint64_t)z[p] < 5 * p) continue;
            int dx = 0, dy = 0;
            for (uint64_t i = 0; i < p; i++) { int d = a[i] & 3; dx += DX[d]; dy += DY[d]; }
            ncand++;
            uint64_t stretch = (uint64_t)z[p] + p, onset;
            int saturated = stretch >= L && T > L;
            if (!saturated) onset = T - stretch;
            else { onset = exact_onset(T, p); stretch = T - onset; }
            int ok = rmax >= 2.0 * radius_before(onset) + 4.0 * (double)p;
            if (ok || stretch > bstretch) {
                bp = p; bonset = onset; bstretch = stretch; bdx = dx; bdy = dy;
            }
            if (ok) { highway = 1; break; }
            if (saturated) break;
        }
        free(a);
        free(z);
    }

    /* ---- statistics over the visited region ---- */
    long cx0 = sx0 - CHUNK, cx1 = sx1 + CHUNK, cy0 = sy0 - CHUNK, cy1 = sy1 + CHUNK;
    if (cx0 < 1) cx0 = 1;
    if (cy0 < 1) cy0 = 1;
    if (cx1 > (long)S - 1) cx1 = (long)S - 1;
    if (cy1 > (long)S - 1) cy1 = (long)S - 1;
    long bx0 = (long)S, bx1 = -1, by0 = (long)S, by1 = -1;
    uint64_t visited = 0, hist[16] = {0};
    int maxc = 0, wrapped = 0;
    const int m = n + 1;
    uint64_t *ctx = calloc((size_t)m * m * n, sizeof(uint64_t));
    for (long y = cy0; y <= cy1; y++) {
        const uint8_t *row = g + (size_t)y * S, *up = row - S;
        for (long x = cx0; x <= cx1; x++) {
            uint8_t v = row[x];
            if (!(v & VIS)) continue;
            int c = v & 0x0f;
            visited++;
            hist[c]++;
            if (c > maxc) maxc = c;
            if (v & WRAP) wrapped = 1;
            if (x < bx0) bx0 = x;
            if (x > bx1) bx1 = x;
            if (y < by0) by0 = y;
            if (y > by1) by1 = y;
            int lf = (row[x - 1] & VIS) ? (row[x - 1] & 0x0f) : n;
            int u = (up[x] & VIS) ? (up[x] & 0x0f) : n;
            ctx[((size_t)lf * m + u) * n + c]++;
        }
    }
    double h1 = 0, hc = 0;
    if (visited) {
        for (int c = 0; c < n; c++)
            if (hist[c]) { double q = (double)hist[c] / visited; h1 -= q * log2(q); }
        for (int k = 0; k < m * m; k++) {
            uint64_t tot = 0;
            for (int c = 0; c < n; c++) tot += ctx[(size_t)k * n + c];
            if (!tot) continue;
            for (int c = 0; c < n; c++) {
                uint64_t v = ctx[(size_t)k * n + c];
                if (v) hc -= (double)v * log2((double)v / tot);
            }
        }
        hc /= visited;
    } else { bx0 = bx1 = by0 = by1 = (long)Hh; }
    free(ctx);

    /* ---- optional dump ---- */
    long stride = 1, dw = 0, dh = 0;
    if (dump) {
        long w = bx1 - bx0 + 1, h = by1 - by0 + 1, big = w > h ? w : h;
        stride = (big + maxdim - 1) / maxdim;
        if (stride < 1) stride = 1;
        dw = (w + stride - 1) / stride;
        dh = (h + stride - 1) / stride;
        FILE *f = fopen(dump, "wb");
        if (!f) { perror(dump); return 1; }
        uint32_t hdr[4] = {(uint32_t)dw, (uint32_t)dh, (uint32_t)stride, (uint32_t)n};
        fwrite(hdr, sizeof hdr, 1, f);
        uint8_t *line = malloc((size_t)dw);
        for (long y = by0; y <= by1; y += stride) {
            const uint8_t *row = g + (size_t)y * S;
            long j = 0;
            for (long x = bx0; x <= bx1; x += stride, j++)
                line[j] = (row[x] & VIS) ? (uint8_t)(1 + (row[x] & 0x0f)) : 0;
            fwrite(line, 1, (size_t)dw, f);
        }
        free(line);
        fclose(f);
    }

    /* ---- report ---- */
    printf("{\"rule\":\"%s\",\"n\":%d,\"steps\":%llu,\"escaped\":%s", rule, n,
           (unsigned long long)T, escaped ? "true" : "false");
    printf(",\"x\":%ld,\"y\":%ld,\"dir\":%d,\"rmax\":%d",
           (long)(endpos & (S - 1)) - (long)Hh, (long)(endpos >> lg) - (long)Hh, enddir, rmax);
    printf(",\"visited\":%llu,\"nret\":%llu,\"lastret\":%llu",
           (unsigned long long)visited, (unsigned long long)nret, (unsigned long long)lastret);
    printf(",\"highway\":%s,\"period\":%llu,\"onset\":%llu,\"stretch\":%llu,\"dx\":%d,\"dy\":%d",
           highway ? "true" : "false", (unsigned long long)bp, (unsigned long long)bonset,
           (unsigned long long)bstretch, bdx, bdy);
    printf(",\"depth\":%d,\"wrapped\":%s", wrapped ? n : maxc, wrapped ? "true" : "false");
    printf(",\"bbox\":[%ld,%ld,%ld,%ld],\"h1\":%.6f,\"hc\":%.6f",
           bx0 - (long)Hh, by0 - (long)Hh, bx1 - (long)Hh, by1 - (long)Hh, h1, hc);
    printf(",\"tcross\":[");
    for (int k = 0; k < ncross; k++) printf("%s%llu", k ? "," : "", (unsigned long long)tcross[k]);
    printf("]");
    if (dump)
        printf(",\"dump\":{\"x0\":%ld,\"y0\":%ld,\"w\":%ld,\"h\":%ld,\"stride\":%ld}",
               bx0 - (long)Hh, by0 - (long)Hh, dw, dh, stride);
    printf("}\n");
    return 0;
}
