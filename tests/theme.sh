#!/usr/bin/env bash
# theme.sh: geçiş durumu ve rofi bağını kurar/kaldırır, klasik dosyalara dokunmaz. Sahte HOME ve sahte komutlarla çalışır.
set -eu
R="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/.config"; cp -r "$R"/{hypr,waybar,rofi,mako} "$T/.config/"
for c in hyprctl pkill pgrep setsid makoctl swaync swaync-client nwg-dock-hyprland waybar sleep; do
    printf '#!/bin/sh\necho "%s $*" >> "%s/log"\n[ %s != pgrep ]\n' "$c" "$T" "$c" > "$T/bin/$c"; chmod +x "$T/bin/$c"
done
export HOME="$T" PATH="$T/bin:$PATH"; unset XDG_STATE_HOME XDG_CACHE_HOME
S="$T/.config/hypr/scripts"; L="$T/.config/rofi/active-theme.rasi"
sum() { cat "$T"/.config/{waybar/config,waybar/style.css,mako/config,rofi/config.rasi,hypr/lookandfeel.lua} | md5sum; }
is() { [ "$1" = "$2" ] || { echo "FAIL $3: '$1' != '$2'"; exit 1; }; }
before="$(sum)"
is "$("$S/theme.sh" current)" klasik "varsayılan"
"$S/bar.sh"; is "$(tail -1 "$T/log")" "waybar " "klasik çubuk"
"$S/theme.sh"; is "$("$S/theme.sh" current)" macos "geçiş"; [ -e "$L" ] || { echo "FAIL rofi bağı yok"; exit 1; }
"$S/bar.sh"; case "$(tail -1 "$T/log")" in *themes/macos/waybar/config*) ;; *) echo "FAIL macos çubuğu"; exit 1 ;; esac
"$S/theme.sh"; is "$("$S/theme.sh" current)" klasik "geri dönüş"; [ ! -L "$L" ] || { echo "FAIL rofi bağı kaldı"; exit 1; }
is "$(sum)" "$before" "klasik dosyalar"
echo ok
