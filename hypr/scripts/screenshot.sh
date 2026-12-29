#!/usr/bin/env bash
# Screenshot / OCR / screen recording — Spectacle replacement for Hyprland
#   region | full | window   -> donuk ekran (grim + screen-freeze.py) -> slurp -> satty editor (Enter: copy+save, Esc: quit)
#   ocr                      -> select region -> tesseract (tur+eng) -> clipboard
#   record                   -> toggle wf-recorder (region), saves to ~/Videos/Screencasts
#   menu                     -> rofi picker (bound to Print)
set -u
DIR="$HOME/Pictures/Screenshots";  mkdir -p "$DIR"
VDIR="$HOME/Videos/Screencasts";   mkdir -p "$VDIR"
STAMP="$(date +%Y-%m-%d_%H-%M-%S)"
SLURP=(slurp -d -b 00000066 -c 89b4faff -w 2)

# Dondurma: tuşa basıldığı anda bütün ekranların resmi alınır, seçim o resmin üstünde yapılır ve
# sonuç o resimden kesilir. Böylece menü/ipucu balonu gibi hemen kaybolan şeyler de yakalanır.
SHOT=""; WIN=""; FREEZE=""
grab() {      # anlık resim + o anki etkin pencere
    SHOT="$(mktemp --suffix=.png)"
    grim -l 0 "$SHOT" || return 1
    # f-string içinde \" python 3.14'te SyntaxError veriyordu → % biçimlendirme
    WIN="$(hyprctl activewindow -j | python3 -c 'import json,sys; w=json.load(sys.stdin); print("%d,%d %dx%d" % (w["at"][0], w["at"][1], w["size"][0], w["size"][1]))' 2>/dev/null)"
}
freeze() {    # resmi ekranda da göster (menü ve seçim için)
    grab || return 1
    exec {ready}< <(exec "$(dirname "$0")/screen-freeze.py" "$SHOT" 2>/dev/null); FREEZE=$!
    read -r -t 2 -u "$ready" _ || true      # donuk resim ekrana gelmeden menü/seçim açılırsa altında kalır
}
unfreeze() { [ -n "$FREEZE" ] && kill "$FREEZE" 2>/dev/null; FREEZE=""; }
trap 'unfreeze; rm -f "$SHOT"' EXIT

crop() {      # crop "x,y wxh" (genel koordinat) -> donuk resimden PNG
    hyprctl monitors -j | python3 -c '
import json, sys, cairo
ms = json.load(sys.stdin); src = cairo.ImageSurface.create_from_png(sys.argv[1])
def size(m):
    w, h = (m["height"], m["width"]) if m["transform"] % 2 else (m["width"], m["height"])
    return w / m["scale"], h / m["scale"]
left, top = min(m["x"] for m in ms), min(m["y"] for m in ms)
k = src.get_width() / round(max(m["x"] + size(m)[0] for m in ms) - left)
pos, dim = sys.argv[2].split(); x, y = map(int, pos.split(",")); w, h = map(int, dim.split("x"))
x0, y0 = max(0, round((x - left) * k)), max(0, round((y - top) * k))
x1, y1 = min(src.get_width(), round((x - left + w) * k)), min(src.get_height(), round((y - top + h) * k))
out = cairo.ImageSurface(cairo.FORMAT_RGB24, max(1, x1 - x0), max(1, y1 - y0))
c = cairo.Context(out); c.set_source_surface(src, -x0, -y0); c.paint(); out.write_to_png(sys.stdout.buffer)' "$SHOT" "$1"
}

capture() {   # capture <region|full|window>  -> $OUT (PNG dosyası)
    local geom
    if [ -z "$SHOT" ]; then
        if [ "$1" = region ]; then freeze || return 1; else grab || return 1; fi
    fi
    OUT="$(mktemp --suffix=.png)"
    case "$1" in
        region) geom="$("${SLURP[@]}")" || { rm -f "$OUT"; return 1; }; crop "$geom" > "$OUT" ;;
        full)   cp "$SHOT" "$OUT" ;;
        window) [ -n "$WIN" ] || { rm -f "$OUT"; notify-send -a Screenshot "No active window"; return 1; }; crop "$WIN" > "$OUT" ;;
    esac
    unfreeze
}
shot() { capture "$1" && edit < "$OUT"; rm -f "${OUT:-}"; }

edit() {      # stdin PNG -> satty (or fallback: save + copy)
    if command -v satty >/dev/null; then
        satty --filename - --output-filename "$DIR/$STAMP.png" --copy-command wl-copy \
              --early-exit --actions-on-enter save-to-clipboard --actions-on-escape exit --save-after-copy
    else
        tee "$DIR/$STAMP.png" | wl-copy
        notify-send -a Screenshot -i "$DIR/$STAMP.png" "Saved & copied" "$DIR/$STAMP.png"
    fi
}

ocr() {
    capture region || return 0; img="$OUT"
    langs="eng"; [ -f /usr/share/tessdata/tur.traineddata ] && langs="tur+eng"   # tur yoksa: sudo pacman -S tesseract-data-tur
    if command -v magick >/dev/null; then
        # Ön işleme: gri + 3x büyüt (ekran yazısı ~10px, tesseract büyük sever); koyu zeminse negatif
        # (-alpha off şart: yoksa -negate alfa kanalını da çevirip görüntüyü boşaltıyor). psm 6: tek metin bloğu.
        neg=(); [ "$(magick "$img" -alpha off -colorspace Gray -format '%[fx:mean<0.5?1:0]' info:)" = 1 ] && neg=(-negate)
        text="$(magick "$img" -alpha off -colorspace Gray -resize 300% "${neg[@]}" png:- | tesseract - - -l "$langs" --psm 6 2>/dev/null | sed -e 's/[[:space:]]*$//' -e '/^$/d')"
    else
        text="$(tesseract "$img" - -l "$langs" --psm 6 2>/dev/null | sed -e 's/[[:space:]]*$//' -e '/^$/d')"
    fi
    rm -f "$img"
    if [ -n "$text" ]; then
        printf '%s' "$text" | wl-copy
        notify-send -a "OCR" "Text copied to clipboard" "$text"
    else
        notify-send -a "OCR" "No text recognized"
    fi
}

record() {
    if pgrep -x wf-recorder >/dev/null; then
        pkill -INT -x wf-recorder; sleep 0.5
        notify-send -a "Screen recording" "Stopped" "Saved to $VDIR"
        pkill -RTMIN+9 waybar 2>/dev/null; return
    fi
    command -v wf-recorder >/dev/null || { notify-send -a "Screen recording" "wf-recorder is not installed"; return 1; }
    geom="$("${SLURP[@]}")" || return 0
    notify-send -a "Screen recording" "Recording…" "Run again (Print → Record) to stop"
    pkill -RTMIN+9 waybar 2>/dev/null
    wf-recorder -g "$geom" -f "$VDIR/$STAMP.mp4" >/dev/null 2>&1 &
}

menu() {
    freeze
    rec="󰑊  Start recording"; pgrep -x wf-recorder >/dev/null && rec="󰓛  Stop recording"
    c="$(printf '󰩭  Region\n󰍹  Full screen\n󰖯  Active window\n󰊄  Text (OCR) → clipboard\n%s\n󰉏  Open screenshots folder' "$rec" \
        | rofi -dmenu -i -p "Screenshot" -theme-str 'window { width: 320px; } listview { lines: 6; }')"
    case "$c" in
        *Region*)   shot region ;;
        *"Full"*)   shot full ;;
        *window*)   shot window ;;
        *OCR*)      ocr ;;
        *recording*) unfreeze; sleep 0.2; record ;;      # kayıt canlı ekrandan
        *folder*)   xdg-open "$DIR" ;;
    esac
}

case "${1:-menu}" in
    region|full|window) shot "$1" ;;
    ocr)    ocr ;;
    record) record ;;
    menu)   menu ;;
    status) pgrep -x wf-recorder >/dev/null && echo "󰑊 REC" ;;
    *) echo "usage: $0 region|full|window|ocr|record|menu"; exit 1 ;;
esac
