#!/bin/sh
# Caffeine: logind idle inhibitor in a transient user unit.
# hypridle honors systemd idle inhibitors regardless of window visibility,
# unlike waybar's idle_inhibitor (Wayland surface; Hyprland ignores it when
# the bar is hidden, e.g. behind fullscreen).
unit=caffeine-idle.service

case "$1" in
toggle)
    if systemctl --user --quiet is-active "$unit"; then
        systemctl --user stop "$unit"
    else
        systemd-run --user --unit="$unit" --quiet \
            systemd-inhibit --what=idle --who=Caffeine --why="Caffeine ON" --mode=block \
            sleep infinity
    fi
    pkill -RTMIN+10 waybar ;;
esac

if systemctl --user --quiet is-active "$unit"; then
    printf '{"text":"󰅶","class":"activated","tooltip":"Caffeine ON — screen will not dim, lock or sleep\\nClick: turn off"}\n'
else
    printf '{"text":"󰾪","class":"deactivated","tooltip":"Caffeine OFF — normal idle/lock\\nClick: keep awake"}\n'
fi
