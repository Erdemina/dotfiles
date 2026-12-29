#!/usr/bin/env python3
"""Medya dalgası: açılıp kapanırken genişlik adım adım değişir, sonunda doğru hâlde durur; bantlar sesi izler."""
import io
import json
import os
import re
import sys
import contextlib

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + "/waybar")
import mediaplayer as m  # noqa: E402
import numpy as np  # noqa: E402
from gi.repository import GLib  # noqa: E402


def width(text):
    """Başlıktan sonraki bölümün harf cinsinden genişliği"""
    tail = text.split("Song  ")[1]
    squeezed = sum(int(x) for x in re.findall(r'letter_spacing="(-\d+)"', tail))
    return len(re.sub(r"<[^>]+>", "", tail)) + squeezed / m.char_units()


def run(playing):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        bar.show_track("Song", "x", playing)
        if playing:
            bar.show_wave([5] * m.BANDS)
        loop = GLib.MainLoop()
        GLib.timeout_add(700, loop.quit)
        loop.run()
    return [json.loads(line) for line in out.getvalue().splitlines()]


bar = m.Bar()
with contextlib.redirect_stdout(io.StringIO()):
    bar.show_track("Song", "x", False)
for playing, first, last in ((True, 1, m.BANDS), (False, m.BANDS, 1)):
    frames = [width(f["text"]) for f in run(playing)]
    steps = [abs(b - a) for a, b in zip(frames, frames[1:])]
    assert abs(frames[-1] - last) < 0.05 and abs(frames[0] - first) < 1.5, frames
    assert len(frames) >= 12 and max(steps) < 2.2, (len(frames), max(steps))
assert "\uf04c" in bar.last or "\\uf04c" in bar.last
levels = m.Levels()
t = np.arange(m.FRAME * 6) / m.RATE
for i in range(6):
    low = levels.feed(np.sin(2 * np.pi * 80 * t)[i * m.FRAME:(i + 1) * m.FRAME])
assert int(low.argmax()) <= 1 and low.max() <= 1, low
print("ok")
