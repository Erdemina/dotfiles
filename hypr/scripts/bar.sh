#!/usr/bin/env bash
# Waybar'ı etkin temayla başlatır (theme.sh, settings.sh ve display-settings.py bunu çağırır).
# exec: süreç adı "waybar" kalır, pkill -x waybar çalışmaya devam eder.
T="$HOME/.config/hypr/themes/$(cat "${XDG_STATE_HOME:-$HOME/.local/state}/hypr/theme" 2>/dev/null)/waybar"
if [ -f "$T/config" ]; then exec waybar -c "$T/config" -s "$T/style.css"; fi
exec waybar
