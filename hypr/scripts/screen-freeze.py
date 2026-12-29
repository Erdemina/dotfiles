#!/usr/bin/env python3
"""Ekranı dondurur: verilen resmi (bütün ekranlar, grim çıktısı) her monitörün üstünde gösterir.
screen-freeze.py <resim>  → hazır olunca "ready" yazar, SIGTERM ile kapanır (screenshot.sh kullanır).
Çağıran ölürse ya da 2 dakika geçerse kendisi kapanır; ekran donuk kalmaz."""
import ctypes
import signal
import sys

import cairo
import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, GLib, Gtk, GtkLayerShell  # noqa: E402

ctypes.CDLL(None).prctl(1, signal.SIGTERM)      # PR_SET_PDEATHSIG
image = cairo.ImageSurface.create_from_png(sys.argv[1])
display = Gdk.Display.get_default()
monitors = [display.get_monitor(i) for i in range(display.get_n_monitors())]
geos = [m.get_geometry() for m in monitors]
left, top = min(g.x for g in geos), min(g.y for g in geos)
scale = image.get_width() / (max(g.x + g.width for g in geos) - left)
waiting = len(monitors)


def draw(_area, cr, g):
    global waiting
    cr.scale(1 / scale, 1 / scale)
    cr.set_source_surface(image, (left - g.x) * scale, (top - g.y) * scale)
    cr.get_source().set_filter(cairo.FILTER_NEAREST if scale == 1 else cairo.FILTER_GOOD)
    cr.paint()
    waiting -= 1
    if waiting == 0:
        GLib.timeout_add(30, lambda: print("ready", flush=True))      # ilk kare ekrana ulaşsın


for monitor, geo in zip(monitors, geos):
    w = Gtk.Window()
    GtkLayerShell.init_for_window(w)
    GtkLayerShell.set_namespace(w, "screen-freeze")
    GtkLayerShell.set_layer(w, GtkLayerShell.Layer.OVERLAY)
    GtkLayerShell.set_monitor(w, monitor)
    GtkLayerShell.set_exclusive_zone(w, -1)
    for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
        GtkLayerShell.set_anchor(w, edge, True)
    area = Gtk.DrawingArea()
    area.connect("draw", draw, geo)
    w.add(area)
    w.show_all()

for s in (signal.SIGTERM, signal.SIGINT):
    GLib.unix_signal_add(GLib.PRIORITY_HIGH, s, Gtk.main_quit)
GLib.timeout_add_seconds(120, Gtk.main_quit)
Gtk.main()
