#!/usr/bin/env sh

# Terminate already running bar instances
killall -q waybar

# Wait until the processes have been shut down
while pgrep -r R,S,D -x waybar >/dev/null; do sleep 0.2; done   # ölü (zombie) süreç sayılmaz, yoksa sonsuza dek bekler

# Launch main (waybar kapanınca mediaplayer.py yetim kalıyor — onları da kapat)
pkill -f "$HOME/.config/waybar/mediaplayer.py"; pkill -f "$HOME/.config/hypr/scripts/workspaces.py"
waybar &
