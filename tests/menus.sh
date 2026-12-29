#!/usr/bin/env bash
# Settings menüsü ve ">" komutları: her grup açılır, her satırın bir karşılığı vardır, komutların betikleri bulunur.
set -eu
R="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/.config"; cp -r "$R"/{hypr,waybar} "$T/.config/"; export HOME="$T" LC_ALL=C.UTF-8
printf '#!/bin/sh\ncat >> "$HOME/rows"\n' > "$T/bin/rofi"                       # seçim yapmadan kapanan sahte rofi
printf '#!/bin/sh\nexit 1\n' > "$T/bin/systemctl"; chmod +x "$T"/bin/*; export PATH="$T/bin:$PATH"
S="$T/.config/hypr/scripts"; fail=0
grep -oE '^    \*[^)]+\)' "$S/settings.sh" | sed -E 's/^ +//; s/\)$//' > "$T/pats"
for page in main appearance input power system; do
    : > "$T/rows"; timeout 5 "$S/settings.sh" "$page"
    [ -s "$T/rows" ] || { echo "FAIL boş grup: $page"; fail=1; }
    while read -r row; do
        case "$row" in *Back|*›) continue ;; esac
        ok=0; while read -r p; do p="${p//\"/}"; [[ "$row" == $p ]] && ok=1; done < "$T/pats"
        [ "$ok" = 1 ] || { echo "FAIL karşılıksız satır ($page): $row"; fail=1; }
    done < "$T/rows"
done
n=0; while IFS= read -r -d $'\n' l; do
    n=$((n+1)); cmd="${l##*$'\x1f'}"; first="${cmd%% *}"
    case "$first" in "$T"/*) [ -x "$first" ] || { echo "FAIL betik yok: $first"; fail=1; } ;; esac
done < <("$S/commands.sh" | tr -d '\0')
[ "$n" -ge 10 ] || { echo "FAIL komut sayısı $n"; fail=1; }
[ "$fail" = 0 ] && echo ok; exit "$fail"
