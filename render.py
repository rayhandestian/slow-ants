"""Turning ant grids into pictures."""
import os
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from antlib import read_dump, run

# ---------- colour ----------
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def hex_to_lin(h):
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb8(c):
    c = np.clip(c, 0, 1)
    s = np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    return (s * 255 + 0.5).astype(np.uint8)


def _to_oklab(lin):
    return np.cbrt(lin @ _M1.T) @ _M2.T


def _from_oklab(lab):
    return ((lab @ np.linalg.inv(_M2).T) ** 3) @ np.linalg.inv(_M1).T


def gradient(stops, k):
    """k colours (linear RGB) evenly spaced along a gradient through hex stops, mixed in OKLab."""
    labs = np.array([_to_oklab(hex_to_lin(s)) for s in stops])
    pos = np.linspace(0, len(stops) - 1, k)
    out = []
    for p in pos:
        i = min(int(p), len(stops) - 2)
        f = p - i
        out.append(_from_oklab(labs[i] * (1 - f) + labs[i + 1] * f))
    return np.clip(np.array(out), 0, 1)


PALETTES = {
    # name: (background, gradient stops for colours 0..n-1)
    "tide":   ("#0b1016", ["#12324a", "#1f7a8c", "#7fd1b9", "#f2e9c9", "#f08a5d"]),
    "ember":  ("#0d0b12", ["#2a1b4a", "#7a2e6b", "#d1495b", "#f79d5c", "#fbe6a2"]),
    "moss":   ("#0c0f0c", ["#1d3b2a", "#3f7d4f", "#a3c585", "#f0ead2", "#c98b4a"]),
    "ink":    ("#f4efe6", ["#1b1b1f", "#3d405b", "#81667a", "#c08552", "#e9c46a"]),
    "glacier": ("#070a12", ["#0f2a5c", "#2e6fba", "#8fd3f4", "#f5fbff", "#f6b8c9"]),
    "plate":  ("#0a1420", ["#16335c", "#2b78b8", "#7cc7d8", "#f3ead2", "#f29b70", "#c94f5c"]),
    "cyano":  ("#10355f", ["#071a33", "#3f8fcf", "#a9dbe8", "#f6efdc", "#f4a57a", "#d2524f"]),
    "copper": ("#100c0a", ["#3b1f14", "#8c3b1f", "#d97b3d", "#f2c78a", "#7fb5a8"]),
}


def lut(palette, n):
    """(n+1, 3) linear-RGB table: row 0 = never visited, row 1+c = colour c."""
    bg, stops = PALETTES[palette]
    return np.vstack([hex_to_lin(bg)[None, :], gradient(stops, n)])


# ---------- grids ----------
def grid(rule, steps, lg=14, maxdim=1 << 20):
    """Run an ant and return (array of 0=blank / 1+colour, result dict)."""
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
        path = f.name
    try:
        r = run(rule, steps, lg, path, maxdim)
        return read_dump(path).copy(), r
    finally:
        os.unlink(path)


def to_image(arr, table, size, pad=0.05, square=True):
    """Area-average a colour-index array down to roughly `size` px on its long side."""
    h, w = arr.shape
    inner = int(size * (1 - 2 * pad))
    k = max(1, int(np.ceil(max(h, w) / inner / 2)))        # leave >=2x for a final Lanczos pass
    H, W = -(-h // k) * k, -(-w // k) * k
    out = np.empty((H // k, W // k, 3), np.float32)
    table = table.astype(np.float32)
    rows = max(k, (4_000_000 // max(W, 1)) // k * k)
    for y in range(0, H, rows):
        block = np.zeros((min(rows, H - y), W), np.uint8)
        src = arr[y:y + block.shape[0]]
        block[:src.shape[0], :w] = src
        rgb = table[block]
        out[y // k:(y + block.shape[0]) // k] = rgb.reshape(block.shape[0] // k, k, W // k, k, 3).mean((1, 3))
    img = Image.fromarray(lin_to_srgb8(out))
    scale = inner / max(img.size)
    if scale < 1:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)
    elif scale > 1.5:
        f = int(scale)
        img = img.resize((img.width * f, img.height * f), Image.NEAREST)
    bg = tuple(int(v) for v in lin_to_srgb8(table[0]))
    canvas = Image.new("RGB", (size, size) if square else (img.width + 2 * int(size * pad), img.height + 2 * int(size * pad)), bg)
    canvas.paste(img, ((canvas.width - img.width) // 2, (canvas.height - img.height) // 2))
    return canvas


def font(px, bold=False, mono=False):
    if mono:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf" % ("-Bold" if bold else "")
    else:
        path = "/usr/share/fonts/opentype/inter/Inter-%s.otf" % ("SemiBold" if bold else "Regular")
    return ImageFont.truetype(path, px)


def sheet(items, path, cols=8, cell=220, palette="tide"):
    """Contact sheet. items: list of (label, array)."""
    rows = -(-len(items) // cols)
    lab_h = 30
    bg = tuple(int(v) for v in lin_to_srgb8(hex_to_lin(PALETTES[palette][0])))
    im = Image.new("RGB", (cols * cell, rows * (cell + lab_h)), bg)
    d = ImageDraw.Draw(im)
    f = font(12, mono=True)
    for i, (label, arr) in enumerate(items):
        n = int(arr.max()) if arr.size else 1
        t = to_image(arr, lut(palette, max(n, 2)), cell, pad=0.04)
        x, y = (i % cols) * cell, (i // cols) * (cell + lab_h)
        im.paste(t, (x, y))
        for j, line in enumerate(str(label).split("\n")[:2]):
            d.text((x + 6, y + cell + 1 + 13 * j), line, font=f, fill=(200, 205, 210))
    im.save(path)
    return path
