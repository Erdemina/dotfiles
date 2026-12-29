#!/usr/bin/env bash
# Kenarlık rengi: resimden hesaplama, her dosyaya yazma, elle seçimi saklama ve silme.
set -eu
R="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/.config"; cp -r "$R"/{hypr,mako,rofi,ghostty} "$T/.config/"
export HOME="$T" XDG_STATE_HOME="$T/state" XDG_CACHE_HOME="$T/cache" PATH="$T/bin:$PATH"
printf '#!/bin/sh\n' > "$T/bin/makoctl"; chmod +x "$T/bin/makoctl"
B="$T/.config/hypr/scripts/border-color.sh"; IMG="$R/tests/red.ppm"; fail=0
eq() { [ "$2" = "$3" ] || { echo "FAIL $1: '$2' beklenen '$3'"; fail=1; }; }
auto="$("$B" get "$IMG")"
eq "önbellek" "$("$B" get "$IMG")" "$auto"
"$B" remember "$IMG" 112233 445566; "$B" remember "$IMG" aabbcc ddeeff
eq "elle seçim" "$("$B" get "$IMG")" "aabbcc ddeeff"
"$B" auto "$IMG"
eq "hyprland" "$(grep -c 'rgba(aabbccee)", "rgba(ddeeffee)' "$T/.config/hypr/lookandfeel.lua")" 2
for f in hypr/hyprlock.conf mako/config rofi/config.rasi ghostty/config; do
    grep -qi 'aabbcc' "$T/.config/$f" || { echo "FAIL yazılmadı: $f"; fail=1; }
done
"$B" forget "$IMG"; eq "silinen seçim" "$("$B" get "$IMG")" "$auto"
"$B" set zzz 111111 >/dev/null && { echo "FAIL geçersiz renk kabul edildi"; fail=1; }
[ "$fail" = 0 ] && echo ok; exit "$fail"
