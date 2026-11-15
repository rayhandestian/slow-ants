// ant.c -- generalised Langton's ant on an unbounded (sparse, chunked) grid.
//
// Rule w over {L,R}, n=len(w). Grid all colour 0. Ant at origin facing up.
// Step: c = colour here; turn clockwise if w[c]=='R' else anticlockwise;
//       colour := (c+1) mod n; move forward.
// s_t = (c read at step t, heading after the turn at step t).
//
// Heading: 0=up(0,+1) 1=right(+1,0) 2=down(0,-1) 3=left(-1,0); clockwise = +1.
//
// Cell byte: low 4 bits colour, bit 7 = "has been stepped on at least once".
// Trace byte: low 4 bits colour read, bits 4-5 heading after turn,
//             bit 7 = this step landed on a never-before-visited cell.
//
// usage: ant RULE STEPS [-w log2ring] [-p P] [-c t1,t2,...] [-s] [-a] [-m maxMB] [-q]
//   -w k   trace ring buffer of 2^k entries (default: enough for whole run, max 2^27)
//   -p P   online check: track last t with s_t != s_{t-P}
//   -c ..  checkpoints at which to print the bounding box of visited cells
//   -s     print summary line (same format as ref.py), needs whole trace hash
//   -a     analyse the trace tail for a highway (reverse KMP)
//   -m MB  cap on grid memory (default 3000 MB); run stops early if exceeded
//   -n K   minimum number of full periods required in the periodic tail (default 50)
//   -q     quiet / machine readable one-line output for -a

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define CB 6
#define CS (1 << CB)
#define CM (CS - 1)
#define CHUNK_BYTES (CS * CS)

typedef struct { uint64_t key; uint8_t *data; } Slot;

static Slot *tab;
static uint64_t tabsize, tabmask, nchunks, maxchunks;

static inline uint64_t mkkey(int32_t cx, int32_t cy) {
    return ((uint64_t)(uint32_t)cx << 32) | (uint64_t)(uint32_t)cy;
}
static inline uint64_t hash64(uint64_t k) {
    k ^= k >> 33; k *= 0xff51afd7ed558ccdULL; k ^= k >> 33; k *= 0xc4ceb9fe1a85ec53ULL; k ^= k >> 33;
    return k;
}
static void tab_grow(void) {
    Slot *old = tab; uint64_t oldsize = tabsize;
    tabsize = tabsize ? tabsize * 2 : 1024; tabmask = tabsize - 1;
    tab = calloc(tabsize, sizeof(Slot));
    if (!tab) { fprintf(stderr, "oom table\n"); exit(1); }
    for (uint64_t i = 0; i < oldsize; i++) if (old[i].data) {
        uint64_t h = hash64(old[i].key) & tabmask;
        while (tab[h].data) h = (h + 1) & tabmask;
        tab[h] = old[i];
    }
    free(old);
}
// returns NULL if memory cap exceeded
static uint8_t *getchunk(int32_t cx, int32_t cy) {
    uint64_t key = mkkey(cx, cy);
    uint64_t h = hash64(key) & tabmask;
    while (tab[h].data) {
        if (tab[h].key == key) return tab[h].data;
        h = (h + 1) & tabmask;
    }
    if (nchunks >= maxchunks) return NULL;
    if ((nchunks + 1) * 2 > tabsize) {
        tab_grow();
        h = hash64(key) & tabmask;
        while (tab[h].data) h = (h + 1) & tabmask;
    }
    uint8_t *d = calloc(CHUNK_BYTES, 1);
    if (!d) { fprintf(stderr, "oom chunk\n"); exit(1); }
    tab[h].key = key; tab[h].data = d; nchunks++;
    return d;
}

static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {1, 0, -1, 0};

static void bbox_visited(int64_t *minx, int64_t *maxx, int64_t *miny, int64_t *maxy, uint64_t *nvis,
                         uint64_t *nonzero, uint64_t *gridsum) {
    int64_t mnx = INT64_MAX, mxx = INT64_MIN, mny = INT64_MAX, mxy = INT64_MIN;
    uint64_t nv = 0, nz = 0, gs = 0;
    for (uint64_t i = 0; i < tabsize; i++) if (tab[i].data) {
        int32_t cx = (int32_t)(uint32_t)(tab[i].key >> 32), cy = (int32_t)(uint32_t)(tab[i].key & 0xffffffffu);
        uint8_t *d = tab[i].data;
        for (int ly = 0; ly < CS; ly++) for (int lx = 0; lx < CS; lx++) {
            uint8_t v = d[(ly << CB) | lx];
            if (v & 0x80) {
                int64_t px = (int64_t)cx * CS + lx, py = (int64_t)cy * CS + ly;
                nv++;
                if (px < mnx) mnx = px; if (px > mxx) mxx = px;
                if (py < mny) mny = py; if (py > mxy) mxy = py;
                uint8_t c = v & 0x0f;
                if (c) { nz++; gs += (uint64_t)c * (uint64_t)(px * 1000003LL + py * 998244353LL + 12345LL); }
            }
        }
    }
    *minx = mnx; *maxx = mxx; *miny = mny; *maxy = mxy; *nvis = nv; *nonzero = nz; *gridsum = gs;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: ant RULE STEPS [opts]\n"); return 1; }
    const char *rule = argv[1];
    int n = (int)strlen(rule);
    if (n < 1 || n > 16) { fprintf(stderr, "rule length must be 1..16\n"); return 1; }
    uint64_t T = strtoull(argv[2], NULL, 10);
    int ringlog = -1; uint64_t P = 0; int do_summary = 0, do_analyse = 0, quiet = 0;
    uint64_t maxmb = 3000; uint64_t minper = 50;
    uint64_t cps[64]; int ncp = 0;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-w")) ringlog = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-p")) P = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "-s")) do_summary = 1;
        else if (!strcmp(argv[i], "-a")) do_analyse = 1;
        else if (!strcmp(argv[i], "-q")) quiet = 1;
        else if (!strcmp(argv[i], "-m")) maxmb = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "-n")) minper = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "-c")) {
            char *s = argv[++i];
            while (*s && ncp < 64) { cps[ncp++] = strtoull(s, &s, 10); if (*s == ',') s++; }
        } else { fprintf(stderr, "bad option %s\n", argv[i]); return 1; }
    }
    maxchunks = maxmb * 1024 * 1024 / CHUNK_BYTES;
    uint8_t turn[16], nxt[16];
    for (int c = 0; c < n; c++) {
        if (rule[c] == 'R') turn[c] = 1; else if (rule[c] == 'L') turn[c] = 3;
        else { fprintf(stderr, "bad rule char\n"); return 1; }
        nxt[c] = (uint8_t)(((c + 1) % n) | 0x80);
    }
    // trace ring
    if (ringlog < 0) { ringlog = 10; while (((uint64_t)1 << ringlog) < T && ringlog < 27) ringlog++; }
    uint64_t W = (uint64_t)1 << ringlog, wmask = W - 1;
    uint8_t *trace = malloc(W);
    if (!trace) { fprintf(stderr, "oom trace\n"); return 1; }
    uint8_t *pring = NULL; uint64_t pidx = 0; int64_t lastmis = -1;
    if (P) { pring = malloc(P); if (!pring) { fprintf(stderr, "oom pring\n"); return 1; } }

    tab_grow();
    int64_t x = 0, y = 0; unsigned d = 0;
    uint64_t t = 0;
    uint64_t thash = 1469598103934665603ULL;
    // 4-entry chunk cache
    int32_t ccx[4], ccy[4]; uint8_t *cptr[4];
    for (int i = 0; i < 4; i++) { ccx[i] = INT32_MIN; ccy[i] = INT32_MIN; cptr[i] = NULL; }
    int truncated = 0;
    int icp = 0;
    while (t < T && !truncated) {
        uint64_t tend = T;
        if (icp < ncp && cps[icp] < tend) tend = cps[icp];
        while (t < tend) {
            int32_t cx = (int32_t)(x >> CB), cy = (int32_t)(y >> CB);
            unsigned ci = ((cx & 1) << 1) | (cy & 1);
            if (__builtin_expect(ccx[ci] != cx || ccy[ci] != cy, 0)) {
                uint8_t *p = getchunk(cx, cy);
                if (!p) { truncated = 1; break; }
                ccx[ci] = cx; ccy[ci] = cy; cptr[ci] = p;
            }
            uint8_t *cell = cptr[ci] + (((y & CM) << CB) | (x & CM));
            uint8_t v = *cell;
            unsigned c = v & 0x0f;
            d = (d + turn[c]) & 3;
            *cell = nxt[c];
            uint8_t s = (uint8_t)(c | (d << 4));
            trace[t & wmask] = (uint8_t)(s | ((~v) & 0x80));
            if (do_summary) { thash ^= s; thash *= 1099511628211ULL; }
            if (P) {
                if (t >= P && pring[pidx] != s) lastmis = (int64_t)t;
                pring[pidx] = s; if (++pidx == P) pidx = 0;
            }
            x += DX[d]; y += DY[d];
            t++;
        }
        if (truncated) break;
        if (icp < ncp && t == cps[icp]) {
            int64_t a, b, c2, e; uint64_t nv, nz, gs;
            bbox_visited(&a, &b, &c2, &e, &nv, &nz, &gs);
            // convention A: cells on which a step has been executed
            // convention B: A plus the cell the ant is standing on now
            int64_t a2 = a < x ? a : x, b2 = b > x ? b : x, c3 = c2 < y ? c2 : y, e2 = e > y ? e : y;
            printf("CHECKPOINT rule=%s t=%llu ant=(%lld,%lld) stepped: x[%lld,%lld] y[%lld,%lld] box=%lldx%lld | incl_ant: box=%lldx%lld | nvis=%llu chunks=%llu\n",
                   rule, (unsigned long long)t, (long long)x, (long long)y,
                   (long long)a, (long long)b, (long long)c2, (long long)e,
                   (long long)(b - a + 1), (long long)(e - c2 + 1),
                   (long long)(b2 - a2 + 1), (long long)(e2 - c3 + 1),
                   (unsigned long long)nv, (unsigned long long)nchunks);
            fflush(stdout);
            icp++;
        }
    }
    uint64_t Tdone = t;
    if (truncated && !quiet) printf("TRUNCATED at t=%llu (grid memory cap)\n", (unsigned long long)Tdone);
    if (do_summary) {
        int64_t a, b, c2, e; uint64_t nv, nz, gs;
        bbox_visited(&a, &b, &c2, &e, &nv, &nz, &gs);
        printf("rule=%s steps=%llu pos=(%lld,%lld) dir=%u tracehash=%016llx nvis=%llu bbox_visited=[%lld,%lld]x[%lld,%lld] nonzero=%llu gridsum=%016llx\n",
               rule, (unsigned long long)Tdone, (long long)x, (long long)y, d, (unsigned long long)thash,
               (unsigned long long)nv, (long long)a, (long long)b, (long long)c2, (long long)e,
               (unsigned long long)nz, (unsigned long long)gs);
    }
    if (P) {
        // s_t == s_{t-P} for all t > lastmis  <=>  s_u == s_{u+P} for all u >= lastmis-P+1
        int64_t onset = lastmis < 0 ? 0 : lastmis - (int64_t)P + 1;
        // drift over the last P steps
        int64_t ddx = 0, ddy = 0; uint64_t fresh = 0;
        if (P > W) fprintf(stderr, "note: ring smaller than P, drift/fresh in ONLINE line are not meaningful\n");
        if (Tdone >= P) for (uint64_t u = Tdone - P; u < Tdone; u++) {
            uint8_t s = trace[u & wmask]; ddx += DX[(s >> 4) & 3]; ddy += DY[(s >> 4) & 3]; fresh += s >> 7;
        }
        printf("ONLINE rule=%s T=%llu P=%llu lastmismatch=%lld onset=%lld periods_after_onset=%.1f drift_lastP=(%lld,%lld) fresh_lastP=%llu\n",
               rule, (unsigned long long)Tdone, (unsigned long long)P, (long long)lastmis, (long long)onset,
               (double)((int64_t)Tdone - onset) / (double)P, (long long)ddx, (long long)ddy, (unsigned long long)fresh);
    }
    if (do_analyse) {
        uint64_t N = Tdone < W ? Tdone : W;
        // r[i] = s_{Tdone-1-i}, i=0..N-1 ; prefix function of r
        int32_t *pi = malloc(sizeof(int32_t) * (N ? N : 1));
        if (!pi) { fprintf(stderr, "oom pi\n"); return 1; }
#define RV(i) (trace[(Tdone - 1 - (uint64_t)(i)) & wmask] & 0x7f)
        if (N) pi[0] = 0;
        for (uint64_t i = 1; i < N; i++) {
            int32_t k = pi[i - 1];
            uint8_t ri = RV(i);
            while (k > 0 && RV(k) != ri) k = pi[k - 1];
            if (RV(k) == ri) k++;
            pi[i] = k;
        }
        // largest tail length k with at least 50 full periods
        uint64_t bestk = 0, bestp = 0;
        for (uint64_t k = N; k >= 1; k--) {
            uint64_t per = k - (uint64_t)pi[k - 1];
            if (per * minper <= k) { bestk = k; bestp = per; break; }
        }
        if (!bestk) {
            // for information: minimal period of whole window
            if (quiet) printf("RESULT rule=%s T=%llu highway=0%s\n", rule, (unsigned long long)Tdone, truncated ? " truncated=1" : "");
            else printf("ANALYSE rule=%s T=%llu window=%llu: no periodic tail with >=50 periods\n", rule, (unsigned long long)Tdone, (unsigned long long)N);
        } else {
            uint64_t onset = Tdone - bestk;
            int exact = !(bestk == N && N < Tdone);
            int64_t ddx = 0, ddy = 0; uint64_t fresh = 0;
            for (uint64_t u = Tdone - bestp; u < Tdone; u++) {
                uint8_t s = trace[u & wmask]; ddx += DX[(s >> 4) & 3]; ddy += DY[(s >> 4) & 3]; fresh += s >> 7;
            }
            // fresh cells per period over the periodic stretch held in the ring: min and max
            uint64_t nper = bestk / bestp, fmin = UINT64_MAX, fmax = 0, nfull = 0;
            for (uint64_t j = 0; j < nper; j++) {
                uint64_t f = 0, start = Tdone - (j + 1) * bestp;
                for (uint64_t u = start; u < start + bestp; u++) f += trace[u & wmask] >> 7;
                if (f < fmin) fmin = f; if (f > fmax) fmax = f;
                if (f == fresh) nfull++;
            }
            // --- brute-force verification, independent of the prefix function ---
            // (a) s_t == s_{t+p} for every t in [onset, Tdone-p)
            // (b) s_{onset-1} != s_{onset-1+p}   (when onset-1 is still held in the ring)
            // (c) no d < p is a period of the last 3p steps (so p is minimal)
            int va = 1, vb = -1, vc = 1;
            for (uint64_t u = onset; u + bestp < Tdone; u++)
                if ((trace[u & wmask] & 0x7f) != (trace[(u + bestp) & wmask] & 0x7f)) { va = 0; break; }
            if (exact && onset > 0)
                vb = (trace[(onset - 1) & wmask] & 0x7f) != (trace[(onset - 1 + bestp) & wmask] & 0x7f);
            {
                uint64_t L = 3 * bestp, base = Tdone - L;
                for (uint64_t dd = 1; dd < bestp && vc; dd++) {
                    int isper = 1;
                    for (uint64_t u = base; u + dd < Tdone; u++)
                        if ((trace[u & wmask] & 0x7f) != (trace[(u + dd) & wmask] & 0x7f)) { isper = 0; break; }
                    if (isper) vc = 0;
                }
            }
            printf("VERIFY rule=%s p=%llu onset=%llu: periodic_from_onset=%d mismatch_just_before_onset=%d no_smaller_period=%d\n",
                   rule, (unsigned long long)bestp, (unsigned long long)onset, va, vb, vc);
            int64_t adx = ddx < 0 ? -ddx : ddx, ady = ddy < 0 ? -ddy : ddy;
            if (quiet)
                printf("RESULT rule=%s T=%llu highway=%d period=%llu drift=(%lld,%lld) absdrift=(%lld,%lld) onset=%llu exact=%d periods=%llu fresh_per_period=%llu fresh_min=%llu fresh_max=%llu periods_with_same_fresh=%llu%s\n",
                       rule, (unsigned long long)Tdone, (ddx || ddy) ? 1 : 0, (unsigned long long)bestp,
                       (long long)ddx, (long long)ddy, (long long)(adx < ady ? adx : ady), (long long)(adx < ady ? ady : adx),
                       (unsigned long long)onset, exact, (unsigned long long)nper,
                       (unsigned long long)fresh, (unsigned long long)fmin, (unsigned long long)fmax, (unsigned long long)nfull,
                       truncated ? " truncated=1" : "");
            else
                printf("ANALYSE rule=%s T=%llu window=%llu: period=%llu drift=(%lld,%lld) onset%s%llu periods=%llu fresh/period: last=%llu min=%llu max=%llu (periods with same count as last: %llu)\n",
                       rule, (unsigned long long)Tdone, (unsigned long long)N, (unsigned long long)bestp,
                       (long long)ddx, (long long)ddy, exact ? "=" : "<=", (unsigned long long)onset,
                       (unsigned long long)nper, (unsigned long long)fresh, (unsigned long long)fmin,
                       (unsigned long long)fmax, (unsigned long long)nfull);
        }
        free(pi);
    }
    if (!quiet) printf("END rule=%s T=%llu ant=(%lld,%lld) dir=%u chunks=%llu (%.1f MB)\n", rule, (unsigned long long)Tdone,
           (long long)x, (long long)y, d, (unsigned long long)nchunks, nchunks * (double)CHUNK_BYTES / 1048576.0);
    return 0;
}
