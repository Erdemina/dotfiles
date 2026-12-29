#!/usr/bin/env bash
# Elle uyutma: uyku engeli varsa önce sorar.
# Şifresiz çalışması için: /etc/polkit-1/rules.d/49-suspend-ignore-inhibit.rules
others="$(systemd-inhibit --list --json=short --no-pager | jq -r '
    .[] | select(.mode == "block" and (.what | split(":") | index("sleep")))
    | "\(.who): \(.why)"')"

if [[ -n "$others" ]]; then
    choice="$(printf 'Vazgeç\nYine de uyut' | rofi -dmenu -i -p 'Uyku engelli' -mesg "$(sed 's/&/\&amp;/g; s/</\&lt;/g' <<<"$others")")"
    [[ "$choice" == "Yine de uyut" ]] || exit 0
fi

err="$(systemctl suspend -i 2>&1)" || notify-send -u critical "Uyku başarısız" "$err"
