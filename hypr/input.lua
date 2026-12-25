-- Giriş aygıtları: KDE ayarlarıyla uyumlu
hl.config({
    input = {
        kb_layout  = "tr",        -- sistem klavyesi (localectl: tr / pc105)
        kb_model   = "pc105",
        kb_options = "",
        numlock_by_default = true,
        repeat_delay = 300,       -- tuş tekrarı erken başlasın (varsayılan 600 ms)
        repeat_rate  = 35,        -- saniyede tekrar (varsayılan 25)

        follow_mouse = 1,
        sensitivity  = 0,

        touchpad = {
            natural_scroll = true,  -- KDE'de açık (kcminputrc)
            tap_to_click   = true,
            clickfinger_behavior = true,
            scroll_factor  = 1.0,
        },
    },
})

-- 3 parmak yatay kaydırma -> çalışma alanı değiştir
hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })
hl.gesture({ fingers = 3, direction = "up",   action = "fullscreen" })
hl.gesture({ fingers = 3, direction = "down", action = "close" })

hl.device({ name = "elan06e8:00-04f3:332e-touchpad", enabled = true })  -- touchpad.sh

-- UScreen tableti: dokunma ve kalem tabletin kendi ekranına gitsin
-- (uscreen bunu `hyprctl keyword` ile dener; Lua yapılandırmasında o komut çalışmaz)
hl.device({ name = "uscreen-touch", output = "DVI-I-1" })
hl.device({ name = "uscreen-pen",   output = "DVI-I-1" })
