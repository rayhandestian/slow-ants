/* closed.c: the ant in a closed box with a frozen exterior. See closed.py and docs/attempt.md.
 *
 * usage: closed RULE X0 X1 Y0 census
 *        closed RULE X0 X1 Y0 orbit MAXLOOPS [START]
 *        closed RULE X0 X1 Y0 tally
 *
 * The box is the columns X0..X1 and rows Y0..0 with their mirror images in the rows 1..1-Y0 (y grows
 * downward). Cells outside never change and always turn like colour 0, which must be R. A state is a
 * mirror-symmetric colouring of the box with the ant in (0, 0) heading up; its number has the colour of the
 * k-th cell of the upper half (row by row from the top) as its k-th digit in base n, lowest first.
 *
 * census: every allowed state and the cycles of the loop map. For each cycle:
 *   [loops, steps, home_right, home_down, home_left, blank, first, agreeing, pattern].
 * orbit: the loop map from START until it comes back or MAXLOOPS loops have passed.
 * tally: one loop from every allowed state, added up by the number of right-turning cells in the upper half,
 *   as [states, steps, home_right, home_down, home_left]; for all allowed states, for those whose line labels
 *   all agree, and for those whose next state is such.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned long long ull;

static int n, turn[64], is_right[64];
static int X0, X1, Y0, W, NB, gw, gh;
static unsigned char *g;
static char *inside;
static int *half_idx, *mirror_idx;
static int P00, P10, P11, P01, d[4];
static uint64_t loop_steps, loop_right, loop_down, loop_left;

static int at(int x, int y) { return (y - Y0 + 2) * gw + (x - X0 + 2); }
static int colour(int x, int y) { return (x < X0 || x > X1 || y < Y0 || y > 1 - Y0) ? 0 : g[at(x, y)]; }

static void set_state(uint64_t s) {
    for (int k = 0; k < NB; k++) { int c = (int)(s % (uint64_t)n); s /= (uint64_t)n; g[half_idx[k]] = (unsigned char)c; g[mirror_idx[k]] = (unsigned char)c; }
}

static int get_state(uint64_t *out) {
    uint64_t s = 0; int sym = 1;
    for (int k = NB - 1; k >= 0; k--) { s = s * (uint64_t)n + g[half_idx[k]]; if (g[half_idx[k]] != g[mirror_idx[k]]) sym = 0; }
    *out = s; return sym;
}

/* the parity rule: round every corner of home's kind that touches the box an even number of box cells that
 * are odd and turn left; round every other corner whose four cells are in the box an even number that are
 * odd and turn right */
static int allowed(void) {
    for (int j = Y0 - 1; j <= 1 - Y0; j++) for (int i = X0 - 1; i <= X1; i++) {
        int cell[4] = { at(i, j), at(i + 1, j), at(i, j + 1), at(i + 1, j + 1) };
        int in = 0, odd_left = 0, odd_right = 0;
        for (int k = 0; k < 4; k++) if (inside[cell[k]]) {
            int c = g[cell[k]]; in++;
            if (c & 1) { if (is_right[c]) odd_right++; else odd_left++; }
        }
        if (((i + j) & 1) == 0) { if (odd_left & 1) return 0; }
        else if (in == 4 && (odd_right & 1)) return 0;
    }
    return 1;
}

/* do the labels of the strands through the sides of the mirror line all agree? */
static int agreeing(void) {
    int lo = (X0 & 1) ? X0 - 1 : X0, hi = (X1 & 1) ? X1 : X1 + 1;
    for (int i = lo; i < hi; i++) {
        int a = colour(i, 0), b = colour(i + 1, 0), want_right = i & 1;
        int da = (a & 1) && (is_right[a] == want_right), db = (b & 1) && (is_right[b] == want_right);
        if (da != db) return 0;
    }
    return 1;
}

static int pattern(void) {
    int c2 = colour(2, 0), c3 = colour(3, 0), c4 = colour(4, 0);
    return (((c2 & 1) && !is_right[c2]) + (c3 & 1) + ((c4 & 1) && is_right[c4])) & 1;
}

static void one_loop(void) {
    int pos = P00, h = 0; loop_steps = loop_right = loop_down = loop_left = 0;
    do {
        if (pos == P10 && h == 1) loop_right++;
        if (pos == P11 && h == 2) loop_down++;
        if (pos == P01 && h == 3) loop_left++;
        if (inside[pos]) { int c = g[pos]; h = (h + turn[c]) & 3; g[pos] = (unsigned char)(c + 1 == n ? 0 : c + 1); }
        else h = (h + turn[0]) & 3;
        loop_steps++;
        pos += d[h];
    } while (!(pos == P00 && h == 0));
}

typedef struct { uint64_t loops, steps, right, down, left, first, agreeing, pattern; int blank; } cycle;

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: closed RULE X0 X1 Y0 census | orbit MAXLOOPS [START] | tally\n"); return 2; }
    const char *rule = argv[1]; n = (int)strlen(rule);
    if (n < 2 || n > 62 || rule[0] != 'R') { fprintf(stderr, "the rule must start with R\n"); return 2; }
    for (int i = 0; i < n; i++) {
        if (rule[i] != 'R' && rule[i] != 'L') { fprintf(stderr, "bad rule\n"); return 2; }
        is_right[i] = rule[i] == 'R'; turn[i] = is_right[i] ? 1 : 3;
    }
    X0 = atoi(argv[2]); X1 = atoi(argv[3]); Y0 = atoi(argv[4]);
    if (X0 > 0 || X1 < 1 || Y0 > 0) { fprintf(stderr, "the box must hold the cells (0, 0) and (1, 0)\n"); return 2; }
    W = X1 - X0 + 1; NB = W * (1 - Y0); gw = W + 4; gh = 2 * (1 - Y0) + 4;
    g = calloc((size_t)gw * gh, 1); inside = calloc((size_t)gw * gh, 1);
    half_idx = malloc(sizeof(int) * (size_t)NB); mirror_idx = malloc(sizeof(int) * (size_t)NB);
    for (int y = Y0; y <= 0; y++) for (int x = X0; x <= X1; x++) {
        int k = (y - Y0) * W + (x - X0);
        half_idx[k] = at(x, y); mirror_idx[k] = at(x, 1 - y);
        inside[at(x, y)] = 1; inside[at(x, 1 - y)] = 1;
    }
    P00 = at(0, 0); P10 = at(1, 0); P11 = at(1, 1); P01 = at(0, 1);
    d[0] = -gw; d[1] = 1; d[2] = gw; d[3] = -1;
    double size = 1; for (int k = 0; k < NB; k++) size *= n;
    const char *mode = argv[5];

    if (!strcmp(mode, "orbit")) {
        if (size > 1.8e19) { fprintf(stderr, "the box is too large for the rule\n"); return 2; }
        uint64_t maxloops = argc > 6 ? strtoull(argv[6], 0, 10) : 1000000ULL;
        uint64_t start = argc > 7 ? strtoull(argv[7], 0, 10) : 0, s;
        set_state(start);
        if (!allowed()) { fprintf(stderr, "the start is not an allowed state\n"); return 1; }
        uint64_t loops = 0, steps = 0, right = 0, down = 0, left = 0; int closed = 0, asym = 0;
        while (loops < maxloops) {
            one_loop(); loops++; steps += loop_steps; right += loop_right; down += loop_down; left += loop_left;
            if (!get_state(&s)) asym++;
            if (s == start) { closed = 1; break; }
        }
        printf("{\"rule\": \"%s\", \"box\": [%d, %d, %d], \"start\": %llu, \"closed\": %s, \"asymmetric\": %d, \"loops\": %llu, "
               "\"steps\": %llu, \"home_right\": %llu, \"home_down\": %llu, \"home_left\": %llu}\n",
               rule, X0, X1, Y0, (ull)start, closed ? "true" : "false", asym, (ull)loops, (ull)steps, (ull)right, (ull)down, (ull)left);
        return 0;
    }
    if (size > 2e11) { fprintf(stderr, "too many colourings to go through\n"); return 2; }
    uint64_t total = 1; for (int k = 0; k < NB; k++) total *= (uint64_t)n;

    if (!strcmp(mode, "tally")) {
        uint64_t (*T)[3][5] = calloc((size_t)NB + 1, sizeof *T);
        for (uint64_t s0 = 0; s0 < total; s0++) {
            set_state(s0);
            if (!allowed()) continue;
            int k = 0; for (int i = 0; i < NB; i++) k += is_right[g[half_idx[i]]];
            int before = agreeing();
            one_loop();
            int which[3] = { 1, before, agreeing() };
            for (int t = 0; t < 3; t++) if (which[t]) {
                T[k][t][0]++; T[k][t][1] += loop_steps; T[k][t][2] += loop_right; T[k][t][3] += loop_down; T[k][t][4] += loop_left;
            }
        }
        const char *name[3] = { "all", "agreeing", "after" };
        printf("{\"box\": [%d, %d, %d]", X0, X1, Y0);
        for (int t = 0; t < 3; t++) {
            printf(", \"%s\": [", name[t]);
            for (int k = 0; k <= NB; k++) printf("[%llu, %llu, %llu, %llu, %llu]%s", (ull)T[k][t][0], (ull)T[k][t][1], (ull)T[k][t][2],
                                                 (ull)T[k][t][3], (ull)T[k][t][4], k < NB ? ", " : "");
            printf("]");
        }
        printf("}\n");
        return 0;
    }
    if (strcmp(mode, "census")) { fprintf(stderr, "unknown mode\n"); return 2; }
    unsigned char *seen = calloc((size_t)(total / 8 + 1), 1);
    size_t ncyc = 0, cap = 1024; cycle *cy = malloc(cap * sizeof(cycle));
    uint64_t nallowed = 0, nagree = 0, bad = 0;
    for (uint64_t s0 = 0; s0 < total; s0++) {
        if (seen[s0 >> 3] & (1 << (s0 & 7))) continue;
        set_state(s0);
        if (!allowed()) continue;
        cycle z; memset(&z, 0, sizeof z); z.first = s0;
        uint64_t s = s0;
        do {
            if (seen[s >> 3] & (1 << (s & 7))) { bad++; break; }
            seen[s >> 3] |= (unsigned char)(1 << (s & 7));
            if (s == 0) z.blank = 1;
            z.agreeing += (uint64_t)agreeing(); z.pattern += (uint64_t)pattern();
            one_loop(); z.loops++; z.steps += loop_steps; z.right += loop_right; z.down += loop_down; z.left += loop_left;
            if (!get_state(&s)) { bad++; break; }
        } while (s != s0);
        nallowed += z.loops; nagree += z.agreeing;
        if (ncyc == cap) { cap *= 2; cy = realloc(cy, cap * sizeof(cycle)); }
        cy[ncyc++] = z;
    }
    printf("{\"rule\": \"%s\", \"box\": [%d, %d, %d], \"colourings\": %llu, \"allowed\": %llu, \"agreeing\": %llu, \"bad\": %llu, \"cycles\": [\n",
           rule, X0, X1, Y0, (ull)total, (ull)nallowed, (ull)nagree, (ull)bad);
    for (size_t i = 0; i < ncyc; i++)
        printf("[%llu, %llu, %llu, %llu, %llu, %d, %llu, %llu, %llu]%s\n", (ull)cy[i].loops, (ull)cy[i].steps, (ull)cy[i].right,
               (ull)cy[i].down, (ull)cy[i].left, cy[i].blank, (ull)cy[i].first, (ull)cy[i].agreeing, (ull)cy[i].pattern, i + 1 < ncyc ? "," : "");
    printf("]}\n");
    return 0;
}
