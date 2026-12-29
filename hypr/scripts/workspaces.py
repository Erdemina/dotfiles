#!/usr/bin/env python3
"""waybar custom module: workspaces as ONE label (no add/remove flicker).
Listens to Hyprland's event socket and reprints on every change."""
import json, os, pathlib, socket, subprocess, sys, html

import re
ACCENT_FG = "#11111b"; DIM = "#7984a4"; FG = "#cdd6f4"

def border_colour():
    """lookandfeel.lua'daki active_border'ın ilk rengi (tek kaynak); Pango gradyan bilmez."""
    try:
        lua = pathlib.Path("~/.config/hypr/lookandfeel.lua").expanduser().read_text()
        return "#" + re.search(r'active_border\s*=\s*\{ colors = \{ "rgba\(([0-9a-fA-F]{6})', lua).group(1)
    except Exception:
        return "#89b4fa"

def brighten(hex_colour, k=0.25):
    """#rrggbb → beyaza doğru k oranında açılmış hâli (parlak/glow hissi)"""
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(c + (255 - c) * k) for c in (r, g, b))

ACCENT = border_colour()
ACCENT_BRIGHT = brighten(ACCENT)
EVENTS = ("workspace", "createworkspace", "destroyworkspace", "focusedmon",
          "openwindow", "closewindow", "movewindow", "activespecial", "urgent")

def hyprctl(*args):
    return json.loads(subprocess.run(["hyprctl", "-j", *args], capture_output=True, text=True).stdout or "null")

PLAIN = "--plain" in sys.argv   # macOS teması: tek renk, zeminsiz

def render():
    # Hyprland 0.57+: special workspace'lerde "id" alanı yok
    all_ws = hyprctl("workspaces") or []
    ws = [w for w in all_ws if 0 < w.get("id", 0) <= 20]
    active_id = (hyprctl("activeworkspace") or {}).get("id")
    active = (active_id + 1) // 2 if active_id and active_id > 0 else None
    ids = sorted({(w["id"] + 1) // 2 for w in ws} | ({active} if active else set()))
    parts = []
    for i in ids:
        if PLAIN:
            parts.append(f'<span weight="heavy"> {i} </span>' if i == active else f'<span alpha="55%"> {i} </span>')
        elif i == active:
            # rofi / seçicilerle aynı stil: %15 saydam accent zemin + parlatılmış accent metin, kalın ve bir tık büyük
            parts.append(f'<span background="{ACCENT}" background_alpha="15%" foreground="{ACCENT_BRIGHT}" weight="heavy" size="large"> {i} </span>')
        else:
            parts.append(f'<span foreground="{DIM}"> {i} </span>')
    tip = "Workspace pairs — laptop 2N-1, HDMI 2N; scroll to switch both"
    text = "".join(parts) or " "
    print(json.dumps({"text": text, "tooltip": tip, "class": "workspaces"}), flush=True)

def main():
    render()
    sig = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    path = f"{os.environ.get('XDG_RUNTIME_DIR', '/run/user/1000')}/hypr/{sig}/.socket2.sock"
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.connect(path)
    buf = b""
    while True:
        data = s.recv(4096)
        if not data: break
        buf += data
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            if line.split(b">>", 1)[0].decode() in EVENTS:
                render()

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: pass
