#!/usr/bin/env bash
# Kenarlık / vurgu rengi (rrggbb). Tek kaynak: lookandfeel.lua içindeki active_border.
#   border-color.sh set <c1> <c2>      Hyprland, hyprlock, mako, ghostty ve rofi'ye yazar (waybar renkleri lookandfeel.lua'dan okur)
#   border-color.sh auto <resim>       duvar kağıdının rengini uygular
#   border-color.sh preview <resim>    aynı rengi yalnız ekranda gösterir, dosyaya yazmaz
#   border-color.sh remember <resim> <c1> <c2>   bu resim için elle seçilen rengi saklar
#   border-color.sh forget <resim>     elle seçimi siler, renk yine resimden çıkar
#   border-color.sh get <resim>        "c1 c2" yazdırır
set -u
H="$HOME/.config/hypr"
CHOSEN="${XDG_STATE_HOME:-$HOME/.local/state}/hypr/wallpaper-borders"    # elle seçilenler: yol<TAB>c1 c2
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/wallpaper-borders"                # hesaplananlar: yol:değişim zamanı<TAB>c1 c2

lookup() { [ -f "$1" ] && awk -F'\t' -v k="$2" '$1 == k { v = $2 } END { if (v) print v; else exit 1 }' "$1"; }
drop() {
    mkdir -p "$(dirname "$CHOSEN")"; touch "$CHOSEN"
    awk -F'\t' -v k="$1" '$1 != k' "$CHOSEN" > "$CHOSEN.new" && mv "$CHOSEN.new" "$CHOSEN"
}
get() {
    local key pair
    lookup "$CHOSEN" "$1" && return
    key="$1:$(stat -c %Y "$1")" || return 1
    lookup "$CACHE" "$key" && return
    pair="$("$(dirname "$0")/wallpaper-colors.py" "$1")" && [ -n "$pair" ] || return 1
    mkdir -p "$(dirname "$CACHE")"; printf '%s\t%s\n' "$key" "$pair" >> "$CACHE"
    echo "$pair"
}
set_all() {
    local c1="$1" c2="$2" k
    [[ "$c1$c2" =~ ^[0-9a-f]{12}$ ]] || { echo "geçersiz renk: $c1 $c2"; return 1; }
    for k in active_border border_active; do
        sed -i -E "s|($k\s*=\s*\{ colors = \{ \"rgba\()[0-9a-f]{6}(ee\)\", \"rgba\()[0-9a-f]{6}|\1$c1\2$c2|" "$H/lookandfeel.lua"
    done
    sed -i -E "s|(outer_color = rgba\()[0-9a-f]{6}|\1$c1|; s|(check_color = rgba\()[0-9a-f]{6}|\1$c2|" "$H/hyprlock.conf"
    sed -i -E "0,/border-color=#[0-9a-f]{6}/s|border-color=#[0-9a-f]{6}|border-color=#$c1|; s|^(progress-color=over #)[0-9a-f]{6}|\1$c1|" "$HOME/.config/mako/config"
    sed -i -E "s|^((cursor-color\|selection-foreground\|split-divider-color)\s*=\s*)#[0-9a-f]{6}|\1#$c1|" "$HOME/.config/ghostty/config"
    sed -i -E "s|^(\s*(w-border-color\|hl-color\|hl-bg-color):\s*)#[0-9a-fA-F]{6}|\1#$c1|" "$HOME/.config/rofi/config.rasi"
    makoctl reload 2>/dev/null
    return 0
}

case "${1:-}" in
    get)     get "$2" ;;
    set)     set_all "$2" "$3" ;;
    auto)    pair="$(get "$2")" && set_all $pair ;;
    preview) pair="$(get "$2")" || exit 1
             g="{ colors = { \"rgba(${pair% *}ee)\", \"rgba(${pair#* }ee)\" }, angle = 30 }"
             hyprctl eval "hl.config({ general = { col = { active_border = $g } }, group = { col = { border_active = $g } } })" >/dev/null ;;
    remember) drop "$2"; printf '%s\t%s %s\n' "$2" "$3" "$4" >> "$CHOSEN" ;;
    forget)  drop "$2" ;;
    *) sed -n '2,8p' "$0"; exit 1 ;;
esac
