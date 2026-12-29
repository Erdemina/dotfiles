#!/usr/bin/env python3
"""Waybar'ın altından uzayan paneller: balonun tıklanan bölümü aşağı doğru büyür.

  panel.py toggle media|calendar|weather|levels|system|network|power    aç / kapat (süreç yoksa başlatır)
  panel.py cover-off                                      iğneye yeniden basmak gibi: yüzen kapak çubuğa döner (Meta+C)
  panel.py daemon                                         arka plan süreci

Kapatma: Esc, dışarı tıklama ya da aynı modüle yeniden tıklama. Başka modüle tıklayınca panel oraya kayar.
Waybar balonların yerini söylemez; bu yüzden çubuğun resmi alınır ve imlecin altındaki balon renginden bulunur.
"""
import os
import socket
import sys

SOCK = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "waybar-panel.sock")
NAMES = ("media", "calendar", "weather", "levels", "system", "network", "power")


def client(name):
    """Hızlı yol: GTK yüklenmeden çalışan sürece haber verir."""
    s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    try:
        s.sendto(name.encode(), SOCK)
        return True
    except OSError:
        return False


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "toggle" and sys.argv[2] in NAMES:
        if client(sys.argv[2]):
            sys.exit(0)
        if os.fork():
            sys.exit(0)
        os.setsid()
        null = os.open(os.devnull, os.O_RDWR)
        for fd in (0, 1, 2):
            os.dup2(null, fd)
    elif sys.argv[1:] == ["cover-off"]:
        sys.exit(0 if client("cover-off") else 1)
    elif sys.argv[1:] != ["daemon"]:
        print(__doc__); sys.exit(2)

import calendar  # noqa: E402
import datetime  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import locale  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import threading  # noqa: E402
import urllib.request  # noqa: E402
from collections import deque  # noqa: E402

import cairo  # noqa: E402
import gi  # noqa: E402
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
gi.require_version("PangoCairo", "1.0")
gi.require_version("Playerctl", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, GtkLayerShell, Pango, PangoCairo, Playerctl  # noqa: E402

locale.setlocale(locale.LC_TIME, "C")          # çubuktaki saat gibi İngilizce ay ve gün adları
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import weather  # noqa: E402

BG = (0x1e, 0x1e, 0x1e)            # style.css'teki balon rengi ile aynı olmalı
PAD, RADIUS, FLARE, NECK = 16, 18, 8, 8
# Aynı paneli açan bölümler: panel, balonun soldan bu kadar bölümünün altından uzar (99 = hepsi)
SHARED = {"levels": 99, "system": 99, "power": 2}
OPEN_MS, CLOSE_MS = 300, 180
NOWHERE = cairo.Region(cairo.RectangleInt(0, 0, 1, 1))     # tıklama almaz; GTK boş bölgeyi "her yer" sayar
CSS = """
* { font-family: "JetBrainsMono Nerd Font"; font-size: 12px; color: #cdd6f4; text-shadow: none; box-shadow: none; outline: none; }
window { background: transparent; }
.big { font-size: 30px; font-weight: 800; }
.head { font-size: 14px; font-weight: 800; }
.dim { color: #7f849c; }
.small { font-size: 11px; }
.accent { color: #%(c1)s; }
.hot { color: #f38ba8; }
.icon { font-size: 16px; }
button { background: none; border: none; border-radius: 10px; padding: 5px 9px; min-height: 0; min-width: 0; transition: background 120ms; }
button:hover { background: #2c2c2c; }
button.fill { background: #292929; }
button.fill:hover { background: #343434; }
button.on, button.on:hover { background: #%(c1)s; }
button.on, button.on * { color: #11111b; font-weight: 800; }
button.city { padding: 5px 20px; }
button.cross, button.cross:hover { padding: 2px 5px; background: none; }
button.cross * { font-size: 10px; }
button.cross:hover * { color: #f38ba8; }
.day { min-width: 34px; min-height: 28px; border-radius: 10px; }
.day.today { background: #%(c1)s; color: #11111b; font-weight: 800; }
.day.other { color: #50535f; }
.day.weekend { color: #a6adc8; }
entry { background: #292929; border: none; border-radius: 10px; padding: 5px 10px; min-height: 0; caret-color: #%(c1)s; }
entry selection { background: #%(c1)s; color: #11111b; }
scale { padding: 6px 0; }
scale trough { background: #353535; border: none; border-radius: 6px; min-height: 8px; }
scale highlight { background: linear-gradient(90deg, #%(c1)s, #%(c2)s); border: none; border-radius: 6px; }
scale slider { background: #ffffff; border: none; border-radius: 9px; min-width: 14px; min-height: 14px; margin: -4px; }
scale.muted highlight { background: #5a5d6b; }
button.icon * { font-size: 16px; }
button.round.icon * { font-size: 19px; }
button.round { border-radius: 20px; padding: 7px 11px; }
button.play { background: #%(c1)s; padding: 9px 15px; }
button.play:hover { background: #%(c2)s; }
button.play * { color: #11111b; font-size: 18px; }
separator { background: #333333; min-height: 1px; }
"""


# ── yardımcılar ──────────────────────────────────────────────────────────
def hypr(command):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(1)
    s.connect("%s/hypr/%s/.socket.sock" % (os.environ["XDG_RUNTIME_DIR"], os.environ["HYPRLAND_INSTANCE_SIGNATURE"]))
    s.sendall(b"j/" + command.encode())
    out = b""
    while chunk := s.recv(8192):
        out += chunk
    s.close()
    return json.loads(out)


def monitor_size(m):
    """Ölçek ve döndürmeden sonraki en, boy"""
    w, h = m["width"] / m["scale"], m["height"] / m["scale"]
    return (h, w) if m["transform"] % 2 else (w, h)


def inside(m, c):
    w, h = monitor_size(m)
    return m["x"] <= c["x"] < m["x"] + w and m["y"] <= c["y"] < m["y"] + h


def set_monitor(window, m):
    """Katmanı Hyprland ekranına koyar; açık katman yeniden eşlenir."""
    display = window.get_display()
    for i in range(display.get_n_monitors()):
        g = display.get_monitor(i).get_geometry()
        if (g.x, g.y) == (m["x"], m["y"]):
            GtkLayerShell.set_monitor(window, display.get_monitor(i))


def border_colours():
    try:
        with open(os.path.expanduser("~/.config/hypr/lookandfeel.lua")) as f:
            return re.search(r'active_border\s*=\s*\{ colors = \{ "rgba\((\w{6})\w\w\)", "rgba\((\w{6})', f.read()).groups()
    except (OSError, AttributeError):
        return "89b4fa", "74c7ec"


def rgb(hex_colour):
    return tuple(int(hex_colour[i:i + 2], 16) / 255 for i in (0, 2, 4))


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def output(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=4).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def nmcli(*args, timeout=10):
    """(başarılı mı, çıktı ya da hata metni)"""
    r = subprocess.run(["nmcli", *args], capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"})
    return r.returncode == 0, (r.stdout if r.returncode == 0 else r.stderr or r.stdout).strip()


def fields(line):
    """nmcli -t satırı: ':' ayırır, değerdeki ':' ve '\\' önünde '\\' vardır"""
    return [re.sub(r"\\(.)", r"\1", f) for f in re.findall(r"((?:\\.|[^:\\])*)(?::|$)", line)][:line.replace("\\:", "").count(":") + 1]


def speed(rate):
    for unit in ("B", "kB", "MB", "GB"):
        if rate < 1000 or unit == "GB":
            return ("%.0f %s/s" if unit == "B" or rate >= 100 else "%.1f %s/s") % (rate, unit)
        rate /= 1000


def spawn(*cmd):
    subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def in_thread(work, done):
    """work() arka planda çalışır, sonucu done(sonuç) ile arayüze verilir."""
    def run():
        try:
            result = work()
        except Exception as e:                                       # ağ ya da araç hatası arayüzü durdurmasın
            result = e
        GLib.idle_add(done, result)
    threading.Thread(target=run, daemon=True).start()


def label(text="", *classes, x=0.0, **props):
    w = Gtk.Label(label=text, xalign=x, **props)
    for c in classes:
        w.get_style_context().add_class(c)
    return w


def button(text, on_click, *classes, **props):
    w = Gtk.Button(label=text, **props)
    for c in classes:
        w.get_style_context().add_class(c)
    w.connect("clicked", lambda *_: on_click())
    return hand(w)


def hand(widget):
    """Fare üstündeyken el imleci: tıklanabilir"""
    def realize(w):
        window = w.get_event_window() if isinstance(w, Gtk.Button) else w.get_window()
        window.set_cursor(Gdk.Cursor.new_from_name(w.get_display(), "pointer"))
    widget.connect_after("realize", realize)
    return widget


def mark(widget, name, on):
    ctx = widget.get_style_context()
    (ctx.add_class if on else ctx.remove_class)(name)


def row(*widgets, spacing=8, expand=None, **props):
    box = Gtk.Box(spacing=spacing, **props)
    for w in widgets:
        box.pack_start(w, w is expand, w is expand, 0)
    return box


def clear(box):
    for w in box.get_children():
        w.destroy()


def find_pill(monitor, bar, cursor_x, shared=0):
    """İmlecin altındaki bölüm ve balonu: (bölüm sol, sağ, üst, alt, balon sol, sağ), ekrana göre."""
    ppm = subprocess.run(["grim", "-s", "1", "-t", "ppm", "-g", "%d,%d %dx%d" % (bar["x"], bar["y"], bar["w"], bar["h"]), "-"],
                         capture_output=True, timeout=2).stdout
    ox, oy = bar["x"] - monitor["x"], bar["y"] - monitor["y"]
    found = pill_in(ppm, int(cursor_x - bar["x"]), shared)
    if not found:
        x = cursor_x - monitor["x"]
        return x - 50, x + 50, oy + 6, oy + bar["h"] - 6, x - 50, x + 50
    l, r, t, b, pl, pr = found
    return ox + l, ox + r, oy + t, oy + b, ox + pl, ox + pr


def pill_in(ppm, x, shared=0):
    import numpy as np
    m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", ppm)
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))
    img = np.frombuffer(ppm, np.uint8, w * h * 3, m.end()).reshape(h, w, 3).astype(int)
    same = (np.abs(img - np.array(BG)).max(axis=2) <= 2)
    solid = same[:h * 3 // 4].sum(axis=0) >= 4                         # yazının altında da balon rengi kalır
    if not 0 <= x < w:
        return None
    if not solid[x]:
        near = [i for d in range(1, 12) for i in (x - d, x + d) if 0 <= i < w and solid[i]]
        if not near:
            return None
        x = near[0]
    # Gruptaki ince ayırıcı çizgi (1-2 px) balonu bölmez; balonların arası daha geniştir
    l = r = x
    while l > 0 and solid[max(0, l - 3):l].any():
        l -= 1
    while r < w - 1 and solid[r + 1:r + 4].any():
        r += 1
    rows = np.flatnonzero(same[:, l:r + 1].sum(axis=1) >= (r - l) * 0.3)
    if r - l < 20 or not len(rows):
        return None
    # Alt kenar üstün simetriği: panel açıkken balonun altı panele bitişiktir, ölçülemez
    top, right = int(rows[0]), r + 1
    # Gruptaki ayırıcı çizgiler (style.css: #333333) bölümleri verir
    inside = img[top + 3:h - top - 3]
    lines = np.flatnonzero((np.abs(inside - 0x33).max(axis=2) <= 3).mean(axis=0) > 0.9)
    edges = [l, *(int(i) for i in lines if l < i < r), right]
    if shared:
        left, end = l, edges[min(shared, len(edges) - 1)]
    else:
        left, end = max(e for e in edges if e <= x), min(e for e in edges if e > x)
    return left, end, top, h - top, l, right


# ── sayfalar ─────────────────────────────────────────────────────────────
class Page(Gtk.Box):
    WIDTH = 320

    def __init__(self, panel):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.panel, self.timers, self.procs, self.alive = panel, [], [], True
        self.build()
        self.show_all()

    def every(self, ms, func):
        self.timers.append(GLib.timeout_add(ms, func))

    def add_all(self, *widgets):
        for w in widgets:
            self.pack_start(w, False, False, 0)

    def close(self):
        self.alive = False
        for t in self.timers:
            GLib.source_remove(t)
        for p in self.procs:
            p.kill()
            p.wait()

    def later(self, work, done):
        in_thread(work, lambda r: self.alive and done(r) and False)


class PlayerLink:
    """Çubukta görünen oynatıcıya bağlantı (mediaplayer.py adını dosyaya yazar)"""
    NAME_FILE = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "waybar-player")
    player = instance = None

    def link(self):
        instance = read(self.NAME_FILE)
        if instance and (instance != self.instance or not self.player):
            try:
                self.player, self.instance = Playerctl.Player.new(instance), instance
            except GLib.Error:
                self.player = None
        return self.player

    @property
    def playing(self):
        return bool(self.player) and self.player.props.playback_status == Playerctl.PlaybackStatus.PLAYING

    def art_link(self):
        return self.do("print_metadata_prop", "mpris:artUrl") or ""

    def do(self, action, *args):
        """Oynatıcı kapanmışsa ya da işlemi desteklemiyorsa panel ayakta kalır."""
        try:
            return getattr(self.player, action)(*args)
        except (GLib.Error, AttributeError):
            return None

    @staticmethod
    def load_art(url):
        """Kapak dosyası → kare resim (arka planda çalışır)"""
        path = url[7:] if url.startswith("file://") else None
        if not path:
            folder = os.path.join(GLib.get_user_cache_dir(), "waybar/art")
            path = os.path.join(folder, hashlib.sha1(url.encode()).hexdigest())
            if not os.path.exists(path):
                if not url.startswith("https://"):
                    return None
                os.makedirs(folder, exist_ok=True)
                with urllib.request.urlopen(url, timeout=8) as r:
                    data = r.read(5_000_000)
                for old in sorted(glob.glob(folder + "/*"), key=os.path.getmtime)[:-40]:       # son 40 kapak kalır
                    os.unlink(old)
                with open(path, "wb") as f:
                    f.write(data)
        pb = GdkPixbuf.Pixbuf.new_from_file(path)
        w, h = pb.get_width(), pb.get_height()
        side = min(w, h)
        return pb.new_subpixbuf((w - side) // 2, (h - side) // 2, side, side)


class Media(PlayerLink, Page):
    WIDTH, ART = 340, 96

    def build(self):
        self.shown, self.seeking, self.art_url = None, None, None
        self.art = Gtk.DrawingArea()
        self.art.set_size_request(self.ART, self.ART)
        self.art.connect("draw", self.draw_art)
        self.pixbuf = None
        cover = Gtk.EventBox(tooltip_text="Show the player")
        cover.add(self.art)
        hand(cover)
        cover.connect("button-press-event", lambda *_: self.show_window() or True)
        line = {"ellipsize": Pango.EllipsizeMode.END, "max_width_chars": 1, "hexpand": True}
        self.title, self.artist, self.album = label("", "head", **line), label("", **line), label("", "dim", "small", **line)
        names = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        for w in (self.title, self.artist, self.album):
            names.pack_start(w, False, False, 0)
        self.scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 1, 1)
        self.scale.set_draw_value(False)
        self.handler = self.scale.connect("value-changed", self.on_seek)
        self.now, self.total = label("", "dim", "small"), label("", "dim", "small", x=1.0)
        self.shuffle, self.loop = button("󰒟", self.toggle_shuffle, "round", "icon"), button("󰑖", self.next_loop, "round", "icon")
        self.play = button("󰐊", lambda: self.do("play_pause"), "round", "play")
        keys = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
        for w in (self.shuffle, button("󰒮", lambda: self.do("previous"), "round", "icon"), self.play,
                  button("󰒭", lambda: self.do("next"), "round", "icon"), self.loop):
            w.set_valign(Gtk.Align.CENTER)
            keys.pack_start(w, False, False, 0)
        time = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        time.pack_start(self.scale, False, False, 0)
        time.pack_start(row(self.now, self.total, expand=self.now), False, False, 0)
        self.pin = button("󰐃", self.toggle_float, "icon", valign=Gtk.Align.START, tooltip_text="Float the cover on the screen")
        mark(self.pin.get_child(), "accent", self.panel.cover.on)
        self.add_all(row(cover, names, self.pin, spacing=14, expand=names), time, keys)
        self.tick()
        self.every(500, self.tick)

    def tick(self):
        if self.link():
            self.update()
        return True

    def update(self):
        p = self.player
        playing = self.playing
        self.length = int(self.do("print_metadata_prop", "mpris:length") or 0) // 1_000_000
        art = self.art_link()
        track = self.do("get_title") or "Nothing is playing", self.do("get_artist") or "", self.do("get_album") or ""
        for w, text in zip((self.title, self.artist, self.album), track):
            w.set_text(text)
        self.play.set_label("󰏤" if playing else "󰐊")
        modes = p.props.player_name == "spotify"          # tarayıcı oynatıcılarında bu iki düğme çalışmaz
        for b in (self.shuffle, self.loop):
            b.set_opacity(1 if modes else 0)
            b.set_sensitive(modes)
        if modes:
            loop = p.props.loop_status
            mark(self.shuffle.get_child(), "accent", p.props.shuffle)
            mark(self.loop.get_child(), "accent", loop != Playerctl.LoopStatus.NONE)
            self.loop.set_label("󰑘" if loop == Playerctl.LoopStatus.TRACK else "󰑖")
        if not self.seeking:
            position = min((self.do("get_position") or 0) // 1_000_000, self.length)
            with GObjectBlock(self.scale, self.handler):
                self.scale.set_range(0, max(self.length, 1))
                self.scale.set_value(position)
            self.now.set_text(self.clock(position))
        self.scale.set_sensitive(self.length > 0)
        self.total.set_text(self.clock(self.length) if self.length else "")
        if art != self.art_url:
            self.art_url, self.pixbuf = art, None
            self.art.queue_draw()
            if art:
                self.later(lambda: self.load_art(art), lambda pb: self.show_art(art, pb))
        state = track[:2], playing
        if self.shown and state != self.shown:
            self.panel.follow_pill()
        self.shown = state

    @staticmethod
    def clock(seconds):
        h, m, s = seconds // 3600, seconds // 60 % 60, seconds % 60
        return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)

    def on_seek(self, scale):
        """Sürüklerken yalnız saat değişir; parça, el durunca atlar."""
        self.now.set_text(self.clock(int(scale.get_value())))
        if self.seeking:
            GLib.source_remove(self.seeking)
        self.seeking = GLib.timeout_add(180, self.seek)

    def seek(self):
        if self.alive:
            self.do("set_position", int(self.scale.get_value()) * 1_000_000)
        self.seeking = None
        return False

    def toggle_shuffle(self):
        self.do("set_shuffle", not self.player.props.shuffle)

    def next_loop(self):
        kinds = Playerctl.LoopStatus
        after = {kinds.NONE: kinds.PLAYLIST, kinds.PLAYLIST: kinds.TRACK, kinds.TRACK: kinds.NONE}
        self.do("set_loop_status", after[self.player.props.loop_status])

    def toggle_float(self):
        self.panel.cover.switch(not self.panel.cover.on)
        mark(self.pin.get_child(), "accent", self.panel.cover.on)

    def show_window(self):
        name = self.player.props.player_name if self.player else ""
        window = next((c for c in hypr("clients") if name and name.replace("chromium", "chrom") in c["class"].lower()), None)
        if window:
            self.panel.close()
            spawn("hyprctl", "dispatch", 'hl.dsp.focus({ window = "address:%s" })' % window["address"])

    def show_art(self, url, pixbuf):
        if url == self.art_url and isinstance(pixbuf, GdkPixbuf.Pixbuf):
            self.pixbuf = pixbuf.scale_simple(self.ART, self.ART, GdkPixbuf.InterpType.BILINEAR)
            self.art.queue_draw()

    def draw_art(self, _w, cr):
        rounded(cr, 0, 0, self.ART, self.ART, 12)
        if self.pixbuf:
            Gdk.cairo_set_source_pixbuf(cr, self.pixbuf, 0, 0)
        else:
            cr.set_source_rgb(0.16, 0.16, 0.16)
        cr.fill()


class Calendar(Page):
    WIDTH = 300

    def build(self):
        self.clock, self.date = label("", "big"), label("", "dim")
        self.month_btn = button("", self.go_today, "head")
        self.grid = Gtk.Grid(column_homogeneous=True, row_spacing=2)
        head = row(self.month_btn, spacing=0)
        head.pack_end(button("󰅂", lambda: self.move(1), "icon"), False, False, 0)
        head.pack_end(button("󰅁", lambda: self.move(-1), "icon"), False, False, 0)
        self.add_all(row(self.clock), self.date, Gtk.Separator(), head)
        area = Gtk.EventBox(visible_window=False)
        area.add(self.grid)
        area.add_events(Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        area.connect("scroll-event", self.on_scroll)
        self.pack_start(area, False, False, 0)
        self.scrolled, self.today = 0.0, None
        self.tick()
        self.every(1000, self.tick)

    def tick(self):
        now = datetime.datetime.now()
        self.clock.set_text(now.strftime("%H:%M"))
        if now.date() != self.today:
            self.today = now.date()
            self.date.set_text("%s, %d %s · week %d" % (now.strftime("%A"), now.day, now.strftime("%B %Y"), now.isocalendar()[1]))
            self.go_today()
        return True

    def go_today(self):
        self.year, self.month = self.today.year, self.today.month
        self.fill()

    def move(self, step):
        n = self.year * 12 + self.month - 1 + step
        self.year, self.month = n // 12, n % 12 + 1
        self.fill()

    def on_scroll(self, _w, e):
        ok, _dx, dy = e.get_scroll_deltas()
        self.scrolled += dy if ok else {Gdk.ScrollDirection.UP: -1, Gdk.ScrollDirection.DOWN: 1}.get(e.direction, 0)
        if abs(self.scrolled) >= 1:
            self.move(1 if self.scrolled > 0 else -1)
            self.scrolled = 0.0
        return True

    def fill(self):
        self.month_btn.set_label("%s %d" % (calendar.month_name[self.month], self.year))
        clear(self.grid)
        for i, d in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
            self.grid.attach(label(d, "dim", "small", x=0.5), i, 0, 1, 1)
        first = datetime.date(self.year, self.month, 1)
        start = first - datetime.timedelta(days=first.weekday())
        for i in range(42):                              # hep 6 hafta: ay değişince panel zıplamaz
            d = start + datetime.timedelta(days=i)
            w = label(str(d.day), "day", x=0.5)
            mark(w, "other", d.month != self.month)
            mark(w, "weekend", d.month == self.month and i % 7 > 4)
            mark(w, "today", d == self.today)
            self.grid.attach(w, i % 7, i // 7 + 1, 1, 1)
        self.grid.show_all()


class Weather(Page):
    WIDTH = 380

    def build(self):
        self.state = weather.load()
        self.entry = Gtk.Entry(placeholder_text="Add a city…", hexpand=True)
        self.entry.connect("activate", lambda *_: self.search())
        self.results = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.places = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=6, column_spacing=4, row_spacing=4)
        self.now = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        chips = row(label("In the bar", "dim", "small"), spacing=6)
        for key, name in weather.FIELDS.items():
            chip = button(name, lambda k=key: self.toggle_field(k), "fill")
            mark(chip, "on", key in self.state["show"])
            chip.key = key
            chips.pack_start(chip, False, False, 0)
        self.chips = chips.get_children()[1:]
        self.add_all(self.places, self.now, Gtk.Separator(), chips,
                     row(self.entry, button("󰍉", self.search, "fill", "icon"), expand=self.entry), self.results)
        self.now.pack_start(label("Loading…", "dim"), False, False, 0)
        self.fill_places()
        self.fetch()

    def save(self):
        weather.save(self.state)
        spawn("pkill", "-RTMIN+11", "-x", "waybar")

    def toggle_field(self, key):
        self.state["show"] = [k for k in weather.FIELDS if (k in self.state["show"]) != (k == key)]
        for c in self.chips:
            mark(c, "on", c.key in self.state["show"])
        self.save()

    def fill_places(self):
        clear(self.places)
        many = len(self.state["places"]) > 1
        for i, p in enumerate(self.state["places"]):
            here = i == self.state["current"]
            b = button(p["name"], lambda i=i: self.select(i), "fill", "city")
            mark(b, "on", here)
            self.places.add(self.with_cross(b, lambda i=i: self.remove_place(i), here) if many else b)
        self.places.show_all()

    @staticmethod
    def with_cross(chip, on_remove, light):
        """Silme çarpısı yalnız fare şehrin üstündeyken görünür; yeri hazırdır, düğme genişlemez."""
        cross = button("󰅖", on_remove, "cross", halign=Gtk.Align.END, valign=Gtk.Align.CENTER, opacity=0)
        mark(cross, "on", light)
        over, area = Gtk.Overlay(), Gtk.EventBox()
        over.add(chip)
        over.add_overlay(cross)
        area.add(over)
        area.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        area.connect("enter-notify-event", lambda *_: cross.set_opacity(1))
        area.connect("leave-notify-event", lambda _w, e: e.detail == Gdk.NotifyType.INFERIOR or cross.set_opacity(0))
        return area

    def select(self, i):
        self.state["current"] = i
        self.save(); self.fill_places(); self.fetch()

    def remove_place(self, i):
        del self.state["places"][i]
        cur = self.state["current"]
        self.state["current"] = min(cur - (i < cur), len(self.state["places"]) - 1)
        self.save(); self.fill_places(); self.fetch()

    def search(self):
        text = self.entry.get_text().strip()
        if len(text) > 1:
            self.message("Searching…")
            self.later(lambda: weather.search(text), self.show_results)

    def message(self, text):
        clear(self.results)
        self.results.pack_start(label(text, "dim"), False, False, 0)
        self.results.show_all()
        self.panel.fit()

    def show_results(self, found):
        if isinstance(found, Exception):
            return self.message("No connection to the weather service")
        if not found:
            return self.message("No such city")
        clear(self.results)
        for p in found:
            b = button("", lambda p=p: self.add_place(p))
            b.remove(b.get_child())
            b.add(row(label(p["name"]), label(p["region"], "dim", "small", ellipsize=Pango.EllipsizeMode.END)))
            self.results.pack_start(b, False, False, 0)
        self.results.show_all()
        self.panel.fit()

    def add_place(self, place):
        places = self.state["places"]
        same = [i for i, p in enumerate(places) if (p["lat"], p["lon"]) == (place["lat"], place["lon"])]
        if not same:
            places.append(place)
        self.entry.set_text("")
        clear(self.results)
        self.select(same[0] if same else len(places) - 1)

    def fetch(self):
        place = self.state["places"][self.state["current"]]
        self.later(lambda: weather.forecast(place), lambda d: self.show_now(place, d))

    def show_now(self, place, data):
        if place != self.state["places"][self.state["current"]]:
            return                                       # bu arada başka şehir seçildi
        clear(self.now)
        if not data or isinstance(data, Exception):
            self.now.pack_start(label("No connection to the weather service", "dim"), False, False, 0)
        else:
            c, h, d = data["current"], data["hourly"], data["daily"]
            icon, text = weather.describe(c["weather_code"], c["is_day"])
            facts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
            facts.pack_start(label(text, "head"), False, False, 0)
            facts.pack_start(label("Feels %d° · 󰖎 %d%% · 󰖝 %d km/h" % (round(c["apparent_temperature"]), c["relative_humidity_2m"],
                                                                         round(c["wind_speed_10m"])), "dim", "small"), False, False, 0)
            self.now.pack_start(row(label(icon, "big"), label("%d°" % round(c["temperature_2m"]), "big"), facts, spacing=12), False, False, 0)
            hours = Gtk.Box(homogeneous=True)
            for i in list(weather.next_hours(data, 22))[::3]:
                hours.pack_start(self.column(h["time"][i][11:16], weather.describe(h["weather_code"][i], h["is_day"][i])[0],
                                             "%d°" % round(h["temperature_2m"][i]), h["precipitation_probability"][i]), True, True, 0)
            days = Gtk.Box(homogeneous=True)
            for i, day in enumerate(d["time"]):
                days.pack_start(self.column("Today" if i == 0 else datetime.date.fromisoformat(day).strftime("%a"),
                                            weather.describe(d["weather_code"][i])[0],
                                            "%d°/%d°" % (round(d["temperature_2m_max"][i]), round(d["temperature_2m_min"][i])),
                                            d["precipitation_probability_max"][i]), True, True, 0)
            for w in (hours, Gtk.Separator(), days):
                self.now.pack_start(w, False, False, 0)
        self.now.show_all()
        self.panel.fit()

    @staticmethod
    def column(top, icon, value, rain):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        for w in (label(top, "dim", "small", x=0.5), label(icon, "icon", x=0.5), label(value, "small", x=0.5),
                  label("󰖗 %d%%" % rain if rain else " ", "accent", "small", x=0.5)):
            box.pack_start(w, False, False, 0)
        return box


class Slider(Gtk.Box):
    """Simge (tıkla: sustur) + ad + kaydırıcı + yüzde. Komutlar sıraya girmez, yalnız son değer gönderilir."""
    def __init__(self, icon, name, top, command, on_icon=None, low=0):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.command, self.running, self.next = command, None, None
        self.icon = button(icon, on_icon or (lambda: None), "icon", valign=Gtk.Align.CENTER)
        self.value = label("", "dim", "small", x=1.0, width_chars=5)
        self.scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, low, top, 1)
        self.scale.set_draw_value(False)
        self.handler = self.scale.connect("value-changed", self.on_change)
        col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.name = label(name, "small", ellipsize=Pango.EllipsizeMode.END, max_width_chars=1, hexpand=True)
        col.pack_start(row(self.name, self.value, expand=self.name), False, False, 0)
        col.pack_start(self.scale, False, False, 0)
        self.pack_start(row(self.icon, col, expand=col), False, False, 0)

    def show_value(self, percent, icon=None, muted=False):
        if icon:
            self.icon.set_label(icon)
        mark(self.scale, "muted", muted)
        if not (self.running or self.scale.get_state_flags() & Gtk.StateFlags.ACTIVE):       # sürüklerken elden kaçmasın
            with GObjectBlock(self.scale, self.handler):
                self.scale.set_value(percent)
            self.value.set_text("%d%%" % percent)

    def on_change(self, scale):
        self.next = round(scale.get_value())
        self.value.set_text("%d%%" % self.next)
        if not self.running:
            self.send()

    def send(self):
        value, self.next = self.next, None
        self.running = True

        def done(_):
            self.running = None
            if self.next is not None:
                self.send()
        in_thread(lambda: output(*self.command(value)), done)


class GObjectBlock:
    def __init__(self, obj, handler):
        self.obj, self.handler = obj, handler

    def __enter__(self):
        self.obj.handler_block(self.handler)

    def __exit__(self, *_):
        self.obj.handler_unblock(self.handler)


class Levels(Page):
    WIDTH = 360

    def build(self):
        self.light = Slider("󰃠", "Brightness", 100, lambda v: ("brightnessctl", "-q", "-c", "backlight", "set", "%d%%" % v), low=1)
        self.out = Slider("󰕾", "Output", 150, lambda v: ("pactl", "set-sink-volume", "@DEFAULT_SINK@", "%d%%" % v),
                          lambda: self.act("set-sink-mute", "@DEFAULT_SINK@", "toggle"))
        self.mic = Slider("󰍬", "Microphone", 100, lambda v: ("pactl", "set-source-volume", "@DEFAULT_SOURCE@", "%d%%" % v),
                          lambda: self.act("set-source-mute", "@DEFAULT_SOURCE@", "toggle"))
        self.apps_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.sinks_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.apps, self.sinks, self.pending = {}, None, None
        self.add_all(self.light, self.out, self.mic, self.sinks_box, Gtk.Separator(), label("Apps", "dim", "small"), self.apps_box)
        self.refresh(first=True)
        try:                                             # ses değişince pactl haber verir; sürekli sorgu yok
            p = subprocess.Popen(["pactl", "subscribe"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"})
            self.procs.append(p)
            os.set_blocking(p.stdout.fileno(), False)
            self.watch = GLib.io_add_watch(p.stdout.fileno(), GLib.IO_IN | GLib.IO_HUP, self.on_event)
            self.timers.append(self.watch)
        except OSError:
            pass
        self.every(1000, self.read_light)

    def act(self, *args):
        self.later(lambda: output("pactl", *args), lambda _: self.refresh())      # çıkış değişince her zaman olay gelmiyor

    def on_event(self, fd, cond):
        try:
            data = os.read(fd, 65536)
        except BlockingIOError:
            return True
        if not data:
            self.every(2000, lambda: self.refresh() or True)          # ses sunucusu yeniden başladı: sorguyla devam et
            self.timers.remove(self.watch)
            return False
        if any(b"client" not in line for line in data.splitlines()) and not self.pending:
            self.pending = GLib.timeout_add(60, self.refresh_soon)
            self.timers.append(self.pending)
        return True

    def refresh_soon(self):
        self.timers.remove(self.pending)
        self.pending = None
        self.refresh()
        return False

    def read_light(self):
        d = next(iter(glob.glob("/sys/class/backlight/*")), None)
        if d:
            self.light.show_value(round(int(read(d + "/brightness", "0")) * 100 / int(read(d + "/max_brightness", "1"))))
        return True

    @staticmethod
    def query():
        info = json.loads(output("pactl", "-f", "json", "info") or "{}")
        return info, *(json.loads(output("pactl", "-f", "json", "list", kind) or "[]") for kind in ("sinks", "sources", "sink-inputs"))

    def refresh(self, first=False):
        if first:
            self.read_light()
            self.show_audio(self.query())
        else:
            self.later(self.query, self.show_audio)

    @staticmethod
    def percent(item):
        return max((int(c["value_percent"].rstrip("%")) for c in item["volume"].values()), default=0)

    def show_audio(self, result):
        if isinstance(result, Exception):
            return
        info, sinks, sources, streams = result
        for s in sinks:
            if s["name"] == info.get("default_sink_name"):
                self.out.show_value(self.percent(s), "󰝟" if s["mute"] else "󰕾", s["mute"])
        for s in sources:
            if s["name"] == info.get("default_source_name"):
                self.mic.show_value(self.percent(s), "󰍭" if s["mute"] else "󰍬", s["mute"])
        # Kablo takılı olmayan HDMI çıkışları listelenmez; tek çıkış varsa liste gerekmez
        usable = [s for s in sinks if not s.get("ports") or any(p.get("availability") != "not available" for p in s["ports"])]
        shown = [(s["name"], self.sink_name(s), s["name"] == info.get("default_sink_name")) for s in usable]
        if shown != self.sinks:
            self.sinks = shown
            clear(self.sinks_box)
            for name, text, here in shown if len(shown) > 1 else []:
                self.sinks_box.pack_start(line_button(("󰄬  " if here else "    ") + text, lambda n=name: self.act("set-default-sink", n),
                                                      "accent" if here else None), False, False, 0)
            self.sinks_box.show_all()
        ids = {s["index"] for s in streams}
        for gone in set(self.apps) - ids:
            self.apps.pop(gone).destroy()
        for s in streams:
            i, p = s["index"], s["properties"]
            app, title = self.app_name(p), p.get("media.name", "")
            if i not in self.apps:
                self.apps[i] = AppSlider(i, self)
                self.apps_box.pack_start(self.apps[i], False, False, 0)
            self.apps[i].name.set_text(app if title in ("", app, "Playback", "audio stream") else "%s — %s" % (app, title))
            self.apps[i].show_value(self.percent(s), "󰝟" if s["mute"] else "󰕾", s["mute"])
            self.apps[i].show_outputs([x[:2] for x in shown], next((k["name"] for k in sinks if k["index"] == s["sink"]), None))
        for w in self.apps_box.get_children():
            if isinstance(w, Gtk.Label):
                w.destroy()
        if not self.apps:
            self.apps_box.pack_start(label("No app is playing sound", "dim"), False, False, 0)
        self.apps_box.show_all()
        self.panel.fit()

    @staticmethod
    def app_name(p):
        """Spotify klipli şarkıda, Electron uygulamaları her zaman "Chromium" adını verir; gerçek ad program dosyasındadır."""
        name, binary = p.get("application.name") or p.get("media.name") or "Unknown", p.get("application.process.binary", "")
        return binary.capitalize() if name.startswith("Chromium") and binary and "chrom" not in binary.lower() else name

    @staticmethod
    def sink_name(s):
        port = next((p for p in s.get("ports", []) if p["name"] == s.get("active_port")), None)
        nick = s.get("properties", {}).get("node.nick") or s["description"]
        return "%s (%s)" % (port["description"], nick) if port and port["description"] not in nick else nick


class AppSlider(Slider):
    """Uygulamanın sesi; birden fazla çıkış varsa altında çıkış seçimi de olur."""
    def __init__(self, stream, page):
        i = str(stream)
        super().__init__("󰕾", "", 150, lambda v: ("pactl", "set-sink-input-volume", i, "%d%%" % v),
                         lambda: page.act("set-sink-input-mute", i, "toggle"))
        self.move, self.page, self.shown, self.open = (lambda sink: page.act("move-sink-input", i, sink)), page, None, False
        self.choice = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, margin_start=34)
        self.pack_start(self.choice, False, False, 0)

    def show_outputs(self, sinks, here):
        """sinks: [(ad, metin)], here: uygulamanın şu anki çıkışı"""
        if (sinks, here, self.open) == self.shown:
            return
        self.shown = sinks, here, self.open
        clear(self.choice)
        if len(sinks) > 1:
            text = dict(sinks).get(here, "Other output")
            self.choice.pack_start(line_button("󰓃  %s  %s" % (text, "󰅃" if self.open else "󰅀"), self.flip, "dim"), False, False, 0)
            for name, text in sinks if self.open else []:
                self.choice.pack_start(line_button(("󰄬  " if name == here else "    ") + text, lambda n=name: self.pick(n),
                                                   "accent" if name == here else None), False, False, 0)
        self.choice.show_all()

    def flip(self):
        self.open = not self.open
        self.show_outputs(*self.shown[:2])
        self.page.panel.fit()

    def pick(self, sink):
        self.move(sink)
        self.flip()


def line_button(text, on_click, cls=None):
    b = button(text, on_click)
    b.get_child().set_xalign(0)
    b.get_child().set_ellipsize(Pango.EllipsizeMode.END)
    b.get_child().get_style_context().add_class("small")
    if cls:
        mark(b.get_child(), cls, True)
    return b


class Meter:
    """Son 60 saniyenin işlemci, bellek ve ağ ölçümleri. Panel kapalıyken de ölçer; grafikler dolu açılır."""
    def __init__(self):
        self.cpu, self.mem, self.down, self.up = (deque(maxlen=60) for _ in range(4))
        self.memory, self.dev, self.bytes = {}, None, [0, 0]
        self.old_cpu, self.old_net, self.listener = None, None, None
        self.sample()
        GLib.timeout_add(1000, self.sample)

    def sample(self):
        v = [int(x) for x in read("/proc/stat").split("\n", 1)[0].split()[1:9]]
        total, idle = sum(v), v[3] + v[4]
        if self.old_cpu and total > self.old_cpu[0]:
            self.cpu.append(100 * (1 - (idle - self.old_cpu[1]) / (total - self.old_cpu[0])))
        self.old_cpu = total, idle
        self.memory = m = {k: int(x.split()[0]) / 1048576 for k, x in (line.split(":") for line in read("/proc/meminfo").splitlines())}
        self.mem.append(100 * (1 - m["MemAvailable"] / m["MemTotal"]))
        # Hız, varsayılan yolun geçtiği ağ kartından okunur
        routes = [r.split() for r in read("/proc/net/route").splitlines()[1:]]
        self.dev = min((r for r in routes if r[1] == "00000000"), key=lambda r: int(r[6]), default=[None])[0]
        self.bytes = [int(read("/sys/class/net/%s/statistics/%s_bytes" % (self.dev, k), "0")) for k in ("rx", "tx")] if self.dev else [0, 0]
        now = GLib.get_monotonic_time() / 1e6
        same = self.old_net and self.old_net[0] == self.dev and now > self.old_net[1]
        for data, new, i in ((self.down, self.bytes[0], 0), (self.up, self.bytes[1], 1)):
            data.append(max(0, new - self.old_net[2][i]) / (now - self.old_net[1]) if same else 0)
        self.old_net = self.dev, now, self.bytes
        if self.listener and self.listener.alive:
            self.listener.update()
        else:
            self.listener = None
        return True


class Graph(Gtk.DrawingArea):
    def __init__(self, colour, data):
        super().__init__()
        self.set_size_request(-1, 46)
        self.data, self.colour, self.top = data, colour, 100
        self.connect("draw", self.on_draw)

    def on_draw(self, _w, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        cr.set_source_rgb(0.16, 0.16, 0.16)
        rounded(cr, 0, 0, w, h, 8)
        cr.fill_preserve()
        cr.clip()
        if len(self.data) < 2:
            return
        step = w / (self.data.maxlen - 1)
        pts = [(w - (len(self.data) - 1 - i) * step, h - 2 - v / self.top * (h - 6)) for i, v in enumerate(self.data)]
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        line = cr.copy_path()
        cr.line_to(w, h); cr.line_to(pts[0][0], h); cr.close_path()
        cr.set_source_rgba(*self.colour, 0.18)
        cr.fill()
        cr.append_path(line)
        cr.set_source_rgb(*self.colour)
        cr.set_line_width(1.6)
        cr.stroke()


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


class System(Page):
    WIDTH = 360
    SENSORS = {"coretemp": "CPU", "k10temp": "CPU", "nvme": "SSD", "iwlwifi_1": "Wi-Fi", "amdgpu": "GPU", "acpitz": "Board"}

    def build(self):
        accent = rgb(self.panel.colours[0])
        self.cpu_value, self.mem_value = label("", "head", x=1.0), label("", "head", x=1.0)
        self.cpu_graph, self.mem_graph = Graph(accent, self.panel.meter.cpu), Graph(rgb(self.panel.colours[1]), self.panel.meter.mem)
        self.temps = Gtk.Grid(column_homogeneous=True, column_spacing=8, row_spacing=6)
        self.top = Gtk.Grid(column_spacing=12, row_spacing=4)
        for name, value, graph in (("CPU", self.cpu_value, self.cpu_graph), ("Memory", self.mem_value, self.mem_graph)):
            t = label(name, "dim")
            self.add_all(row(t, value, expand=t), graph)
        self.add_all(self.temps, Gtk.Separator(), self.top, button("Open btop", self.btop, "fill"))
        self.procs_old = {}
        self.ticks = os.sysconf("SC_CLK_TCK")
        self.update()
        self.panel.meter.listener = self
        GLib.timeout_add(300, lambda: self.alive and self.show_top() and False)      # uygulama yüzdeleri iki ölçüm ister

    def btop(self):
        spawn("ghostty", "-e", "btop")
        self.panel.close()

    def update(self):
        meter = self.panel.meter
        mem = meter.memory
        self.cpu_value.set_text("%d%%" % meter.cpu[-1] if meter.cpu else "")
        swap = mem["SwapTotal"] - mem["SwapFree"]
        self.mem_value.set_text("%.1f / %.0f GB%s" % (mem["MemTotal"] - mem["MemAvailable"], mem["MemTotal"], " · swap %.1f" % swap if swap >= 0.1 else ""))
        self.cpu_graph.queue_draw()
        self.mem_graph.queue_draw()
        self.show_temps()
        self.show_top()

    def show_temps(self):
        found = {}
        for d in glob.glob("/sys/class/hwmon/hwmon*"):
            name = self.SENSORS.get(read(d + "/name"))
            values = [int(read(f, "0") or 0) // 1000 for f in glob.glob(d + "/temp*_input")] if name else []
            if values:
                found[name] = max(values + [found.get(name, 0)])
            for f in glob.glob(d + "/fan*_input"):
                if int(read(f, "0") or 0) > 0:
                    found["Fan"] = int(read(f))
        clear(self.temps)
        for i, (name, v) in enumerate(sorted(found.items())):
            value = label("%d rpm" % v if name == "Fan" else "%d°C" % v, "head", x=0.5)
            mark(value, "hot", name != "Fan" and v >= 85)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            box.pack_start(value, False, False, 0)
            box.pack_start(label(name, "dim", "small", x=0.5), False, False, 0)
            self.temps.attach(box, i % 4, i // 4, 1, 1)
        self.temps.show_all()

    def show_top(self):
        now, rows, stamp = {}, {}, GLib.get_monotonic_time() / 1e6
        for f in glob.glob("/proc/[0-9]*/stat"):
            s = read(f)
            if not s:
                continue
            name, rest = s[s.index("(") + 1:s.rindex(")")], s[s.rindex(")") + 2:].split()
            pid, busy, rss = f.split("/")[2], int(rest[11]) + int(rest[12]), int(rest[21]) * 4096
            now[pid] = busy
            cpu, mem = rows.get(name, (0, 0))
            rows[name] = (cpu + max(0, busy - self.procs_old.get(pid, busy)), mem + rss)
        span = stamp - getattr(self, "stamp", stamp)
        self.procs_old, self.stamp = now, stamp
        clear(self.top)
        order = sorted(rows.items(), key=lambda r: (r[1][0], r[1][1]), reverse=True)[:5]
        for i, (name, (busy, rss)) in enumerate(order):
            self.top.attach(label(name, "small", hexpand=True, ellipsize=Pango.EllipsizeMode.END), 0, i, 1, 1)
            self.top.attach(label("%d%%" % (100 * busy / self.ticks / span if span else 0), "accent", "small", x=1.0, width_chars=5), 1, i, 1, 1)
            self.top.attach(label("%d MB" % (rss / 1048576), "dim", "small", x=1.0, width_chars=8), 2, i, 1, 1)
        self.top.show_all()


class Network(Page):
    WIDTH = 360
    DOWN, UP = "a6e3a1", "f38ba8"                         # çubuktaki oklarla aynı

    def build(self):
        self.title, self.info = label("", "head", ellipsize=Pango.EllipsizeMode.END), label("", "dim", "small")
        self.switch = button("Wi-Fi", self.toggle_radio, "fill", valign=Gtk.Align.CENTER)
        names = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        names.pack_start(self.title, False, False, 0)
        names.pack_start(self.info, False, False, 0)
        self.add_all(row(names, self.switch, expand=names))
        self.graphs = []
        both = Gtk.Box(homogeneous=True, spacing=10)
        for icon, colour, data in (("󰇚", self.DOWN, self.panel.meter.down), ("󰕒", self.UP, self.panel.meter.up)):
            value, graph, box = label("", "head"), Graph(rgb(colour), data), Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            mark_icon = label("")
            mark_icon.set_markup('<span foreground="#%s">%s</span>' % (colour, icon))
            total = label("", "dim", "small", x=1.0)
            box.pack_start(row(mark_icon, value, spacing=6), False, False, 0)
            box.pack_start(graph, False, False, 0)
            box.pack_start(total, False, False, 0)
            both.pack_start(box, True, True, 0)
            self.graphs.append((value, graph, total))
        self.list, self.message = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2), label("", "dim", "small", wrap=True, max_width_chars=1, hexpand=True)
        self.copy = button("󰆏  Copy IP", self.copy_ip, "fill")
        actions = Gtk.Box(homogeneous=True, spacing=6)
        for b in (self.copy, button("󰒓  Connections", self.editor, "fill")):
            actions.pack_start(b, True, True, 0)
        self.add_all(both, Gtk.Separator(), self.list, self.message, actions)
        self.ip, self.radio, self.asking, self.busy, self.shown = "", True, None, False, None
        self.update()
        self.panel.meter.listener = self
        self.look()
        self.every(5000, lambda: self.look() or True)
        self.later(lambda: nmcli("dev", "wifi", "rescan"), lambda _: self.look())

    def update(self):
        for (value, graph, total), new in zip(self.graphs, self.panel.meter.bytes):
            value.set_text(speed(graph.data[-1]))
            graph.top = max(max(graph.data), 50_000)
            graph.queue_draw()
            total.set_text("%.1f GB since boot" % (new / 1e9) if new >= 1e8 else "%.0f MB since boot" % (new / 1e6))

    @staticmethod
    def query():
        radio = nmcli("radio", "wifi")[1] == "enabled"
        saved, active = {}, None
        for line in nmcli("-t", "-f", "UUID,TYPE,DEVICE,NAME", "con", "show")[1].splitlines():
            uuid, kind, dev, name = fields(line)
            if kind == "802-11-wireless":
                ssid = nmcli("-g", "802-11-wireless.ssid", "con", "show", uuid)[1]
                saved[ssid] = uuid
            if dev and kind in ("802-11-wireless", "802-3-ethernet"):
                active = {"wifi": kind == "802-11-wireless", "name": name, "dev": dev, "uuid": uuid}
        found = {}
        for line in nmcli("-t", "-f", "IN-USE,SIGNAL,SECURITY,FREQ,SSID", "dev", "wifi", "list", "--rescan", "no")[1].splitlines() if radio else []:
            use, signal, security, freq, ssid = fields(line)
            old = found.get(ssid)
            if ssid and (not old or use == "*" or (int(signal) > old["signal"] and not old["use"])):       # aynı ağın güçlü noktası
                found[ssid] = {"ssid": ssid, "use": use == "*", "signal": int(signal), "security": security, "freq": int(freq.split()[0])}
        ip = ""
        if active:
            ip = nmcli("-g", "IP4.ADDRESS", "dev", "show", active["dev"])[1].split("/")[0]
        nets = sorted(found.values(), key=lambda n: (not n["use"], n["ssid"] not in saved, -n["signal"]))[:8]
        return radio, saved, active, ip, nets

    def look(self):
        self.later(self.query, self.show_state)

    def show_state(self, state):
        if isinstance(state, Exception):
            return
        self.radio, self.saved, active, self.ip, nets = state
        mark(self.switch, "on", self.radio)
        self.switch.set_label("Wi-Fi on" if self.radio else "Wi-Fi off")
        here = next((n for n in nets if n["use"]), None)
        if active:
            self.title.set_text(here["ssid"] if here and active["wifi"] else "Ethernet" if not active["wifi"] else active["name"])
            facts = [self.ip or "no IP"]
            if here and active["wifi"]:
                facts += ["%d%%" % here["signal"], "%s GHz" % ("2.4" if here["freq"] < 3000 else "5" if here["freq"] < 5925 else "6")]
            self.info.set_text(" · ".join(facts))
        else:
            self.title.set_text("Not connected")
            self.info.set_text("Pick a network below" if self.radio else "Wi-Fi is off")
        self.copy.set_sensitive(bool(self.ip))
        rows = [(n["ssid"], n["use"], self.bars(n["signal"]), n["security"], n["ssid"] in self.saved) for n in nets]
        if rows != self.shown and not self.asking:        # parola yazılırken liste yeniden kurulmaz
            self.shown = rows
            clear(self.list)
            for ssid, use, icon, security, known in rows:
                self.list.pack_start(self.net_row(ssid, use, icon, security, known), False, False, 0)
            self.list.show_all()
        self.panel.fit()

    @staticmethod
    def bars(signal):
        """Çubuktaki simge ve eşiklerle aynı (waybar/config, "states")"""
        return "nm-signal-%s" % ("00", "25", "50", "75", "100")[min(signal // 20, 4)]

    def net_row(self, ssid, use, icon, security, known):
        name = label(ssid, ellipsize=Pango.EllipsizeMode.END, max_width_chars=1, hexpand=True)
        mark(name, "accent", use)
        note = label("disconnect" if use else "saved" if known else "󰌾" if security else "open", "dim", "small", x=1.0)
        b = button("", lambda: self.pick(ssid, use, security, known))
        b.remove(b.get_child())
        b.add(row(Gtk.Image(icon_name=icon, pixel_size=16), name, note, expand=name))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.pack_start(b, False, False, 0)
        box.ssid = ssid
        return box

    def pick(self, ssid, use, security, known):
        if self.busy:
            return
        self.stop_asking()
        if use:
            self.run("Disconnecting…", lambda: nmcli("con", "down", self.saved[ssid], timeout=20) if ssid in self.saved else (False, "Not saved"))
        elif known:
            self.run("Connecting to %s…" % ssid, lambda: nmcli("--wait", "30", "con", "up", self.saved[ssid], timeout=40))
        elif "802.1X" in security:                        # kurumsal ağ: kullanıcı adı ve sertifika ister
            self.editor()
        elif security:
            self.ask(ssid)
        else:
            self.join(ssid)

    def ask(self, ssid):
        box = next(b for b in self.list.get_children() if b.ssid == ssid)
        entry = Gtk.Entry(placeholder_text="Password", visibility=False, input_purpose=Gtk.InputPurpose.PASSWORD, hexpand=True)
        go = lambda *_: len(entry.get_text()) >= 8 and self.join(ssid, entry.get_text())
        entry.connect("activate", go)
        self.asking = row(entry, button("Connect", go, "fill"), expand=entry)
        box.pack_start(self.asking, False, False, 0)
        box.show_all()
        entry.grab_focus()
        self.panel.fit()

    def stop_asking(self):
        if self.asking:
            self.asking.destroy()
            self.asking = None

    def join(self, ssid, password=None):
        def work():
            ok, text = nmcli("--wait", "30", "dev", "wifi", "connect", ssid, *(["password", password] if password else []), timeout=45)
            if not ok:                                    # yanlış parolayla kaydedilen bağlantı kalmasın
                nmcli("con", "delete", "id", ssid)
            return ok, text
        self.stop_asking()
        self.run("Connecting to %s…" % ssid, work)

    def run(self, text, work):
        self.busy = True
        self.say(text)

        def done(result):
            self.busy = False
            ok, why = (False, str(result)) if isinstance(result, Exception) else result
            if "Secrets were required" in why or "802-11-wireless-security" in why:
                why = "Wrong password"
            self.say("" if ok else why.replace("Error: ", "").splitlines()[0] if why else "Failed")
            self.shown = None
            self.look()
        self.later(work, done)

    def say(self, text):
        self.message.set_text(text)
        self.panel.fit()

    def toggle_radio(self):
        if not self.busy:
            on = not self.radio
            self.run("Turning Wi-Fi %s…" % ("on" if on else "off"), lambda: nmcli("radio", "wifi", "on" if on else "off"))

    def copy_ip(self):
        spawn("wl-copy", self.ip)
        self.say("Copied %s" % self.ip)

    def editor(self):
        spawn("nm-connection-editor")
        self.panel.close()


class Power(Page):
    WIDTH = 330
    PROFILES = (("power-saver", "󰾆  Saver"), ("balanced", "󰾅  Balanced"), ("performance", "󰓅  Performance"))

    def build(self):
        self.level, self.status = label("", "big"), label("", "dim")
        self.facts = label("", "dim", "small")
        self.buttons = {}
        modes = Gtk.Box(spacing=6)
        for key, text in self.PROFILES:
            self.buttons[key] = button(text, lambda k=key: self.set_profile(k), "fill")
            modes.pack_start(self.buttons[key], True, True, 0)
        self.status.set_valign(Gtk.Align.CENTER)
        self.add_all(row(self.level, self.status, spacing=14), self.facts, Gtk.Separator(), label("Power profile", "dim", "small"), modes)
        self.update()
        self.every(2000, self.update)

    def set_profile(self, key):
        def done(_):
            spawn("pkill", "-RTMIN+8", "-x", "waybar")
            self.update()
        self.later(lambda: output("powerprofilesctl", "set", key), done)

    def update(self):
        bat = next(iter(sorted(glob.glob("/sys/class/power_supply/BAT*"))), None)
        if bat:
            num = lambda k: int(read("%s/%s" % (bat, k), "0") or 0)
            status, power = read(bat + "/status"), num("power_now")
            left = num("energy_now") if status == "Discharging" else num("energy_full") - num("energy_now")
            text = {"Not charging": "Plugged in"}.get(status, status)
            if power and status in ("Charging", "Discharging"):
                minutes = left * 60 // power
                text += " · %d h %02d min %s" % (minutes // 60, minutes % 60, "left" if status == "Discharging" else "to full")
            self.level.set_text("%d%%" % num("capacity"))
            self.status.set_text(text)
            health = 100 * num("energy_full") / num("energy_full_design") if num("energy_full_design") else 0
            self.facts.set_text(" · ".join(x for x in ("%.1f W" % (power / 1e6) if power else "", "health %d%%" % min(health, 100) if health else "",
                                                       "%d cycles" % num("cycle_count") if num("cycle_count") else "") if x))

        def show(current):
            for key, b in self.buttons.items():
                mark(b, "on", key == current)
        self.later(lambda: output("powerprofilesctl", "get").strip(), show)
        return True


PAGES = dict(zip(NAMES, (Media, Calendar, Weather, Levels, System, Network, Power)))


# ── yüzen kapak ──────────────────────────────────────────────────────────
class Cover(PlayerLink, Gtk.Window):
    """Ekranda yüzen albüm kapağı. Sürükle: taşı (öbür ekranlara da) · tekerlek: boyut · üstüne gelince: düğmeler (göz onları gizler) · çubuğa döndürme: üstündeyken Meta+C ya da oynatıcıdaki iğne."""
    STATE = os.path.join(os.path.dirname(weather.STATE), "cover.json")
    LOW, HIGH, EDGE = 110, 420, 8                         # en küçük, en büyük, ekran kenarı payı

    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.on, self.x, self.y, self.size, self.bare = False, None, None, 190, False      # bare: düğmeler gizli
        self.monitor = None                               # ekranın adı; x, y o ekrana göredir
        try:
            with open(self.STATE) as f:
                d = json.load(f)
            self.on, self.x, self.y, self.size = bool(d["on"]), d["x"], d["y"], min(max(int(d["size"]), self.LOW), self.HIGH)
            self.bare, self.monitor = bool(d.get("bare")), d.get("monitor")
        except (OSError, ValueError, KeyError, TypeError):
            pass
        # Katman tek ekrana aittir ve sürüklerken ekran değiştirirse fareyi bırakır. Bu yüzden sürükleme öbür ekrandayken
        # orada ikiz pencere görünür, asıl pencere saydam kalıp fareyi tutar; düğme bırakılınca asıl pencere oraya geçer.
        self.twin = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        for w in (self, self.twin):
            w.set_app_paintable(True)
            w.set_visual(self.get_screen().get_rgba_visual())
            GtkLayerShell.init_for_window(w)
            GtkLayerShell.set_namespace(w, "waybar-cover")
            GtkLayerShell.set_layer(w, GtkLayerShell.Layer.TOP)
            GtkLayerShell.set_exclusive_zone(w, -1)
            for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.LEFT):
                GtkLayerShell.set_anchor(w, edge, True)
            w.connect("delete-event", lambda w, _e: w.hide() or True)      # ekran çıkarılınca pencere yok olmasın
        self.twin.connect("draw", self.on_draw)
        self.shown = self.away = None                     # shown: asıl pencerenin ekranı · away: ikizin ekranı
        self.art_url = self.source = self.picture = self.grab = self.timer = self.saving = None
        self.hover, self.text, self.aim = False, ("", ""), None      # aim: farenin üstünde durduğu düğme
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.SCROLL_MASK
                        | Gdk.EventMask.SMOOTH_SCROLL_MASK | Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.connect("draw", self.on_draw)
        self.connect("button-press-event", self.on_press)
        self.connect("motion-notify-event", self.on_motion)
        self.connect("button-release-event", self.on_release)
        self.connect("scroll-event", self.on_scroll)
        self.connect("enter-notify-event", lambda *_: self.set_hover(True))
        self.connect("leave-notify-event", lambda *_: self.grab or self.set_hover(False))
        self.watch()
        if self.on:
            self.switch(True)

    def watch(self):
        """Scratchpad açılıp kapanınca beklemeden gizlenir ya da geri gelir (Hyprland olay soketi)."""
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            s.connect("%s/hypr/%s/.socket2.sock" % (os.environ["XDG_RUNTIME_DIR"], os.environ["HYPRLAND_INSTANCE_SIGNATURE"]))
        except (OSError, KeyError):
            return                                        # tick yine de saniyede bir bakar
        s.setblocking(False)

        def on_event(*_):
            try:
                data = s.recv(65536)
            except BlockingIOError:
                return True
            except OSError:
                return False
            if b"activespecial" in data and self.on:
                self.tick()
            return bool(data)
        GLib.io_add_watch(s.fileno(), GLib.IO_IN | GLib.IO_HUP, on_event)

    def switch(self, on):
        self.on = on
        if on and not self.timer:
            self.tick()
            self.timer = GLib.timeout_add(1000, self.tick)
        elif not on:
            if self.timer:
                GLib.source_remove(self.timer)
                self.timer = None
            self.hover = False
            self.vanish()
        self.save()

    def vanish(self):
        self.grab = self.away = None
        self.twin.hide()
        self.hide()

    def save(self):
        weather.write_json(self.STATE, {"on": self.on, "x": self.x, "y": self.y, "monitor": self.monitor, "size": self.size, "bare": self.bare})

    @staticmethod
    def video_open():
        """Spotify'ın klip penceresi (rules.lua yüzdürür) açık mı?"""
        try:
            return any(c["title"] == "Spotify MiniPlayer" for c in hypr("clients"))
        except (OSError, ValueError, KeyError):
            return False

    @staticmethod
    def scratchpad_open():
        """Bir ekranda scratchpad (Meta+S) açık mı?"""
        try:
            return any(m["specialWorkspace"]["name"] for m in hypr("monitors"))
        except (OSError, ValueError, KeyError):
            return False

    def tick(self):
        """Oynatıcı kapalıysa, klip penceresi ya da scratchpad açıksa kapak gizlenir, sonra geri gelir."""
        if self.scratchpad_open() or self.video_open() or not self.link() or self.player.props.playback_status == Playerctl.PlaybackStatus.STOPPED or not self.do("get_title"):
            self.vanish()
            return True
        text = self.do("get_title") or "", self.do("get_artist") or ""
        art = self.art_link()
        if text != self.text or self.playing != getattr(self, "was_playing", None):
            self.text, self.was_playing = text, self.playing
            self.queue_draw()
        if art != self.art_url:
            self.art_url = art
            if art:
                in_thread(lambda: self.load_art(art), lambda pb: self.show_art(art, pb))
            else:
                self.source = self.picture = None
                self.queue_draw()
        if not self.grab and (not self.get_visible() or self.shown != self.home()["name"]):
            self.place()
            self.show()
        return True

    def home(self):
        """Kapağın ekranı; o ekran takılı değilse odaktaki ekran (ad saklanır, ekran geri gelince kapak döner)"""
        found = hypr("monitors")
        return next((m for m in found if m["name"] == self.monitor), None) or next((m for m in found if m["focused"]), found[0])

    def show_art(self, url, pixbuf):
        if url == self.art_url:
            self.source = pixbuf if isinstance(pixbuf, GdkPixbuf.Pixbuf) else None
            self.fit_picture()

    def fit_picture(self):
        self.picture = self.source.scale_simple(self.size, self.size, GdkPixbuf.InterpType.BILINEAR) if self.source else None
        self.queue_draw()

    def place(self, window=None, mon=None):
        """Ekranın içinde tutar; ilk açılışta sağ alt köşe."""
        window, mon = window or self, mon or self.home()
        width, height = monitor_size(mon)
        if self.monitor is None:
            self.monitor = mon["name"]
        if self.x is None:
            self.x, self.y = width - self.size - 28, height - self.size - 28
        self.x = int(min(max(self.x, self.EDGE), width - self.size - self.EDGE))
        self.y = int(min(max(self.y, self.EDGE), height - self.size - self.EDGE))
        window.set_size_request(self.size, self.size)
        window.resize(self.size, self.size)
        GtkLayerShell.set_margin(window, GtkLayerShell.Edge.LEFT, self.x)
        GtkLayerShell.set_margin(window, GtkLayerShell.Edge.TOP, self.y)
        if window is self and self.shown != mon["name"]:
            self.shown = mon["name"]
            set_monitor(self, mon)

    def drag(self, c):
        """Kapağı farenin olduğu ekrana taşır."""
        mon = next((m for m in self.screens if inside(m, c)), None)
        if not mon:
            return                                        # ekranlar arası boşluk
        self.x, self.y = c["x"] - self.grab[0] - mon["x"], c["y"] - self.grab[1] - mon["y"]
        self.monitor = mon["name"]
        away = mon["name"] if mon["name"] != self.shown else None
        if not away:
            self.place(self, mon)
            self.twin.hide()
        else:
            self.place(self.twin, mon)
            if away != self.away:
                set_monitor(self.twin, mon)
                self.twin.show()
        if away != self.away:
            self.away = away
            self.queue_draw()

    def drop(self):
        self.grab = None
        if self.away:
            self.away, self.hover = None, False
            self.place()
            GLib.timeout_add(200, lambda: self.away or self.twin.hide())      # asıl pencere görününce ikiz kalkar
        self.save()

    def set_hover(self, on):
        self.hover = on
        if not on:
            self.set_aim(None)
        self.queue_draw()

    # ── fare ─────────────────────────────────────────────────────────────
    def keys(self):
        """[(ad, x, y, yarıçap)]"""
        s = self.size
        r = min(max(s * 0.055, 9), 14)
        y, gap = s - r - 12, r * 3.4
        eye = [("eye", s - 18, 18, 10)]
        return eye if self.bare else eye + [("previous", s / 2 - gap, y, r), ("play_pause", s / 2, y, r * 1.15), ("next", s / 2 + gap, y, r)]

    def key_at(self, x, y):
        return next((k[0] for k in self.keys() if math.hypot(x - k[1], y - k[2]) <= k[3] + 5), None)

    def set_aim(self, name):
        if name != self.aim:
            self.aim, self.accent = name, rgb(border_colours()[0])       # fare üstündeki simge kenarlık renginde
            if self.get_window():
                self.get_window().set_cursor(Gdk.Cursor.new_from_name(self.get_display(), "pointer") if name else None)
            self.queue_draw()

    def on_press(self, _w, e):
        if e.button != 1:
            return True
        name = self.key_at(e.x, e.y)
        if name:
            if name == "eye":
                self.bare = not self.bare
                self.save()
                self.queue_draw()
            else:
                self.do(name)
                GLib.timeout_add(150, lambda: self.tick() and False)
            return True
        c = hypr("cursorpos")                             # pencere kendisi de hareket eder: ekran konumu gerekir
        self.screens, home = hypr("monitors"), self.home()
        self.grab = c["x"] - home["x"] - self.x, c["y"] - home["y"] - self.y
        return True

    def on_motion(self, _w, e):
        if not self.grab:
            self.set_aim(self.key_at(e.x, e.y))
        else:
            self.drag(hypr("cursorpos"))
        return True

    def on_release(self, _w, _e):
        if self.grab:
            self.drop()
        return True

    def on_scroll(self, _w, e):
        ok, _dx, dy = e.get_scroll_deltas()
        step = -dy if ok else {Gdk.ScrollDirection.UP: 1, Gdk.ScrollDirection.DOWN: -1}.get(e.direction, 0)
        new = int(min(max(self.size + step * 14, self.LOW), self.HIGH))
        if not self.grab and new != self.size:
            self.x, self.y = self.x - (new - self.size) // 2, self.y - (new - self.size) // 2      # ortasından büyür
            self.size = new
            self.place()
            self.fit_picture()
            if self.saving:
                GLib.source_remove(self.saving)
            self.saving = GLib.timeout_add(500, self.save_later)
        return True

    def save_later(self):
        self.saving = None
        self.save()
        return False

    # ── çizim ────────────────────────────────────────────────────────────
    def on_draw(self, w, cr):
        s = self.size
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()
        if w is self and self.away:
            return True                                   # kapak şimdi ikiz pencerede
        cr.set_operator(cairo.OPERATOR_OVER)
        rounded(cr, 0, 0, s, s, 14)
        cr.clip()
        cr.set_source_rgb(*(v / 255 for v in BG))
        cr.paint()
        if self.picture:
            Gdk.cairo_set_source_pixbuf(cr, self.picture, 0, 0)
            cr.paint()
        if not self.hover:
            return True
        if not self.bare:
            shade = cairo.LinearGradient(0, 0, 0, s)
            for at, alpha in ((0, 0.6), (0.35, 0.1), (0.65, 0.1), (1, 0.7)):
                shade.add_color_stop_rgba(at, 0, 0, 0, alpha)
            cr.set_source(shade)
            cr.paint()
            self.write(cr, self.text[0], 12, 9, 13, s - 48, 1)
            self.write(cr, self.text[1], 12, 28, 11, s - 24, 0.75)
        icons = {"previous": "󰒮", "play_pause": "󰏤" if self.playing else "󰐊", "next": "󰒭", "eye": "󰈈" if self.bare else "󰈉"}
        for name, x, y, r in self.keys():
            self.write(cr, icons[name], x, y, 14 if name == "eye" else r * 1.7, None, 1, self.accent if name == self.aim else (1, 1, 1))
        return True

    @staticmethod
    def write(cr, text, x, y, px, width, alpha, colour=(1, 1, 1)):
        """width verilirse sola yaslı ve kısaltılmış yazı, verilmezse (x, y) ortalı simge"""
        lay = PangoCairo.create_layout(cr)
        font = Pango.FontDescription("JetBrainsMono Nerd Font Bold")
        font.set_absolute_size(px * Pango.SCALE)
        lay.set_font_description(font)
        lay.set_text(text, -1)
        if width:
            lay.set_width(width * Pango.SCALE)
            lay.set_ellipsize(Pango.EllipsizeMode.END)
        else:
            _ink, box = lay.get_pixel_extents()
            x, y = x - box.width / 2, y - box.height / 2
        cr.set_source_rgba(*colour, alpha)
        cr.move_to(x, y)
        PangoCairo.show_layout(cr, lay)


# ── panel penceresi ──────────────────────────────────────────────────────
class Panel(Gtk.Window):
    """Bütün ekranı kaplayan saydam katman; yalnız balonun altındaki şekil çizilir."""
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_app_paintable(True)
        self.set_visual(self.get_screen().get_rgba_visual())
        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_namespace(self, "waybar-panel")
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.TOP)
        GtkLayerShell.set_exclusive_zone(self, -1)
        for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
            GtkLayerShell.set_anchor(self, edge, True)
        self.fixed = Gtk.Fixed()
        self.add(self.fixed)
        self.fixed.show()
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), self.css, Gtk.STYLE_PROVIDER_PRIORITY_USER)
        self.colours = border_colours()
        self.name_open, self.page, self.monitor = None, None, None
        self.meter = Meter()
        self.loose, self.measuring = False, 0             # loose: balon boy değiştiriyor, alt köşeleri doldurma
        self.shape = self.start = self.goal = None        # [balon sol, sağ, gövde sol, sağ, yükseklik]
        self.fade, self.fade_from, self.t0, self.span, self.tick_id = 1.0, 0.0, 0, OPEN_MS, None
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.connect("draw", self.on_draw)
        self.connect("button-press-event", self.on_press)
        self.connect("key-press-event", lambda _w, e: e.keyval == Gdk.KEY_Escape and (self.close() or True))
        self.connect("delete-event", lambda *_: True)

    # ── açma / kapatma ───────────────────────────────────────────────────
    def toggle(self, name):
        cursor = hypr("cursorpos")
        mon = next(m for m in hypr("monitors") if inside(m, cursor))
        if self.name_open == name and self.monitor == mon["name"]:
            return self.close()
        bars = [l for level in hypr("layers")[mon["name"]]["levels"].values() for l in level if l["namespace"] == "waybar"]
        if not bars:
            return
        bar = bars[0]
        self.pill = find_pill(mon, bar, cursor["x"], SHARED.get(name, 0))
        self.where, self.loose = (mon, bar), False
        self.measuring += 1                               # önceki sayfanın bekleyen ölçümleri geçersiz
        moving = self.name_open is not None and self.monitor == mon["name"]
        if not moving:
            self.hide()
            self.shape = None
        self.monitor, self.name_open = mon["name"], name
        self.width, self.bar_bottom = mon["width"] / mon["scale"], bar["y"] - mon["y"] + bar["h"]
        if mon["transform"] % 2:
            self.width = mon["height"] / mon["scale"]
        self.colours = border_colours()
        self.css.load_from_data((CSS % {"c1": self.colours[0], "c2": self.colours[1]}).encode())
        self.drop_page()
        self.page = PAGES[name](self)
        self.page.set_size_request(self.page.WIDTH, -1)
        self.fixed.put(self.page, 0, 0)
        self.fit(restart=True)
        if not moving:
            set_monitor(self, mon)
            GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.EXCLUSIVE)
            self.show()
        # Çubuk tıklanabilir kalır: başka modüle geçmek için paneli kapatmak gerekmez
        self.input_shape_combine_region(cairo.Region(cairo.RectangleInt(0, int(self.bar_bottom), 16384, 16384)))

    def drop_page(self):
        if self.page:
            self.page.close()
            self.page.destroy()
            self.page = None

    def close(self):
        if self.name_open is None:
            return
        self.name_open = None
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.NONE)
        self.input_shape_combine_region(NOWHERE)
        l, r = self.pill[:2]
        self.animate([l, r, l, r, 0], CLOSE_MS)

    def fit(self, restart=False):
        """Gövdeyi içeriğin boyuna göre ayarlar; içerik değişince de çağrılır."""
        if not self.page or self.name_open is None:
            return
        l, r = self.pill[:2]
        inner = max(self.page.WIDTH, self.page.get_preferred_width()[0])
        w = max(inner + 2 * PAD, r - l)
        x = min(max((l + r) / 2 - w / 2, 10), self.width - 10 - w)
        x, right = round(x), round(x + w)
        # Balon gövdenin kenarına çok yakınsa iki kenar aynı hizaya gelir
        if abs(l - x) < RADIUS + FLARE:
            x = l
        if abs(right - r) < RADIUS + FLARE:
            right = r
        width = right - x - 2 * PAD
        self.page.set_size_request(width, -1)
        self.fixed.move(self.page, x + PAD, self.top + PAD)
        self.page_mid = (x + right) / 2
        goal = [l, r, x, right, self.page.get_preferred_height_for_width(width)[1] + 2 * PAD]
        if restart:
            self.fade_from = self.fade = 0.0
            if not self.shape:
                self.shape = [l, r, l, r, 0]
        if restart or goal != self.goal:
            self.animate(goal, OPEN_MS)

    def follow_pill(self):
        """Balonun boyu değişiyor (parça adı, dalga): panel açıkken birkaç kez ölç, boynu ona uydur."""
        self.measuring += 1
        self.loose = True
        self.redraw()
        for ms in (120, 280, 460, 700):
            GLib.timeout_add(ms, self.measure, self.measuring, ms == 700)

    def measure(self, turn, last):
        if turn == self.measuring and self.name_open:
            mon, bar = self.where
            pill = find_pill(mon, bar, mon["x"] + self.pill[4] + 24, SHARED.get(self.name_open, 0))
            if pill[2:4] == self.pill[2:4]:               # ölçülemediyse eskisi kalsın
                self.pill = pill
            self.loose = not last
            self.fit()
            self.redraw()
        return False

    @property
    def top(self):
        return self.pill[3] + NECK

    # ── hareket ──────────────────────────────────────────────────────────
    def animate(self, goal, ms):
        self.start, self.goal, self.span = list(self.shape), goal, ms
        self.fade_from, self.t0 = self.fade, None
        if not self.tick_id:
            self.tick_id = self.add_tick_callback(self.on_tick)

    def on_tick(self, _w, clock):
        now = clock.get_frame_time() / 1000
        if self.t0 is None:
            self.t0 = now
        p = min((now - self.t0) / self.span, 1)
        ease = 1 - (1 - p) ** 4                           # hızlı başlar, yumuşak durur
        self.redraw()
        self.shape = [a + (b - a) * ease for a, b in zip(self.start, self.goal)]
        if self.name_open:
            self.fade = self.fade_from + (1 - self.fade_from) * min(max((p - 0.15) / 0.6, 0), 1)
        else:
            self.fade = self.fade_from * max(1 - p * 2, 0)
        self.redraw()
        if p < 1:
            return True
        self.tick_id = None
        if not self.name_open:
            self.drop_page()
            self.hide()
            self.shape = self.goal = None
        return False

    def redraw(self):
        nl, nr, l, r, h = self.shape
        x = int(min(nl, l)) - FLARE - 2
        self.queue_draw_area(x, 0, int(max(nr, r)) + FLARE + 4 - x, int(self.top + h) + 4)

    @property
    def settled(self):
        """Boyun tıklanan balonun tam altında mı?"""
        return not self.loose and (round(self.shape[0]), round(self.shape[1])) == (round(self.pill[0]), round(self.pill[1]))

    # ── çizim ────────────────────────────────────────────────────────────
    def outline(self, cr):
        """Balonun alt yarısı + içe kıvrık birleşme + gövde, tek parça."""
        nl, nr, l, r, h = self.shape
        pt, pb = self.pill[2:4]
        mid, grow = (pt + pb) / 2 if self.settled else pb, min(h / 30, 1)      # kayarken öbür balonların yazısını örtme
        top, bottom = pb + NECK * grow, pb + NECK * grow + h
        cr.new_path()
        cr.move_to(nl, mid)
        for side, neck, edge in ((-1, nl, l), (1, nr, r)):
            room = max(0, (edge - neck) * side)
            joint = NECK / 2 if self.settled and self.inner(side) else NECK      # balonun ortasında kıvrım iki yarıya bölünür
            f = min(FLARE, room, joint * grow)            # boyundan gövdeye içe kıvrım
            c = min(RADIUS, room - f, h / 2)              # gövdenin üst köşesi
            b = min(RADIUS, h / 2)                        # gövdenin alt köşesi
            pts = [("L", neck, top - f), ("C", neck, top, neck + side * f, top), ("L", edge - side * c, top),
                   ("C", edge, top, edge, top + c), ("L", edge, bottom - b), ("C", edge, bottom, edge - side * b, bottom)]
            if side < 0:
                x0, y0 = neck, mid
                for p in pts:
                    x0, y0 = self.segment(cr, p, x0, y0)
            else:
                # Sağ taraf tersten: alttan yukarı
                cr.line_to(edge - b, bottom)
                self.curve(cr, edge - b, bottom, edge, bottom, edge, bottom - b)
                cr.line_to(edge, top + c)
                self.curve(cr, edge, top + c, edge, top, edge - c, top)
                cr.line_to(neck + f, top)
                self.curve(cr, neck + f, top, neck, top, neck, top - f)
                cr.line_to(neck, mid)
        cr.close_path()
        if not self.settled:
            return
        for side, neck in ((-1, nl), (1, nr)):            # bölümün yanı balonun düz altına da yumuşak bağlanır
            f = NECK / 2 * grow
            if self.inner(side):
                cr.move_to(neck, pb - 0.8)
                cr.line_to(neck + side * f, pb - 0.8)
                cr.line_to(neck + side * f, pb)
                self.curve(cr, neck + side * f, pb, neck, pb, neck, pb + f)
                cr.close_path()

    def inner(self, side):
        """Bölümün bu yanı balonun ucu değil, ortası mı?"""
        l, r, _t, _b, pl, pr = self.pill
        return l - pl > RADIUS if side < 0 else pr - r > RADIUS

    def segment(self, cr, p, x0, y0):
        if p[0] == "L":
            cr.line_to(p[1], p[2])
            return p[1], p[2]
        self.curve(cr, x0, y0, *p[1:])
        return p[3], p[4]

    @staticmethod
    def curve(cr, x0, y0, cx, cy, x1, y1):
        """Köşesi (cx, cy) olan çeyrek daire"""
        k = 0.5523
        cr.curve_to(x0 + (cx - x0) * k, y0 + (cy - y0) * k, x1 + (cx - x1) * k, y1 + (cy - y1) * k, x1, y1)

    def on_draw(self, _w, cr):
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        if not self.shape:
            return True
        self.outline(cr)
        cr.set_source_rgb(*(v / 255 for v in BG))
        cr.fill()
        # Balonun yazısı görünsün: balonun içi boş bırakılır, yalnız alt köşeler dolar
        _l, _r, t, b, l, r = self.pill
        if self.settled:
            cr.save()
            cr.set_operator(cairo.OPERATOR_CLEAR)
            rounded(cr, l + 0.8, t, r - l - 1.6, b - t - 0.8, (b - t - 0.8) / 2)
            cr.fill()
            cr.restore()
        if self.page and self.fade > 0:
            cr.save()
            cr.rectangle(self.shape[2], self.top, self.shape[3] - self.shape[2], max(0, self.shape[4]))
            cr.clip()
            if self.name_open:                            # içerik kayan gövdeyle birlikte gider
                cr.translate(round((self.shape[2] + self.shape[3]) / 2 - self.page_mid), 0)
            if self.fade < 1:
                cr.push_group()
                self.propagate_draw(self.fixed, cr)
                cr.pop_group_to_source()
                cr.paint_with_alpha(self.fade)
            else:
                self.propagate_draw(self.fixed, cr)
            cr.restore()
        return True

    def on_press(self, _w, e):
        if self.goal and not (self.goal[2] <= e.x_root <= self.goal[3] and e.y_root <= self.top + self.goal[4]):
            self.close()
        return True


def daemon(first=None):
    GLib.set_prgname("waybar-panel")
    s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    if client("ping"):
        sys.exit(0)                                      # zaten çalışıyor
    try:
        os.unlink(SOCK)
    except FileNotFoundError:
        pass
    s.bind(SOCK)
    s.setblocking(False)
    panel = Panel()
    panel.cover = Cover()

    def show(name):
        try:
            panel.toggle(name)
        except Exception as e:                           # Hyprland ya da grim yanıt vermedi: süreç yaşasın
            print("panel: %r" % e, file=sys.stderr)
        return False

    def on_message(*_):
        name = s.recv(64).decode()
        if name in PAGES:
            show(name)
        elif name == "cover-off":
            if panel.cover.on and isinstance(panel.page, Media):
                panel.page.toggle_float()                # açık oynatıcıdaki iğnenin rengi de değişsin
            else:
                panel.cover.switch(False)
        return True
    GLib.io_add_watch(s.fileno(), GLib.IO_IN, on_message)
    if first:
        GLib.idle_add(show, first)
    Gtk.main()


if __name__ == "__main__":
    daemon(sys.argv[2] if sys.argv[1] == "toggle" else None)
