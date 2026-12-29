#!/usr/bin/env python3
"""Çubuk panelleri.
  tests/panel.py             ekransız denetim: balon bulma, hava ve renk işlevleri
  tests/panel.py shots <dizin>   açık Hyprland oturumunda her paneli açar, resmini alır (imlece ve klavyeye dokunmaz)
"""
import datetime
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path[:0] = [ROOT + "/waybar"]
sys.dont_write_bytecode = True
import panel  # noqa: E402
import weather  # noqa: E402
from gi.repository import GLib, Gtk, GtkLayerShell  # noqa: E402

real_hypr = panel.hypr


def check():
    import numpy as np
    img = np.full((36, 400, 3), 90, np.uint8)
    for l, r in ((20, 120), (127, 300)):                  # iki balon, araları 7 px
        img[6:30, l:r] = panel.BG
    img[6:30, 200] = 0x33                                 # grup içindeki ayırıcı çizgi
    img[12:24, 140:190] = 220                             # yazı
    ppm = b"P6\n400 36\n255\n" + img.tobytes()
    assert panel.pill_in(ppm, 150) == (127, 200, 6, 30, 127, 300), panel.pill_in(ppm, 150)
    assert panel.pill_in(ppm, 250) == (200, 300, 6, 30, 127, 300), panel.pill_in(ppm, 250)
    assert panel.pill_in(ppm, 250, 1)[:2] == (127, 200) and panel.pill_in(ppm, 150, 99)[:2] == (127, 300)
    assert panel.pill_in(ppm, 60) == (20, 120, 6, 30, 20, 120)
    assert panel.pill_in(ppm, 390) is None
    assert panel.fields(r"*:77:WPA2 WPA3:2412 MHz:Ev\: 2\\a") == ["*", "77", "WPA2 WPA3", "2412 MHz", "Ev: 2\\a"], panel.fields(r"*:77:WPA2 WPA3:2412 MHz:Ev\: 2\\a")
    assert panel.fields(" :42::2437 MHz:Cafe") == [" ", "42", "", "2437 MHz", "Cafe"]
    assert [panel.speed(x) for x in (0, 1500, 250_000, 12_300_000)] == ["0 B/s", "1.5 kB/s", "250 kB/s", "12.3 MB/s"]
    named = lambda n, b: panel.Levels.app_name({"application.name": n, "application.process.binary": b})
    assert (named("Chromium", "spotify"), named("Chromium", "chromium"), named("Firefox", "firefox")) == ("Spotify", "Chromium", "Firefox")
    meter = panel.Meter()
    meter.sample()
    assert len(meter.mem) == len(meter.down) == 2 and 0 < meter.mem[-1] < 100 and meter.sample()
    now = datetime.datetime(2026, 12, 29, 23, 15)
    hours = [(now.replace(hour=0, minute=0) + datetime.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(48)]
    data = {"current": {"time": "2026-12-29T23:15", "temperature_2m": -0.4, "apparent_temperature": -3.6, "relative_humidity_2m": 80,
                        "wind_speed_10m": 12.4, "weather_code": 71, "is_day": 0},
            "hourly": {"time": hours, "precipitation_probability": list(range(48))}}
    assert list(weather.next_hours(data, 3)) == [23, 24, 25]
    text = weather.bar_text({"show": ["temp", "feels", "rain", "wind"]}, data)
    assert all(x in text for x in ("0°", "~-4°", "23%", "12 km/h")) and "-0°" not in text, text
    assert "°" not in weather.bar_text({"show": []}, data)
    out = subprocess.run([ROOT + "/hypr/scripts/wallpaper-colors.py", ROOT + "/tests/red.ppm"], capture_output=True, text=True).stdout
    c1 = out.split()[0]
    assert int(c1[:2], 16) > int(c1[2:4], 16) and int(c1[:2], 16) > int(c1[4:], 16), out
    print("ok")


def shots(folder):
    mon = next(m for m in real_hypr("monitors") if m["focused"])
    bar = next(l for level in real_hypr("layers")[mon["name"]]["levels"].values() for l in level if l["namespace"] == "waybar")
    ppm = subprocess.run(["grim", "-s", "1", "-t", "ppm", "-g", "%(x)d,%(y)d %(w)dx%(h)d" % bar, "-"], capture_output=True).stdout
    parts, x = [], 0                                      # soldan sağa bütün bölümler
    while x < bar["w"]:
        p = panel.pill_in(ppm, x)
        if p and p not in parts:
            parts.append(p)
        x = p[1] + 1 if p and p[1] > x else x + 10
    print("bölümler:", [p[:2] for p in parts])
    day = next(i for i, p in enumerate(parts) if p[4] < bar["w"] / 2 < p[5])
    where = dict(zip(("media", "levels", "levels2", "calendar", "weather", "system", "memory", "temperature", "network", "tray", "power"), parts[day - 3:]))
    cursor = {}
    panel.hypr = lambda c: dict(cursor) if c == "cursorpos" else real_hypr(c)
    GtkLayerShell.set_keyboard_mode = lambda *_: None
    win = panel.Panel()
    panel.Cover.STATE = folder + "/cover.json"            # Erdem'in gerçek yüzen kapağına dokunma
    win.cover = panel.Cover()
    through = win.input_shape_combine_region
    win.input_shape_combine_region = lambda _r: through(panel.NOWHERE)       # tıklamalar alttaki pencereye geçer
    steps = [(6000, lambda: None)]                        # ölçümler birikir: grafikler açılışta dolu olmalı

    def shot(name, height=640):
        subprocess.run(["grim", "-g", "%d,%d %dx%d" % (mon["x"], mon["y"], mon["width"] / mon["scale"], height), "%s/%s.png" % (folder, name)])

    def opened(name):
        l, r = where[name][:2]
        cursor.update(x=bar["x"] + (l + r) // 2, y=bar["y"] + 15)
        win.toggle(name)
    for name in panel.NAMES:
        steps += [(100, lambda n=name: opened(n)), (90, lambda n=name: shot(n + "-move")), (2600, lambda n=name: shot(n))]
    steps += [(10, win.close), (400, lambda: win.cover.switch(True)), (1800, lambda: (win.cover.set_hover(True), win.cover.set_aim("next"))), (300, lambda: shot("cover", 1200)),
              (10, lambda: (setattr(win.cover, "bare", True), win.cover.set_aim("eye"), win.cover.queue_draw())), (300, lambda: shot("cover-bare", 1200)),
              (10, lambda: win.cover.switch(False))]
    steps += [(10, win.close), (500, Gtk.main_quit)]

    def step():
        if steps:
            wait, func = steps.pop(0)
            GLib.timeout_add(wait, lambda: (func(), step()) and False)
    step()
    Gtk.main()
    assert not win.get_visible(), "panel kapanmadı"


if __name__ == "__main__":
    shots(sys.argv[2]) if sys.argv[1:2] == ["shots"] else check()
