-- macOS teması: lookandfeel.lua üstüne yalnız farklar. Boşluklar ve blur aç/kapa ortak kalır.
hl.config({
    general = {
        border_size = 1,
        col = { active_border = "rgba(ffffff55)", inactive_border = "rgba(ffffff1f)" },
    },
    decoration = {
        rounding = 14,
        shadow = { range = 24, render_power = 3, color = 0x66000000 },
        blur   = { size = 7, passes = 3, vibrancy = 0.25 },
    },
})
for _, ns in ipairs({ "swaync-control-center", "swaync-notification-window", "nwg-dock", "rofi" }) do
    hl.layer_rule({ match = { namespace = "^(" .. ns .. ")$" }, blur = true, ignore_alpha = 0.2 })
end
