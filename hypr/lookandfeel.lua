-- Görünüm: kenarlık gradyanı (Meta+I → Border colour ile değişir; waybar/mako/rofi/ghostty/hyprlock da güncellenir), boşluklar dotfiles'tan
hl.config({
    general = {
        gaps_in     = 5,
        gaps_out    = 12,
        border_size = 2,
        col = {
            active_border   = { colors = { "rgba(b4befeee)", "rgba(cba6f7ee)" }, angle = 30 },
            inactive_border = "rgba(595959aa)",
        },
        resize_on_border = true,
        allow_tearing    = false,
        layout           = "dwindle",
    },

    decoration = {
        rounding         = 10,
        rounding_power   = 2,
        active_opacity   = 1.0,
        inactive_opacity = 1.0,
        shadow = { enabled = true, range = 4, render_power = 3, color = 0xee1a1a1a },
        blur   = { enabled = true, size = 3, passes = 1, vibrancy = 0.1696 },
    },

    animations = { enabled = true },

    dwindle = { preserve_split = true },
    master  = { new_status = "master" },

    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo   = true,
        disable_splash_rendering = true,
        focus_on_activate       = true,
    },

    ecosystem = { no_update_news = true, no_donation_nag = true },

    -- Grup çubuğu (Meta+G ile sekmeli pencere grubu)
    group = {
        col = {
            border_active   = { colors = { "rgba(b4befeee)", "rgba(cba6f7ee)" }, angle = 30 },
            border_inactive = "rgba(595959aa)",
        },
        groupbar = { font_size = 10, gradients = false },
    },
})

-- Animasyonlar (kullanıcı gecikme istemiyor: hepsi 0,35 s altında; speed birimi 0,1 s)
-- soft: hızlı başlar, yumuşak durur · pop: çok hafif taşıp yerine oturur
hl.curve("soft",   { type = "bezier", points = { {0.16, 1},    {0.3, 1}    } })
hl.curve("pop",    { type = "bezier", points = { {0.2, 1.12},  {0.35, 1}   } })
hl.curve("linear", { type = "bezier", points = { {0, 0},       {1, 1}      } })

hl.animation({ leaf = "global",           enabled = true, speed = 3.5, bezier = "soft" })
hl.animation({ leaf = "windowsIn",        enabled = true, speed = 3.2, bezier = "pop",    style = "popin 82%" })
hl.animation({ leaf = "windowsOut",       enabled = true, speed = 2.2, bezier = "soft",   style = "popin 88%" })
hl.animation({ leaf = "windowsMove",      enabled = true, speed = 3.2, bezier = "pop" })
hl.animation({ leaf = "fade",             enabled = true, speed = 2.5, bezier = "soft" })
hl.animation({ leaf = "border",           enabled = true, speed = 3.5, bezier = "soft" })
hl.animation({ leaf = "layersIn",         enabled = true, speed = 2.8, bezier = "pop",    style = "popin 90%" })
hl.animation({ leaf = "layersOut",        enabled = true, speed = 1.6, bezier = "soft",   style = "popin 94%" })
hl.animation({ leaf = "fadeLayersIn",     enabled = true, speed = 1.8, bezier = "soft" })
hl.animation({ leaf = "fadeLayersOut",    enabled = true, speed = 1.4, bezier = "linear" })
hl.animation({ leaf = "workspaces",       enabled = true, speed = 3.4, bezier = "soft",   style = "slidefade 25%" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 3,   bezier = "soft",   style = "slidefadevert 25%" })
hl.animation({ leaf = "zoomFactor",       enabled = true, speed = 3.5, bezier = "soft" })
