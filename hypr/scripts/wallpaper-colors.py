#!/usr/bin/env python3
"""Duvar kağıdından kenarlık gradyanı çıkarır.
  wallpaper-colors.py <resim>...   her resim için "c1 c2" (rrggbb) satırı yazar

Renkler OKLCH uzayında seçilir: en baskın ton c1, ondan uzak ikinci baskın ton c2.
İkinci ton yoksa c2 aynı tonun yanındaki renktir. Açıklık sabittir; koyu resimde de kenarlık görünür.
"""
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf  # noqa: E402
import numpy as np  # noqa: E402

BINS = 72                 # 5° aralık
GREY = 0.018              # bunun altındaki ortalama renk doygunluğu: resim gri sayılır


def pixels(path):
    pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, 160, 160, True)
    raw = np.frombuffer(pb.get_pixels(), np.uint8)
    n, stride, w, h = pb.get_n_channels(), pb.get_rowstride(), pb.get_width(), pb.get_height()
    rows = [raw[y * stride:y * stride + w * n].reshape(w, n)[:, :3] for y in range(h)]
    return np.concatenate(rows) / 255.0


def oklab(rgb):
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(lin @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                  [0.5363325363, 0.6806995451, 0.2817188376],
                                  [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def to_hex(light, chroma, hue):
    """OKLCH → rrggbb; ekranda gösterilemeyen renkte doygunluk azalır."""
    while True:
        a, b = chroma * np.cos(hue), chroma * np.sin(hue)
        l, m, s = ((light + x * a + y * b) ** 3 for x, y in
                   ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480)))
        lin = np.array([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s])
        if chroma <= 0.005 or (lin.min() >= -0.001 and lin.max() <= 1.001):
            break
        chroma -= 0.005
    lin = lin.clip(0, 1)
    rgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return "%02x%02x%02x" % tuple(int(round(v * 255)) for v in rgb)


def colours(path):
    lab = oklab(pixels(path))
    light, chroma = lab[:, 0], np.hypot(lab[:, 1], lab[:, 2])
    hue = np.arctan2(lab[:, 2], lab[:, 1]) % (2 * np.pi)
    if np.sqrt((chroma ** 2).mean()) < GREY:
        return "cdd6f4", "9399b2"
    # Canlı ve aydınlık pikseller baskın: koyu zemindeki küçük renkli nesne de seçilebilsin
    weight = chroma ** 2 * np.clip(light, 0.15, 0.9)
    idx = (hue / (2 * np.pi) * BINS).astype(int) % BINS
    hist = np.bincount(idx, weight, BINS)
    kernel = np.array([1, 3, 5, 6, 5, 3, 1]) / 24
    smooth = sum(k * np.roll(hist, i - 3) for i, k in enumerate(kernel))

    def tone(b):
        near = np.minimum((idx - b) % BINS, (b - idx) % BINS) <= 3
        w = weight[near]
        z = (w * np.exp(1j * hue[near])).sum()
        return np.angle(z) % (2 * np.pi), float((chroma[near] * w).sum() / w.sum())

    b1 = int(smooth.argmax())
    h1, s1 = tone(b1)
    dist = np.minimum((np.arange(BINS) - b1) % BINS, (b1 - np.arange(BINS)) % BINS)
    peak = (smooth >= np.roll(smooth, 1)) & (smooth >= np.roll(smooth, -1)) & (dist >= 7)
    rest = np.where(peak, smooth, 0)
    b2 = int(rest.argmax())
    if rest[b2] >= 0.10 * smooth[b1]:
        h2, s2 = tone(b2)
    else:
        h2, s2 = h1 + np.radians(28), s1
    fit = lambda s: float(np.clip(s * 1.15, 0.075, 0.17))
    return to_hex(0.78, fit(s1), h1), to_hex(0.82, fit(s2), h2)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    for p in sys.argv[1:]:
        print(*colours(p), flush=True)
