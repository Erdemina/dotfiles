#!/usr/bin/env python3
"""Yüzen kapak ekran değiştirir. Gerçek Hyprland oturumunda çalışır: birkaç saniye bir deneme kapağı görünür; fareye ve kayıtlı duruma dokunmaz."""
import os
import sys
import tempfile
from types import SimpleNamespace as Event

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + "/waybar")
import panel  # noqa: E402
from gi.repository import GLib  # noqa: E402

real, cursor = panel.hypr, {}
panel.hypr = lambda what: dict(cursor) if what == "cursorpos" else real(what)
panel.Cover.tick = lambda self: True                      # oynatıcı gerekmesin


def wait(ms):
    loop = GLib.MainLoop()
    GLib.timeout_add(ms, loop.quit)
    loop.run()


def layers():
    return sorted((name, l["x"], l["y"]) for name, m in real("layers").items() for level in m["levels"].values()
                  for l in level if l["pid"] == os.getpid())


screens = real("monitors")
if len(screens) < 2:
    sys.exit("skipped: needs two monitors")
a, b = screens[:2]
with tempfile.TemporaryDirectory() as d:
    panel.Cover.STATE = d + "/cover.json"
    panel.weather.write_json(panel.Cover.STATE, {"on": False, "x": 300, "y": 300, "size": 190, "monitor": a["name"]})
    cover = panel.Cover()
    cover.place(); cover.show(); wait(500)
    assert layers() == [(a["name"], a["x"] + 300, a["y"] + 300)], layers()

    def move(m, x, y):
        cursor.update(x=m["x"] + x, y=m["y"] + y)
        cover.on_motion(None, None)

    cursor.update(x=a["x"] + 350, y=a["y"] + 350)
    cover.on_press(None, Event(button=1, x=50, y=50))
    move(a, 450, 350); wait(200)
    assert layers() == [(a["name"], a["x"] + 400, a["y"] + 300)], layers()
    move(b, 500, 400); wait(500)                          # sürerken ikiz öbür ekranda, asıl pencere yerinde
    assert (b["name"], b["x"] + 450, b["y"] + 350) in layers() and len(layers()) == 2, layers()
    move(a, 450, 350); wait(500)                          # geri dönünce ikiz kalkar
    assert layers() == [(a["name"], a["x"] + 400, a["y"] + 300)], layers()
    move(b, 500, 400)
    cover.on_release(None, None); wait(800)
    assert layers() == [(b["name"], b["x"] + 450, b["y"] + 350)], layers()
    again = panel.Cover()                                 # ekran yeniden başlatınca da hatırlanır
    assert (again.monitor, again.x, again.y) == (b["name"], 450, 350)
    for m in (a, b):                                      # gizlenip geri gelince (scratchpad) odak nerede olursa olsun aynı ekranda açılır
        cover.monitor = m["name"]
        cover.place(); cover.show(); wait(400)
        cover.vanish(); wait(500)
        assert layers() == [], layers()
        cover.place(); cover.show(); wait(400)
        assert layers() == [(m["name"], m["x"] + 450, m["y"] + 350)], layers()
    cover.monitor = "GONE-1"                              # takılı olmayan ekran: odaktaki ekrana düşer, ad saklanır
    assert cover.home()["focused"]
    cover.place()
    assert cover.monitor == "GONE-1"
    cover.vanish()
print("ok")
