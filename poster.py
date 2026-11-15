"""Compose the gallery poster."""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from look import final, load
from render import PALETTES, grid, hex_to_lin, lin_to_srgb8, lut

LM = "/usr/share/texmf/fonts/opentype/public/lm/"


def F(name, px):
    return ImageFont.truetype(LM + name + ".otf", px)


def rgb8(hexcol):
    return tuple(int(v) for v in lin_to_srgb8(hex_to_lin(hexcol)))


def fit(arr, table, w, h, pad=0, crisp=False, emphasis=1.0):
    """Render a colour-index array into a w x h tile on the palette's ground colour."""
    table = table.astype(np.float32)
    ah, aw = arr.shape
    iw, ih = w - 2 * pad, h - 2 * pad
    ground = tuple(int(v) for v in lin_to_srgb8(table[0]))
    tile = Image.new("RGB", (w, h), ground)
    if crisp and aw <= iw and ah <= ih:
        k = max(1, min(iw // aw, ih // ah))
        img = Image.fromarray(lin_to_srgb8(table[arr])).resize((aw * k, ah * k), Image.NEAREST)
    else:
        k = max(1, int(math.ceil(max(aw / iw, ah / ih) / 2)))
        H, W = -(-ah // k) * k, -(-aw // k) * k
        wts = np.ones(len(table), np.float32)
        if emphasis != 1.0:
            dom = np.bincount(arr[arr > 0].ravel(), minlength=len(table)).argmax()
            wts[:] = emphasis
            wts[dom] = 1.0
            wts[0] = 1.0
        out = np.empty((H // k, W // k, 3), np.float32)
        rows = max(k, (3_000_000 // W) // k * k)
        for y in range(0, H, rows):
            block = np.zeros((min(rows, H - y), W), np.uint8)
            src = arr[y:y + block.shape[0]]
            block[:src.shape[0], :aw] = src
            wt = wts[block]
            num = (table[block] * wt[..., None]).reshape(block.shape[0] // k, k, W // k, k, 3).sum((1, 3))
            den = wt.reshape(block.shape[0] // k, k, W // k, k).sum((1, 3))
            out[y // k:(y + block.shape[0]) // k] = num / den[..., None]
        img = Image.fromarray(lin_to_srgb8(out))
        s = min(iw / img.width, ih / img.height)
        if s < 1:
            img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    tile.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    return tile


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def weave(rule_rec, span, win):
    """Square crop from the middle of a fresh stretch of highway."""
    r = rule_rec
    dmax = max(abs(r["dx"]), abs(r["dy"]))
    K = math.ceil(span / dmax)
    arr, res = grid(r["rule"], r["onset"] + K * r["period"], lg=13)
    cx = res["x"] - (K // 2) * r["dx"] - res["dump"]["x0"]
    cy = res["y"] - (K // 2) * r["dy"] - res["dump"]["y0"]
    h = win // 2
    return arr[max(cy - h, 0):cy + h, max(cx - h, 0):cx + h]


def mirror_moment(rule, t):
    """Latest time <= t at which the ant is home and its map is an exact mirror image of itself."""
    for _ in range(80):
        arr, res = grid(rule, t, lg=12)
        if (res["x"], res["y"]) == (0, 0) and np.array_equal(arr, arr[::-1]):
            return arr, t
        t = res["lastret"] if res["lastret"] < t else grid(rule, t - 1, lg=12)[1]["lastret"]
    raise RuntimeError(f"no mirror moment found for {rule}")


def custom(palette, cols):
    return np.vstack([hex_to_lin(PALETTES[palette][0])[None, :]] + [hex_to_lin(c)[None, :] for c in cols])


def build(palette, out, footer):
    R = {r["rule"]: r for r in load("A")}
    R.update({r["rule"]: r for r in load("B")})      # the uniform 200-million-step census
    R.update({r["rule"]: r for r in load("X")})
    P = lambda rule: lut(palette, len(rule))
    ground = rgb8(PALETTES[palette][0])
    ink, soft = (240, 234, 216), (158, 184, 205)

    M, G, COL = 90, 44, 522          # margin, gutter, column
    LAB = 150                        # label strip under each tile
    Wd = 2 * M + 4 * COL + 3 * G
    span = lambda c: c * COL + (c - 1) * G
    X = lambda c: M + c * (COL + G)

    f_title, f_sub = F("lmroman17-regular", 168), F("lmroman12-regular", 46)
    f_rule, f_note, f_foot = F("lmmono10-regular", 36), F("lmroman10-italic", 35), F("lmroman12-regular", 42)
    f_rule_big, f_note_big = F("lmmono10-regular", 50), F("lmroman10-italic", 44)

    top = 610
    y_a = top
    y_b = y_a + 2 * (COL + LAB) + G + 76
    y_c = y_b + COL + LAB + 76
    y_foot = y_c + COL + LAB + 60
    Ht = y_foot + 120
    im = Image.new("RGB", (Wd, Ht), ground)
    d = ImageDraw.Draw(im)

    d.text((M - 6, 96), "A census of ants", font=f_title, fill=ink)
    sub = ("Every Langton-style ant with up to twelve colours, 4,015 in all, each followed "
           "for up to 200 million steps. These are the ones I liked best.")
    for i, line in enumerate(wrap(d, sub, f_sub, span(2) - 40)):
        d.text((M, 318 + i * 60), line, font=f_sub, fill=soft)
    for i, line in enumerate(wrap(d, footer, f_foot, span(2))):
        d.text((X(2), 318 + i * 56), line, font=f_foot, fill=ink)

    def place(tile, x, y, rule, note, big=False):
        im.paste(tile, (x, y))
        fr, fn, gap, lead = (f_rule_big, f_note_big, 84, 54) if big else (f_rule, f_note, 64, 42)
        d.text((x, y + tile.height + (22 if big else 18)), rule, font=fr, fill=ink)
        for i, line in enumerate(wrap(d, note, fn, tile.width)):
            d.text((x, y + tile.height + gap + i * lead), line, font=fn, fill=soft)

    # --- hero: the blueprint
    arr, _ = grid("RLLLLLLRRLRR", 2e8, lg=14)
    place(fit(arr, P("RLLLLLLRRLRR"), span(2), span(2), emphasis=5.0), X(0), y_a, "RLLLLLLRRLRR",
          f"after 200 million steps it has paved a square {arr.shape[1]:,} cells wide "
          "and scored it with diagonals", big=True)

    # --- four quilts: slow symmetric ants, caught at a moment they were back home
    quilts = ["RRLLRRLLLL", "RLLRRR", "RRRLLLLLLR", "RRLLRR"]
    for i, q in enumerate(quilts):
        arr, t = mirror_moment(q, R[q]["lastret"])
        print(q, "mirror moment", t, arr.shape)
        x, y = X(2 + i % 2), y_a + (i // 2) * (COL + LAB + G)
        tile = fit(arr, P(q), COL, COL, pad=14, crisp=True)
        note = f"{arr.shape[1]} by {arr.shape[0]} cells after {t / 1e6:.0f} million steps"
        place(tile, x, y, q, note)

    # --- the road at 7 in 25
    r = R["RLRLLRLRLLRL"]
    arr, _ = grid(r["rule"], r["onset"] + 120 * r["period"], lg=14)
    place(fit(arr, P(r["rule"]), span(2), COL, pad=10, emphasis=2.0), X(0), y_b, r["rule"],
          f"wanders for {r['onset'] / 1e6:.1f} million steps, then leaves on a road with a slope of "
          f"{abs(r['dy'])} in {abs(r['dx'])}")

    # --- two roads, close up
    for i, (q, win) in enumerate([("RRRLLRRLR", 104), ("RRRRRLLRLRR", 130)]):
        r = R[q]
        place(fit(weave(r, int(win * 1.5), win), P(q), COL, COL, pad=0, crisp=True), X(2 + i), y_b, q,
              f"its road, close up: the same {r['period']:,} steps, over and over")

    # --- bottom row
    r = R["RLLR"]
    arr, _ = grid("RLLR", r["lastret"], lg=13)
    assert np.array_equal(arr, arr[::-1])
    plan = custom(palette, ["#a9dbe8", "#d2524f", "#071a33", "#3f8fcf"])
    place(fit(arr, plan, COL, COL, pad=6, emphasis=2.0), X(0), y_c, "RLLR",
          "keeps coming home to a map that mirrors itself")
    arr, _ = grid("RRLLRLRLRRRR", 2e8, lg=12)
    place(fit(arr, P("RRLLRLRLRRRR"), COL, COL, pad=20, crisp=True), X(1), y_c, "RRLLRLRLRRRR",
          f"only {arr.shape[1]} cells across after 200 million steps")
    arr, _ = grid("RRLRLRR", 2e8, lg=15)
    place(fit(arr, P("RRLRLRR"), COL, COL, pad=20), X(2), y_c, "RRLRLRR",
          f"builds a wedge: {arr.shape[1]:,} cells wide after 200 million steps")
    r = R["RL"]
    arr, _ = grid("RL", r["onset"] + 52 * r["period"], lg=12)
    place(fit(arr, P("RL"), COL, COL, pad=24, crisp=True), X(3), y_c, "RL",
          f"Langton's original: {r['onset']:,} steps of muddle, then the highway")

    d.text((M, y_foot), "Simulated and chosen by Claude, November 2026", font=F("lmroman10-italic", 34), fill=soft)
    im.save(out)
    print(out, im.size)


HEADER = ("After 200 million steps each, 571 had left on a highway, 558 had never been more than 128 cells "
          "from home, 278 were paving the plane in tidy blocks, and 2,608 were still wandering.")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "cyano",
          sys.argv[2] if len(sys.argv) > 2 else "figures/census-poster.png",
          sys.argv[3] if len(sys.argv) > 3 else HEADER)
