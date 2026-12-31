/* count_exact: the count over mirror-symmetric states on a strip of depth D that is infinite in x, by the
   transfer matrix of the height model. No sampling. See count_exact.py (strip(), which this program repeats
   for larger D) and docs/attempt/count-report.md.

   compile:  gcc -O3 -march=native -o count_exact count_exact.c -lm
             (add -DREAL='long double' for 80-bit arithmetic, as a check of the rounding)

   usage:    count_exact D A B R|L|F [TOL [MAXIT]]

   D     depth of the strip: rows y = 0, -1, .., -D+1 of cells above the mirror line
   A B   a cell weighs A+B if its colour is even, A if odd and showing R, B if odd and showing L
         (A, B: the numbers of pairs of the rule that show R and L; only A/(A+B) matters)
   TOP   R or L: the letter of the frozen cells above the strip. R holds the heights of the L-corners of the
         top row of corners at 0 and leaves its R-corners free; L the reverse. F: no frozen cells, every
         corner of the top row free (the strands then simply end at the top). F is not an ant's world; it is a
         second way to cut the half-plane off, used to check the limit D -> infinity.
   TOL   stop the power iteration when the L1 change of the normalised vector is below TOL (default 1e-15)

   A column of corners holds the heights s_1 .. s_D in rows -1 .. -D (bit k-1 of the index is s_k); the
   corner on the mirror line is held at 0. The cell in column x and row -k has the corners
   UL = s_{k+1}, LL = s_k of the column to its left and UR = t_{k+1}, LR = t_k of the column to its right, and
   is "even" if x + k is even: its R-corners are then UL and LR, otherwise UR and LL.

   Output: one JSON object on stdout. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifndef REAL
#define REAL double
#endif
typedef REAL real;

static int D;
static real wE, wOR, wOL;
static int top_is_R;                 /* the frozen letter is R */
static int top_all_free;             /* TOP = F */

static real cellw(int even, int UL, int UR, int LL, int LR) {
    int dR, dL;
    if (even) { dR = UL ^ LR; dL = UR ^ LL; } else { dR = UR ^ LL; dL = UL ^ LR; }
    return dR ? (dL ? (real)0 : wOR) : (dL ? wOL : wE);
}

/* is the top corner (row -D) of a column of corners of parity p free? It is an R-corner if p - D is even. */
static int top_free(int p) {
    if (top_all_free) return 1;
    int is_R = ((p - D) % 2 + 2) % 2 == 0;
    return top_is_R ? is_R : !is_R;
}

/* Carry `in` over the column of cells of parity p. dir = +1: `in` lives on the corners to the left of the
   cells and `out` on those to the right; dir = -1: the reverse. m_in, m_out: the heights of the corner on the
   mirror line in the column of `in` and of `out`. q: the parity of the column of corners of `out`. work has
   2^(D+1) entries. */
static void step(const real *in, real *out, real *work, int p, int dir, int m_in, int m_out, int q) {
    size_t n = (size_t)1 << D;
    /* w(k; d, u, l, t): old corners l = row k, d = row k+1; new corners t = row k, u = row k+1 */
#define W(k, d, u, l, t) (dir > 0 ? cellw(((p + (k)) & 1) == 0, d, u, l, t) : cellw(((p + (k)) & 1) == 0, u, d, t, l))
    {   /* cell 0: bring in t_1; work index = t_1 + 2 * (index of in) */
        real w[2][2];
        for (int d = 0; d < 2; d++) for (int u = 0; u < 2; u++) w[d][u] = W(0, d, u, m_in, m_out);
        for (size_t i = 0; i < n; i++) {
            real v = in[i];
            int d = (int)(i & 1);
            work[2 * i] = w[d][0] * v;
            work[2 * i + 1] = w[d][1] * v;
        }
    }
    for (int k = 1; k < D; k++) {       /* bit k-1: t_k, bit k: s_k -> t_{k+1}, bit k+1: s_{k+1} */
        real M[2][2][2][2];
        for (int t = 0; t < 2; t++) for (int d = 0; d < 2; d++) for (int u = 0; u < 2; u++) for (int l = 0; l < 2; l++)
            M[t][d][u][l] = W(k, d, u, l, t);
        size_t nhi = (size_t)1 << (D - k), nlo = (size_t)1 << (k - 1), bit = (size_t)1 << k;
        for (size_t hi = 0; hi < nhi; hi++) {
            int d = (int)(hi & 1);
            for (int t = 0; t < 2; t++) {
                real m00 = M[t][d][0][0], m01 = M[t][d][0][1], m10 = M[t][d][1][0], m11 = M[t][d][1][1];
                real *a = work + ((hi << (k + 1)) | ((size_t)t << (k - 1)));
                real *b = a + bit;
                for (size_t j = 0; j < nlo; j++) {
                    real a0 = a[j], a1 = b[j];
                    a[j] = m00 * a0 + m01 * a1;
                    b[j] = m10 * a0 + m11 * a1;
                }
            }
        }
    }
#undef W
    for (size_t i = 0; i < n; i++) out[i] = work[i] + work[i + n];      /* sum over the old top corner */
    if (!top_free(q)) memset(out + n / 2, 0, (n / 2) * sizeof(real));   /* the new top corner is held at 0 */
}

static long double total(const real *v) {
    size_t n = (size_t)1 << D;
    long double s = 0;
    for (size_t i = 0; i < n; i++) s += v[i];
    return s;
}

static long double dot(const real *a, const real *b) {
    size_t n = (size_t)1 << D;
    long double s = 0;
    for (size_t i = 0; i < n; i++) s += (long double)a[i] * b[i];
    return s;
}

/* power iteration: vec lives on columns of parity `start`; one round carries it over two columns of cells */
static void power(real *vec, real *mid, real *nw, real *work, int start, int dir, double tol, int maxit,
                  double *lambda, int *iterations, double *residual) {
    size_t n = (size_t)1 << D;
    for (size_t i = 0; i < n; i++) vec[i] = 1;
    if (!top_free(start)) memset(vec + n / 2, 0, (n / 2) * sizeof(real));
    long double s = total(vec);
    for (size_t i = 0; i < n; i++) vec[i] = (real)(vec[i] / s);
    int it = 0;
    double res = 1;
    long double lam = 0;
    /* to the right from column 0: cells 1 then cells 2; to the left from column 1: cells 1 then cells 0 */
    int first = 1, second = 0;
    while (it < maxit) {
        it++;
        step(vec, mid, work, first, dir, 0, 0, 1 - start);
        step(mid, nw, work, second, dir, 0, 0, start);
        lam = total(nw);
        long double diff = 0;
        for (size_t i = 0; i < n; i++) {
            real x = (real)(nw[i] / lam);
            diff += fabsl((long double)x - vec[i]);
            vec[i] = x;
        }
        res = (double)diff;
        if (res < tol) break;
    }
    *lambda = (double)lam;
    *iterations = it;
    *residual = res;
}

int main(int argc, char **argv) {
    if (argc < 5 || argc > 7) { fprintf(stderr, "usage: count_exact D A B R|L|F [TOL [MAXIT]]\n"); return 2; }
    D = atoi(argv[1]);
    double A = atof(argv[2]), B = atof(argv[3]);
    double tol = argc > 5 ? atof(argv[5]) : 1e-15;
    int maxit = argc > 6 ? atoi(argv[6]) : 100000;
    if (D < 1 || D > 30 || A <= 0 || B <= 0 || (strcmp(argv[4], "R") && strcmp(argv[4], "L") && strcmp(argv[4], "F"))) { fprintf(stderr, "bad arguments\n"); return 2; }
    top_is_R = argv[4][0] == 'R';
    top_all_free = argv[4][0] == 'F';
    real rho = (real)A / ((real)A + (real)B);
    wE = 1; wOR = rho; wOL = 1 - rho;
    size_t n = (size_t)1 << D;
    clock_t t0 = clock();
    real *psi = malloc(n * sizeof(real)), *phi = malloc(n * sizeof(real)), *b1 = malloc(n * sizeof(real)),
         *b2 = malloc(n * sizeof(real)), *work = malloc(2 * n * sizeof(real));
    if (!psi || !phi || !b1 || !b2 || !work) { fprintf(stderr, "out of memory\n"); return 1; }

    double lam_r, lam_l, res_r, res_l;
    int it_r, it_l;
    power(psi, b1, b2, work, 0, +1, tol, maxit, &lam_r, &it_r, &res_r);     /* psi: left of a column of parity 0 */
    power(phi, b1, b2, work, 1, -1, tol, maxit, &lam_l, &it_l, &res_l);     /* phi: right of a column of parity 1 */

    long double V[2], P1[2];
    long double *rows = calloc((size_t)2 * (D + 1), sizeof(long double));
    for (int p = 0; p < 2; p++) {
        /* b1 = left vector, b2 = right vector on a column of corners of parity p */
        const real *L, *R;
        if (p == 0) { step(phi, b2, work, 1, -1, 0, 0, 0); L = psi; R = b2; }       /* phi_0 from phi_1 over cells 1 */
        else        { step(psi, b1, work, 1, +1, 0, 0, 1); L = b1; R = phi; }       /* psi_1 from psi_0 over cells 1 */
        long double z = 0, v = 0, one = 0;
        long double *row = rows + (size_t)p * (D + 1);
        int tf = top_free(p) && !top_all_free;          /* a frozen circle round a free top corner: one more side */
        for (size_t i = 0; i < n; i++) {
            long double w = (long double)L[i] * R[i];
            if (w == 0) continue;
            z += w;
            size_t diff = (i ^ (i << 1)) & (n - 1);         /* bit j: s_j differs from s_{j+1} (s_0 = 0) */
            int vv = D - 2 * __builtin_popcountll(diff);
            if (tf) vv += 1 - 2 * (int)((i >> (D - 1)) & 1);
            v += w * vv;
            one += w * (long double)(i & 1);
            for (int j = 0; j < D; j++) row[j] += ((diff >> j) & 1) ? -w : w;
            if (tf) row[D] += ((i >> (D - 1)) & 1) ? -w : w;
        }
        V[p] = v / z;
        P1[p] = one / z;
        for (int j = 0; j <= D; j++) row[j] /= z;
    }
    /* now b1 = psi_1 (left of a column of parity 1). Y: two more columns of cells, with height 1 at home */
    real *a = b2, *b = psi;                                                  /* psi itself is no longer needed */
    step(b1, a, work, 0, +1, 0, 0, 0);
    step(a, b, work, 1, +1, 0, 0, 1);
    long double den = dot(b, phi);
    step(b1, a, work, 0, +1, 0, 1, 0);
    step(a, b, work, 1, +1, 1, 0, 1);
    long double num = dot(b, phi);

    long double pR = P1[1], pL = P1[0], pY = num / den;
    long double r = rho;
    long double pX = r * (1 - pR - pL) + pR / r;
    long double EL = 4 * (V[0] + V[1]), EH = 1 + 2 * pX + pY;
    printf("{\"D\": %d, \"a\": %.17g, \"b\": %.17g, \"rho\": %.17g, \"top\": \"%s\", \"real_bits\": %d,\n", D, A, B, (double)rho, argv[4], (int)(8 * sizeof(real)));
    printf(" \"h\": %.17Lg, \"r\": %.17Lg, \"steps\": %.17Lg, \"home\": %.17Lg,\n", EH / EL, 1 / EL, EL, EH);
    printf(" \"h_digits\": \"%.21Lg\", \"r_digits\": \"%.21Lg\",\n", EH / EL, 1 / EL);
    printf(" \"pX\": %.17Lg, \"pY\": %.17Lg, \"pR\": %.17Lg, \"pL\": %.17Lg,\n", pX, pY, pR, pL);
    printf(" \"eigenvalue\": %.17g, \"eigenvalue_left\": %.17g, \"iterations\": [%d, %d], \"residual\": [%.3g, %.3g],\n", lam_r, lam_l, it_r, it_l, res_r, res_l);
    for (int p = 0; p < 2; p++) {
        printf(" \"chord_sides_by_row_%d\": [", p);
        for (int j = 0; j < D + (top_free(p) && !top_all_free); j++) printf("%s%.17Lg", j ? ", " : "", rows[(size_t)p * (D + 1) + j]);
        printf("],\n");
    }
    printf(" \"seconds\": %.2f}\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
}
