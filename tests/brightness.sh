#!/usr/bin/env bash
# Parlaklık ölçeği: 10'un katları, %0 ışığı kapatır, yazılan yüzde aynen okunur. Sahte ekranla çalışır.
set -eu
R="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/dev"; echo 30720 > "$T/dev/max_brightness"
printf '#!/bin/sh\ncase " $* " in *" -n0 set "*) ;; *) exit 1 ;; esac; for v; do :; done; echo "$v" > "$BACKLIGHT/brightness"\n' > "$T/bin/brightnessctl"; chmod +x "$T/bin/brightnessctl"
export BACKLIGHT="$T/dev" PATH="$T/bin:$PATH"; B="$R/hypr/scripts/brightness.sh"; fail=0
eq() { [ "$2" = "$3" ] || { echo "FAIL $1: '$2' beklenen '$3'"; fail=1; }; }
for p in $(seq 10 100); do "$B" set "$p"; eq "set $p" "$("$B" get)" "$p"; done
for p in $(seq 90 -10 0) 0; do "$B" down quiet; eq "down" "$("$B" get)" "$p"; done
for p in $(seq 10 10 100) 100; do "$B" up quiet; eq "up" "$("$B" get)" "$p"; done
echo 12 > "$T/dev/brightness"; "$B" up quiet; eq "14 → up" "$("$B" get)" 20
echo 12 > "$T/dev/brightness"; "$B" down quiet; eq "14 → down" "$("$B" get)" 10
"$B" set 5; eq "ham 5" "$(cat "$T/dev/brightness")" 1
"$B" set 0; eq "ham 0" "$(cat "$T/dev/brightness")" 0; eq "set 0" "$("$B" get)" 0
[ "$fail" = 0 ] && echo ok; exit "$fail"
