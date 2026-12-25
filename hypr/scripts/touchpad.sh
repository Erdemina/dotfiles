#!/usr/bin/env bash
# Touchpad aç/kapa — waybar modülü ve settings.sh
#   touchpad.sh         -> durumu tersine çevir
#   touchpad.sh on|off  -> durumu ayarla
#   touchpad.sh status  -> waybar image modülü için: ikon yolu + tooltip
# Durum input.lua içindeki "-- touchpad.sh" satırında kalır; config yenilenince de korunur.
set -u
F="$HOME/.config/hypr/input.lua"
TAG="-- touchpad.sh"
tp="$(hyprctl devices -j | python3 -c 'import json,sys; print(next((m["name"] for m in json.load(sys.stdin)["mice"] if "touchpad" in m["name"]), ""))')"
cur="$(grep -F -- "$TAG" "$F" | grep -oE 'enabled = (true|false)' | grep -oE 'true|false')"
cur="${cur:-true}"

if [ "${1:-}" = status ]; then
    I="$HOME/.config/waybar/icons"
    if [ "$cur" = true ]; then
        printf '%s\nTouchpad: ON — click: turn off\n' "$I/touchpad-on.png"
    else
        printf '%s\nTouchpad: OFF — click: turn on\n' "$I/touchpad-off.png"
    fi
    exit 0
fi
[ -n "$tp" ] || { notify-send -a "Touchpad" "No touchpad found"; exit 1; }

case "${1:-toggle}" in
    on)  new=true ;;
    off) new=false ;;
    *)   new=$([ "$cur" = true ] && echo false || echo true) ;;
esac

line="hl.device({ name = \"$tp\", enabled = $new })  $TAG"
if grep -qF -- "$TAG" "$F"; then
    sed -i "/$TAG/c\\$line" "$F"
else
    printf '\n%s\n' "$line" >> "$F"
fi
hyprctl eval "hl.device({ name = \"$tp\", enabled = $new })" >/dev/null
notify-send -a "Touchpad" "Touchpad: $([ "$new" = true ] && echo ON || echo OFF)"
pkill -RTMIN+9 waybar 2>/dev/null   # waybar modülünü tazele
