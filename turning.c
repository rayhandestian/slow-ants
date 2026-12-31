/* turning.c: an ant from the blank board, lap by lap, and the laws of docs/attempt.md.
 *
 * usage: turning RULE CHECKPOINTS SIDE DNUM DDEN
 *
 * A lap runs from one step that begins in the starting cell heading up to the next. At the first return at or
 * after each checkpoint (numbers of steps, comma separated, ascending) one line of JSON is printed:
 *   steps, laps; right, left: laps whose first downward crossing of the mirror line is right or left of home;
 *   bad_crossings: laps that did not cross the line downward exactly once;
 *   bad_turning: laps whose right turns minus left turns were not +4 (down on the right) or -4 (on the left);
 *   bad_pairs: laps number 2k+2 that came down through another side than lap 2k+1;
 *   pattern: returns at which [c(2,0) odd and left] + [c(3,0) odd] + [c(4,0) odd and right] was odd;
 *   bad_delta: returns at which 4 (right - left) * DDEN < DNUM * steps;
 *   cells: cells read so far; radius: the largest max(x-1, -x, -y) over reads in the rows y <= 0;
 *   right_turns; reads_by_colour; reads_by_distance: reads in the rows y <= 0 by max(x-1, -x, -y).
 * The mirror line is the bottom side of the starting row; y grows downward. The run stops if the ant comes
 * within two cells of the edge of the board, and the last line then has edge = 1 and counts the laps completed.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned long long ull;

static int n, S, turn[64];
static uint64_t steps, laps, right_laps, left_laps, bad_crossings, bad_turning, bad_pairs, pattern, bad_delta, cells, right_turns;
static uint64_t by_colour[64], *by_distance;
static int radius;

static void emit(uint64_t checkpoint, int edge) {
    printf("{\"checkpoint\": %llu, \"steps\": %llu, \"edge\": %d, \"laps\": %llu, \"right\": %llu, \"left\": %llu, "
           "\"bad_crossings\": %llu, \"bad_turning\": %llu, \"bad_pairs\": %llu, \"pattern\": %llu, \"bad_delta\": %llu, "
           "\"cells\": %llu, \"radius\": %d, \"right_turns\": %llu, \"reads_by_colour\": [",
           (ull)checkpoint, (ull)steps, edge, (ull)laps, (ull)right_laps, (ull)left_laps, (ull)bad_crossings, (ull)bad_turning,
           (ull)bad_pairs, (ull)pattern, (ull)bad_delta, (ull)cells, radius, (ull)right_turns);
    for (int c = 0; c < n; c++) printf("%llu%s", (ull)by_colour[c], c + 1 < n ? ", " : "");
    printf("], \"reads_by_distance\": [");
    for (int r = 0; r <= radius; r++) printf("%llu%s", (ull)by_distance[r], r < radius ? ", " : "");
    printf("]}\n");
    fflush(stdout);
}

int main(int argc, char **argv) {
    if (argc != 6) { fprintf(stderr, "usage: turning RULE CHECKPOINTS SIDE DNUM DDEN\n"); return 2; }
    const char *rule = argv[1];
    n = (int)strlen(rule);
    if (n < 1 || n > 62) { fprintf(stderr, "bad rule\n"); return 2; }
    int is_right[64];
    for (int i = 0; i < n; i++) {
        if (rule[i] != 'R' && rule[i] != 'L') { fprintf(stderr, "bad rule\n"); return 2; }
        is_right[i] = rule[i] == 'R'; turn[i] = is_right[i] ? 1 : 3;
    }
    uint64_t checkpoints[64]; int ncheck = 0;
    for (char *p = argv[2]; *p && ncheck < 64;) { checkpoints[ncheck++] = strtoull(p, &p, 10); if (*p == ',') p++; }
    S = atoi(argv[3]);
    long long dnum = atoll(argv[4]), dden = atoll(argv[5]);
    if (ncheck < 1 || S < 16 || S > 32768 || dden < 1) { fprintf(stderr, "bad arguments\n"); return 2; }
    unsigned char *g = calloc((size_t)S * S, 1), *seen = calloc((size_t)S * S, 1);
    by_distance = calloc((size_t)S, sizeof(uint64_t));
    if (!g || !seen || !by_distance) { fprintf(stderr, "no memory\n"); return 1; }
    const int hx = S / 2, hy = S / 2, dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 };
    int x = hx, y = hy, h = 0, ci = 0, first_down = 0;
    for (;;) {
        while (ci < ncheck && steps >= checkpoints[ci]) emit(checkpoints[ci++], 0);
        if (ci == ncheck) break;
        long long turning = 0; int crossings = 0, down = 0, edge = 0;
        do {
            size_t p = (size_t)y * S + x;
            int c = g[p];
            if (!seen[p]) { seen[p] = 1; cells++; }
            turning += is_right[c] ? 1 : -1; right_turns += (uint64_t)is_right[c]; by_colour[c]++;
            int rx = x - hx, ry = y - hy;
            if (ry <= 0) {
                int r = rx - 1; if (-rx > r) r = -rx; if (-ry > r) r = -ry;
                by_distance[r]++; if (r > radius) radius = r;
            }
            h = (h + turn[c]) & 3; g[p] = (unsigned char)(c + 1 == n ? 0 : c + 1);
            if (h == 2 && ry == 0) { crossings++; if (crossings == 1) down = rx; }
            x += dx[h]; y += dy[h]; steps++;
            if (x < 2 || y < 2 || x > S - 3 || y > S - 3) { edge = 1; break; }
        } while (!(x == hx && y == hy && h == 0));
        if (edge) { emit(checkpoints[ci], 1); break; }
        laps++;
        if (crossings != 1) bad_crossings++;
        if (turning != (down > 0 ? 4 : -4)) bad_turning++;
        if (down > 0) right_laps++; else left_laps++;
        if (laps & 1) first_down = down; else if (down != first_down) bad_pairs++;
        int c2 = g[(size_t)hy * S + hx + 2], c3 = g[(size_t)hy * S + hx + 3], c4 = g[(size_t)hy * S + hx + 4];
        if ((((c2 & 1) && !is_right[c2]) + (c3 & 1) + ((c4 & 1) && is_right[c4])) & 1) pattern++;
        if (4 * ((long long)right_laps - (long long)left_laps) * dden < dnum * (long long)steps) bad_delta++;
    }
    return 0;
}
