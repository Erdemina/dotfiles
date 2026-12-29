#!/usr/bin/env bash
# Ekran parlaklığı: tuşlar, waybar ve panel.py aynı ölçeği buradan alır
#   brightness.sh up | down [quiet]   10'un katına gider (quiet: OSD bildirimi yok)
#   brightness.sh set <yüzde>
#   brightness.sh get | watch         yüzdeyi yazar; watch her değişimde yeniden yazar
# Ölçek göze göre eğrilidir (4. kuvvet). %0 ışığı tamamen kapatır; %10'un altı gözle ayırt edilmez, adım bu yüzden 10
set -u
DEV="${BACKLIGHT:-$(printf '%s\n' /sys/class/backlight/* | head -n1)}"
read -r MAX < "$DEV/max_brightness" || exit 1
osd() { notify-send -a Brightness -h string:x-canonical-private-synchronous:brightness -t 1200 -i "$1" "$2" "${3:-}" & }
bar() {   # bar <yüzde> → ▰▰▰▱▱ (100% = tam)
    local n=$(( ($1 * 15 + 50) / 100 )) s=""; [ $n -gt 15 ] && n=15
    for ((i = 0; i < 15; i++)); do [ $i -lt $n ] && s+="▰" || s+="▱"; done
    printf '%s' "$s"
}
get() { local raw; read -r raw < "$DEV/brightness"; awk -v r="$raw" -v m="$MAX" 'BEGIN { printf "%d\n", r <= 1 ? r * 5 : 100 * (r / m) ^ 0.25 + 0.5 }'; }
put() {   # put <yüzde> → pct
    pct=$1; [ "$pct" -lt 0 ] && pct=0; [ "$pct" -gt 100 ] && pct=100
    brightnessctl -q -c backlight -d "${DEV##*/}" -n0 set "$(awk -v p="$pct" -v m="$MAX" 'BEGIN { r = int(m * (p / 100) ^ 4 + 0.5); print (p > 0 && r < 1) ? 1 : r }')"
}
case "${1:-}" in
    up)   put $(( ($(get) / 10 + 1) * 10 )) ;;
    down) put $(( ($(get) + 9) / 10 * 10 - 10 )) ;;
    set)  [[ "${2:-}" =~ ^[0-9]{1,3}$ ]] || { echo "usage: $0 set <0-100>"; exit 1; }
          put "$((10#$2))"; exit ;;
    get)  get; exit ;;
    watch) get; udevadm monitor -u --subsystem-match=backlight | while read -r line; do
               [[ "$line" == *" change "* ]] && { get || exit; }
           done; exit ;;
    *) echo "usage: $0 up|down [quiet] | set <percent> | get | watch"; exit 1 ;;
esac
[ "${2:-}" = quiet ] && exit
# breeze: brightness-high / brightness-low (actions/22)
[ "$pct" -ge 40 ] && icon=brightness-high || icon=brightness-low
osd "$icon" "Brightness ${pct}%" "$(bar "$pct")"
