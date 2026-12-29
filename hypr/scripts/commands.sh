#!/usr/bin/env bash
# rofi "komut" kipi (Meta+R): ">" yazınca ayarlar ve araçlar listelenir, ör. ">wallpaper".
# Yeni komut: aşağıya "ad|açıklama|simge|ek arama sözcükleri|çalışacak komut" (metinler İngilizce) satırı ekle.
S="$HOME/.config/hypr/scripts"
if [ -n "${ROFI_INFO:-}" ]; then
    # rofi kapanmadan ikinci rofi açılamaz; kısa bekleme bunun için
    setsid bash -c "sleep 0.2; $ROFI_INFO" </dev/null >/dev/null 2>&1 &
    exit 0
fi
while IFS='|' read -r name desc icon meta cmd; do
    # meta: görünmeyen arama sözcükleri; ">" ile de bulunsun diye her birinin başına eklenir
    [ -n "$name" ] && printf '>%s  ·  %s\0icon\x1f%s\x1fmeta\x1f>%s\x1finfo\x1f%s\n' "$name" "$desc" "$icon" "${meta// / >}" "$cmd"
done <<LIST
wallpaper|Change wallpaper|preferences-desktop-wallpaper|background|$S/wallpaper.sh pick
settings|Hyprland settings|preferences-system|border gaps blur keyboard|$S/settings.sh
display|Screens, Hz, layout|preferences-desktop-display|monitor screen resolution|$S/display-settings.py
audio|Sound devices|audio-volume-high|sound microphone volume|pavucontrol
wifi|Network connections|network-wireless|network internet|nm-connection-editor
bluetooth|Bluetooth devices|bluetooth|headphones|blueman-manager
profile|Power profile|battery|performance battery|$S/powerprofile.sh
caffeine|Keep the screen awake, on / off|caffeine-cup-full|awake idle|$HOME/.config/waybar/scripts/caffeine.sh toggle
touchpad|Touchpad on / off|input-touchpad|trackpad|$S/touchpad.sh
screenshot|Screenshot menu|applets-screenshooter|capture print|$S/screenshot.sh menu
ocr|Copy text from the screen|edit-select-text|text|$S/screenshot.sh ocr
record|Screen recording start / stop|media-record|video capture|$S/screenshot.sh record
clipboard|Clipboard history|edit-paste|paste copy history|cliphist list | rofi -dmenu -i -p Clipboard | cliphist decode | wl-copy
monitor|System monitor (btop)|utilities-system-monitor|cpu memory task|ghostty -e btop
lock|Lock the screen|system-lock-screen|screen|systemd-cat -t hyprlock hyprlock --immediate-render --no-fade-in
power|Lock, suspend, reboot, shut down|system-shutdown|shutdown reboot suspend logout sleep|$S/powermenu.sh
LIST
