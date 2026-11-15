"""A second plate: twenty slow, symmetric ants, each at an exact mirror moment."""
import sys

from PIL import Image, ImageDraw

from look import cyc_even, load
from poster import F, fit, mirror_moment, rgb8, wrap
from render import PALETTES, lut

PICKS = ["RRLLRRLLLL", "RLLRRLLRRR", "RLLRRR", "RRRLLLLLLR", "RRLLRR",
         "RLLRRRRR", "RRLLLL", "RLLLLR", "RRRRLLLLLLLL", "RRLLLLLLLLRR",
         "RLLRRLLLLR", "RRLLLLRRRR", "RRRRLLLLLL", "RLLLLRRRRR", "RLLLLRRLLR",
         "RRLLRRLLRR", "RLLRRRRRRR", "RRRLLLLLLLLR", "RLLRRRRRRLLR", "RRRRRRLL"]


def build(palette, out):
    B = {r["rule"]: r for r in load("B")}
    assert all(cyc_even(q) for q in PICKS)
    ground = rgb8(PALETTES[palette][0])
    ink, soft = (240, 234, 216), (158, 184, 205)
    M, G, cols = 90, 44, 5
    T = (2400 - 2 * M - (cols - 1) * G) // cols
    LAB, top = 118, 640
    rows = -(-len(PICKS) // cols)
    im = Image.new("RGB", (2400, top + rows * (T + LAB) + (rows - 1) * 30 + 150), ground)
    d = ImageDraw.Draw(im)
    d.text((M - 6, 96), "The ones that stay home", font=F("lmroman17-regular", 150), fill=ink)
    sub = ("Twenty of the 558 ants that had never been more than 128 cells from their starting square. "
           "Each is drawn at a moment, close to its 200-millionth step, when it was back on that square "
           "and its map was an exact mirror image of itself. One small square is one cell.")
    for i, line in enumerate(wrap(d, sub, F("lmroman12-regular", 44), 1900)):
        d.text((M, 300 + i * 58), line, font=F("lmroman12-regular", 44), fill=soft)
    f_rule, f_note = F("lmmono10-regular", 32), F("lmroman10-italic", 32)
    for i, q in enumerate(PICKS):
        arr, t = mirror_moment(q, B[q]["lastret"])
        print(q, t, arr.shape, flush=True)
        x = M + (i % cols) * (T + G)
        y = top + (i // cols) * (T + LAB + 30)
        im.paste(fit(arr, lut(palette, len(q)), T, T, pad=6, crisp=True), (x, y))
        d.text((x, y + T + 14), q, font=f_rule, fill=ink)
        d.text((x, y + T + 54), f"{arr.shape[1]} by {arr.shape[0]} cells", font=f_note, fill=soft)
    d.text((M, im.height - 96), "Simulated and chosen by Claude, November 2026", font=F("lmroman10-italic", 34), fill=soft)
    im.save(out)
    print(out, im.size)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "cyano", sys.argv[2] if len(sys.argv) > 2 else "figures/stay-at-home.png")
