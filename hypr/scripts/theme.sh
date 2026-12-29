#!/usr/bin/env bash
# Masaüstü teması: klasik <-> macos
#   theme.sh              -> ötekine geç (Meta+Shift+A)
#   theme.sh klasik|macos -> o temaya geç
#   theme.sh current      -> etkin tema
#   theme.sh start        -> oturum açılışı: bildirim programı ve dock (Waybar'ı display-settings.py başlatır)
#   theme.sh dismiss      -> bildirimleri kapat (mako ya da swaync)
# Klasik = ~/.config/{waybar,mako,rofi} ve lookandfeel.lua; tema geçişi bu dosyaları değiştirmez.
# macOS  = themes/macos; Hyprland kısmını theme.lua yükler.
set -u
C="$HOME/.config"; S="$C/hypr/scripts"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/hypr/theme"
alive() { pgrep -r R,S,D,T,I -x "$1" >/dev/null; }   # zombi süreçleri sayma
has() { command -v "$1" >/dev/null; }
current() { local t; t="$(cat "$STATE" 2>/dev/null)"; [ "$t" = macos ] && echo macos || echo klasik; }
bg() { setsid "$@" </dev/null >/dev/null 2>&1 & }
gone() { pkill -x "$1"; for _ in {1..30}; do alive "$1" || return 0; sleep 0.05; done; pkill -9 -x "$1"; }

services() {
    local M="$C/hypr/themes/macos"
    pkill -f '^([^ ]*/)?nwg-dock-hyprland( |$)'
    if [ "$(current)" = macos ]; then
        if has swaync; then gone mako; alive swaync || bg swaync -c "$M/swaync/config.json" -s "$M/swaync/style.css"
        else alive mako || bg mako; fi
        if has nwg-dock-hyprland; then
            mkdir -p "$C/nwg-dock-hyprland"; ln -sfn "$M/dock.css" "$C/nwg-dock-hyprland/macos.css"
            local pins="${XDG_CACHE_HOME:-$HOME/.cache}/nwg-dock-pinned"
            mkdir -p "${pins%/*}"; [ -s "$pins" ] || cp "$M/dock-pinned" "$pins"
            sleep 0.2; bg nwg-dock-hyprland -d -nolauncher -i 48 -mb 8 -s macos.css
        fi
    else
        gone swaync; alive mako || bg mako
    fi
}

apply() {
    mkdir -p "$(dirname "$STATE")"; echo "$1" > "$STATE"
    # rofi: config.rasi sonundaki "?import" bu bağı okur; bağ yoksa klasik görünüm kalır
    if [ "$1" = macos ]; then ln -sfn "$C/hypr/themes/macos/rofi.rasi" "$C/rofi/active-theme.rasi"
    else rm -f "$C/rofi/active-theme.rasi"; fi
    hyprctl reload >/dev/null
    services
    gone waybar; pkill -f "$C/waybar/mediaplayer.py"; pkill -f "$S/workspaces.py"
    bg "$S/bar.sh"
}

case "${1:-toggle}" in
    toggle)       [ "$(current)" = macos ] && apply klasik || apply macos ;;
    klasik|macos) apply "$1" ;;
    current)      current ;;
    start)        services ;;
    dismiss)      if alive swaync; then swaync-client -C; else makoctl dismiss --all; fi ;;
    *) sed -n '2,8p' "$0"; exit 2 ;;
esac
