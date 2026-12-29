#!/usr/bin/env python3
"""Waybar medya modülü: çalan parça ve sesle hareket eden dalga.

Dalga yalnız o oynatıcının sesini dinler (parec --monitor-stream); bildirim sesi dalgayı oynatmaz.
Oynatıcının kendi ses akışı bulunamazsa varsayılan çıkış dinlenir. Müzik durunca dinleme de durur.
Müzik durunca dalga yumuşakça kapanıp duraklatma simgesine döner, başlayınca simgeden açılır.
Gösterilen oynatıcının adı $XDG_RUNTIME_DIR/waybar-player dosyasına yazılır (tıklama ona gider).
"""
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from html import escape

import gi
gi.require_version("Playerctl", "2.0")
from gi.repository import GLib, Playerctl  # noqa: E402
import numpy as np  # noqa: E402

MAX_LEN = 34
BANDS, RATE, FRAME, WINDOW = 10, 16000, 800, 2048      # 800 örnek = saniyede 20 kare
MORPH_S, MORPH_MS = 0.38, 16                           # dalganın açılıp kapanma süresi, kare aralığı
BLOCKS = "▁▂▃▄▅▆▇█"
STYLE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "style.css")
LOOK = os.path.expanduser("~/.config/hypr/lookandfeel.lua")
PLAYER_FILE = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "waybar-player")


def border_colours():
    try:
        with open(LOOK) as f:
            m = re.search(r'active_border\s*=\s*\{ colors = \{ "rgba\((\w{6})\w\w\)", "rgba\((\w{6})', f.read())
        return m.group(1), m.group(2)
    except (OSError, AttributeError):
        return "89b4fa", "74c7ec"


def gradient(c1, c2, n):
    a, b = (np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)]) for c in (c1, c2))
    return ["#%02x%02x%02x" % tuple(int(v) for v in np.rint(a + (b - a) * i / (n - 1))) for i in range(n)]


class Levels:
    """Ses karesi → 0..1 arası bant yükseklikleri. Kazanç müziğin düzeyine kendisi uyar."""
    def __init__(self):
        self.buf = np.zeros(WINDOW)
        self.window = np.hanning(WINDOW)
        edges = np.geomspace(50, 7000, BANDS + 1) * WINDOW / RATE
        self.slices = [(int(a), max(int(b), int(a) + 1)) for a, b in zip(edges, edges[1:])]
        self.tilt = np.geomspace(1, 7, BANDS)          # tiz sesler doğal olarak zayıftır
        self.peak, self.out = 1e-3, np.zeros(BANDS)

    def feed(self, samples):
        self.buf = np.concatenate([self.buf, samples])[-WINDOW:]
        spec = np.abs(np.fft.rfft(self.buf * self.window)) / WINDOW
        raw = np.array([spec[a:b].max() for a, b in self.slices]) * self.tilt
        self.peak = max(raw.max(), self.peak * 0.985, 1e-3)
        self.out = np.maximum((raw / self.peak) ** 0.6, self.out * 0.72)
        return self.out


class Wave(threading.Thread):
    def __init__(self, bar):
        super().__init__(daemon=True)
        self.bar, self.player, self.wake, self.proc = bar, None, threading.Event(), None

    def follow(self, player):                          # None: dur
        if player == self.player:
            return
        self.player = player
        if self.proc:
            self.proc.kill()
        self.wake.set()

    @staticmethod
    def stream_of(player):
        """Oynatıcının çalmakta olan ses akışının numarası"""
        try:
            out = subprocess.run(["pactl", "-f", "json", "list", "sink-inputs"], capture_output=True, text=True, timeout=3).stdout
            for s in json.loads(out or "[]"):
                p = s["properties"]
                names = (p.get("application.name", "") + " " + p.get("application.process.binary", "")).lower()
                if not s["corked"] and player.lower() in names:
                    return s["index"]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass
        return None

    def run(self):
        misses = 0
        while True:
            player = self.player
            if not player:
                self.wake.wait(); self.wake.clear(); misses = 0
                continue
            stream = self.stream_of(player)
            if stream is None and misses < 4:          # akış parçadan biraz sonra açılabilir
                misses += 1; time.sleep(0.5)
                continue
            misses = 0
            source = ["--monitor-stream=%d" % stream] if stream is not None else ["--device=@DEFAULT_MONITOR@"]
            self.listen(player, source)
            time.sleep(0.3)

    def listen(self, player, source):
        levels = Levels()
        try:
            self.proc = subprocess.Popen(["parec", *source, "--rate=%d" % RATE, "--channels=1", "--format=float32le",
                                          "--latency-msec=30", "--client-name=waybar-wave"],
                                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError:
            time.sleep(30)
            return
        while self.player == player:
            data = self.proc.stdout.read(FRAME * 4)
            if len(data) < FRAME * 4:
                break
            out = levels.feed(np.frombuffer(data, "<f4"))
            self.bar.show_wave([min(int(v * len(BLOCKS)), len(BLOCKS) - 1) for v in out])
        self.proc.kill(); self.proc.wait()


def char_units():
    """Bir harfin genişliği, Pango birimi (punto/1024); yazı boyu style.css'ten"""
    try:
        with open(STYLE) as f:
            px = int(re.search(r"font-size: (\d+)px", f.read()).group(1))
    except (OSError, AttributeError):
        px = 11
    return px * 0.75 * 0.6 * 1024


class Bar:
    def __init__(self):
        self.lock = threading.Lock()
        self.title, self.icon, self.playing = "", "", False
        self.wave, self.last, self.stamp = [0] * BANDS, None, None
        self.colours, self.unit = [], char_units()
        self.size, self.start, self.began, self.timer = 0.0, 0.0, 0.0, None      # size: 0 = simge, 1 = tam dalga

    def show_track(self, title, icon, playing):
        with self.lock:
            changed = playing != self.playing
            fresh = not self.title                     # modül yeni görünüyor: duraklatılmışsa hareket yok
            self.title, self.icon, self.playing = title, icon, playing
            if fresh and not playing or not title:
                self.size = 0.0
            elif changed:
                self.start, self.began = self.size, time.monotonic()
                if not self.timer:
                    self.timer = GLib.timeout_add(MORPH_MS, self.morph)
        self.write()

    def morph(self):
        with self.lock:
            goal = 1.0 if self.playing else 0.0
            p = min((time.monotonic() - self.began) / MORPH_S, 1)
            if self.title:
                self.size = self.start + (goal - self.start) * (1 - (1 - p) ** 3)
            if not self.playing:
                self.wave = [v * 0.86 for v in self.wave]      # çubuklar kapanırken alçalır
            if p >= 1:
                self.timer = None
        self.write()
        return p < 1

    def show_wave(self, wave):
        with self.lock:
            if not self.playing:                       # duraklatmadan sonra gelen son kareler
                return
            self.wave = wave
        self.write()

    def tail(self):
        """Dalga ya da duraklatma simgesi. Genişlik kesirli büyür: son çubuğun harf aralığı daraltılır."""
        width = 1 + self.size * (BANDS - 1)
        if self.size <= 0.02 and not self.playing:
            return "\uf04c"
        full, part = int(width), width - int(width)
        out = ['<span foreground="%s">%s</span>' % (c, BLOCKS[int(v)]) for c, v in zip(self.colours, self.wave[:full])]
        if full < BANDS and part > 0.02:
            out.append('<span foreground="%s" letter_spacing="%d">%s</span>' % (self.colours[full], -(1 - part) * self.unit, BLOCKS[int(self.wave[full])]))
        return "".join(out)

    def write(self):
        with self.lock:
            try:
                stamp = os.stat(LOOK).st_mtime_ns
            except OSError:
                stamp = 0
            if stamp != self.stamp:                    # kenarlık rengi değişti
                self.stamp, self.colours = stamp, gradient(*border_colours(), BANDS)
            text = "%s %s  %s" % (self.icon, escape(self.title), self.tail()) if self.title else ""
            line = json.dumps({"text": text, "class": "playing" if self.playing else "paused"})
            if line == self.last:
                return
            self.last = line
            try:
                print(line, flush=True)
            except BrokenPipeError:                    # waybar kapandı
                os._exit(0)


def shorten(text):
    return text if len(text) <= MAX_LEN else text[:MAX_LEN - 1].rstrip() + "…"


class Media:
    def __init__(self):
        self.bar = Bar()
        self.wave = Wave(self.bar)
        self.wave.start()
        self.manager = Playerctl.PlayerManager()
        self.manager.connect("name-appeared", lambda _m, name: self.add(name))
        self.manager.connect("player-vanished", lambda *_: self.update())
        for name in self.manager.props.player_names:
            self.add(name)
        self.update()

    def add(self, name):
        player = Playerctl.Player.new_from_name(name)
        player.connect("playback-status", lambda *_: self.update())
        player.connect("metadata", lambda *_: self.update())
        self.manager.manage_player(player)
        self.update()

    def current(self):
        """Çalan önce gelir; eşitlikte Spotify önce gelir. Durmuş (Stopped) oynatıcı gösterilmez."""
        rank = {Playerctl.PlaybackStatus.PLAYING: 2, Playerctl.PlaybackStatus.PAUSED: 1}
        shown = [p for p in self.manager.props.players if p.props.playback_status in rank and p.get_title()]
        return max(shown, key=lambda p: (rank[p.props.playback_status], p.props.player_name == "spotify"), default=None)

    def update(self):
        p = self.current()
        if not p:
            self.wave.follow(None)
            self.bar.show_track("", "", False)
            return
        name, playing = p.props.player_name, p.props.playback_status == Playerctl.PlaybackStatus.PLAYING
        artist, title = p.get_artist(), p.get_title()
        if name == "spotify" and ":ad:" in (p.print_metadata_prop("mpris:trackid") or ""):
            artist, title = "", "Advertisement"
        with open(PLAYER_FILE, "w") as f:
            f.write(p.props.player_instance)
        self.bar.show_track(shorten("%s - %s" % (artist, title) if artist else title), "\uf1bc" if name == "spotify" else "\uf001", playing)
        self.wave.follow(name if playing else None)


def stop(*_):
    os._exit(0)


def main():
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    parent = os.getppid()
    GLib.timeout_add_seconds(5, lambda: stop() if os.getppid() != parent else True)     # waybar ölürse çık
    media = Media()  # noqa: F841
    GLib.MainLoop().run()


if __name__ == "__main__":
    main()
