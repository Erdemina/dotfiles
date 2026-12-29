#!/usr/bin/env python3
"""Mini oynatıcı: sahte bir MPRIS oynatıcısıyla her düğme denenir. Kendi D-Bus'ında çalışır, gerçek oynatıcıya dokunmaz."""
import os
import sys
import tempfile

if "PLAYER_TEST" not in os.environ:
    os.environ.update(PLAYER_TEST="1", GIO_USE_VFS="local", NO_AT_BRIDGE="1")
    os.execvp("dbus-run-session", ["dbus-run-session", "--", sys.executable, os.path.realpath(__file__)])
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + "/waybar")
fake = os.fork()
if not fake:
    from gi.repository import Gio, GLib
    P = "org.mpris.MediaPlayer2.Player"
    XML = """<node><interface name="org.mpris.MediaPlayer2"><property name="Identity" type="s" access="read"/></interface>
    <interface name="%s"><method name="PlayPause"/><method name="Next"/><method name="Previous"/>
    <method name="SetPosition"><arg type="o" direction="in"/><arg type="x" direction="in"/></method>
    <property name="PlaybackStatus" type="s" access="read"/><property name="LoopStatus" type="s" access="readwrite"/>
    <property name="Shuffle" type="b" access="readwrite"/><property name="Metadata" type="a{sv}" access="read"/>
    <property name="Position" type="x" access="read"/><property name="CanControl" type="b" access="read"/>
    <property name="CanSeek" type="b" access="read"/><property name="CanGoNext" type="b" access="read"/>
    <property name="CanGoPrevious" type="b" access="read"/><property name="CanPlay" type="b" access="read"/>
    <property name="CanPause" type="b" access="read"/></interface></node>""" % P
    v, state, track = GLib.Variant, {"PlaybackStatus": "Playing", "LoopStatus": "None", "Shuffle": False, "Position": 5_000_000}, [1]

    def meta():
        return v("a{sv}", {"mpris:trackid": v("o", "/t/%d" % track[0]), "mpris:length": v("x", 200_000_000),
                           "xesam:title": v("s", "Song %d" % track[0]), "xesam:artist": v("as", ["Artist"]), "xesam:album": v("s", "Album")})

    def get(_c, _s, _p, _i, name):
        if name == "Metadata":
            return meta()
        if name == "Identity":
            return v("s", "fake")
        return v({"Position": "x", "PlaybackStatus": "s", "LoopStatus": "s"}.get(name, "b"), state.get(name, True))

    def changed(c, name):
        c.emit_signal(None, "/org/mpris/MediaPlayer2", "org.freedesktop.DBus.Properties", "PropertiesChanged",
                      v("(sa{sv}as)", (P, {name: get(0, 0, 0, 0, name)}, [])))

    def put(c, _s, _p, _i, name, value):
        state[name] = value.unpack()
        changed(c, name)
        return True

    def call(c, _s, _p, _i, method, args, reply):
        if method == "PlayPause":
            state["PlaybackStatus"] = "Paused" if state["PlaybackStatus"] == "Playing" else "Playing"
            changed(c, "PlaybackStatus")
        elif method == "SetPosition":
            state["Position"] = args.unpack()[1]
        else:
            track[0] += 1 if method == "Next" else -1
            changed(c, "Metadata")
        reply.return_value(None)

    def ready(c, _name):
        for i in Gio.DBusNodeInfo.new_for_xml(XML).interfaces:
            c.register_object("/org/mpris/MediaPlayer2", i, call, get, put)
    Gio.bus_own_name(Gio.BusType.SESSION, "org.mpris.MediaPlayer2.spotify", 0, ready, None, None)
    GLib.MainLoop().run()

import time  # noqa: E402
time.sleep(0.7)
import panel  # noqa: E402
from gi.repository import GLib  # noqa: E402


class FakeCover:
    on = False

    def switch(self, on): self.on = on


class FakePanel:
    colours, follows, cover = ("89b4fa", "74c7ec"), 0, FakeCover()

    def fit(self): pass

    def follow_pill(self): self.follows += 1


def wait(ms):
    loop = GLib.MainLoop()
    GLib.timeout_add(ms, loop.quit)
    loop.run()


try:
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("spotify"); f.flush()
        panel.Media.NAME_FILE = f.name
        page = panel.Media(FakePanel())
        wait(200)
        keys = page.play.get_parent().get_children()
        seen = lambda: (page.title.get_text(), page.play.get_label(), page.now.get_text(), page.total.get_text())
        assert seen() == ("Song 1", "󰏤", "0:05", "3:20"), seen()
        page.play.clicked(); wait(700)
        assert page.play.get_label() == "󰐊" and page.panel.follows == 1, seen()
        keys[3].clicked(); wait(700)
        assert seen()[0] == "Song 2" and page.panel.follows == 2, seen()
        keys[1].clicked(); wait(700)
        assert seen()[0] == "Song 1", seen()
        page.scale.set_value(60); page.scale.set_value(90); wait(900)
        assert seen()[2] == "1:30" and page.player.get_position() == 90_000_000, seen()
        page.shuffle.clicked(); page.loop.clicked(); wait(700)
        assert page.player.props.shuffle and page.player.props.loop_status == panel.Playerctl.LoopStatus.PLAYLIST
        page.pin.clicked(); assert page.panel.cover.on
        real, answer = panel.hypr, {"clients": []}        # scratchpad açıkken yüzen kapak gizlenir
        panel.hypr = lambda what: answer[what]
        for name, hidden in (("", False), ("special:magic", True)):
            answer["monitors"] = [{"specialWorkspace": {"name": ""}}, {"specialWorkspace": {"name": name}}]
            assert panel.Cover.scratchpad_open() == hidden, name
        panel.hypr = real
        os.kill(fake, 9); wait(700)                       # oynatıcı kapandı: düğmeler hata vermez
        page.play.clicked(); wait(100)
        assert page.clock(3725) == "1:02:05"
        page.close()
    print("ok")
finally:
    try:
        os.kill(fake, 9)
    except ProcessLookupError:
        pass
