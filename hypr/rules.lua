-- Pencere kuralları: https://wiki.hypr.land/Configuring/Core/Rules/Window-Rules/

-- Meta+N: dahili panelde 2N-1, HDMI ekranında 2N çalışma alanı.
for group = 1, 10 do
    hl.workspace_rule({ workspace = tostring(2 * group - 1), monitor = "eDP-1" })
    hl.workspace_rule({ workspace = tostring(2 * group), monitor = "HDMI-A-1" })
end
-- Uygulamaların "maximize" isteklerini yoksay (tiling düzenini bozmasın)
hl.window_rule({ name = "suppress-maximize", match = { class = ".*" }, suppress_event = "maximize" })

-- XWayland sürükleme sorunlarını düzelt
hl.window_rule({
    name  = "fix-xwayland-drags",
    match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false },
    no_focus = true,
})

-- FL Studio (Bottles/Proton, class steam_proton) kuralları.
-- Wine odağı ve çalışma alanını geri almasın.
hl.window_rule({
    name = "fl-studio-no-focus-steal",
    match = { class = "^steam_proton$" },
    suppress_event = "activate activatefocus",
})
-- Eklenti pencerelerini Wine kendi taşır; Hyprland her konum değişimini canlandırınca görüntü gidip gelir.
hl.window_rule({
    name = "fl-studio-no-anim",
    match = { class = "^steam_proton$" },
    no_anim = true,
    no_blur = true,
    no_shadow = true,
})
-- Başlıksız boş yardımcı pencereler (800x800): odak almasın, pencere gezintisine girmesin.
hl.window_rule({
    name = "fl-studio-ghost",
    match = { class = "^steam_proton$", title = "^$" },
    no_focus = true,
    no_initial_focus = true,
    workspace = "special:flghost silent",
})

-- Sistem araçları: yüzen, ortalanmış
local floating = {
    "^(pavucontrol)$", "^(org\\.pulseaudio\\.pavucontrol)$",
    "^(nm-connection-editor)$", "^(blueman-manager)$",
    "^(org\\.kde\\.polkit-kde-authentication-agent-1)$",
    "^(xdg-desktop-portal-gtk)$", "^(xdg-desktop-portal-kde)$",
    "^(org\\.kde\\.kdeconnect.*)$",
    "^(xsensors)$",
}
for _, c in ipairs(floating) do
    hl.window_rule({ match = { class = c }, float = true, center = true })
end

-- Spectacle: yüzen ve ortalanmış, ekran görüntüsünde kendisi görünmesin
hl.window_rule({ match = { class = "^(org\\.kde\\.spectacle)$" }, float = true, center = true })

-- Dosya seçici diyalogları
hl.window_rule({ match = { title = "^(Open File|Save File|Dosya Aç|Dosyayı Kaydet|Select a File|Choose Files).*" }, float = true, center = true, size = { "monitor_w*0.6", "monitor_h*0.6" } })

-- Spotify Miniplayer (klipli şarkılar burada oynar): bütün alanlarda üstte yüzen küçük pencere, sağ altta.
-- Pencere adını açıldıktan sonra alır, sabit kural yetişmez; bu yüzden ad değişince de bakılır.
local function float_miniplayer(w)
    if not w or w.class:lower() ~= "spotify" or w.title ~= "Spotify MiniPlayer" or w.pinned then return end
    local target = "address:" .. w.address
    local m = w.monitor or hl.get_active_monitor()
    local width, height = 420, 300
    if w.workspace and w.workspace.name:match("^special") then      -- Spotify scratchpad'deyse klip görünür alana gelsin
        hl.dispatch(hl.dsp.window.move({ workspace = hl.get_active_workspace().id, window = target, follow = false }))
    end
    hl.dispatch(hl.dsp.window.float({ action = "enable", window = target }))
    hl.dispatch(hl.dsp.window.resize({ x = width, y = height, window = target }))
    hl.dispatch(hl.dsp.window.move({ x = m.x + m.width / m.scale - width - 28, y = m.y + m.height / m.scale - height - 28, window = target }))
    hl.dispatch(hl.dsp.window.pin({ window = target }))
end
hl.on("window.open", float_miniplayer)
hl.on("window.title", float_miniplayer)

-- Tam ekran içerik varken uyku moduna geçme
hl.window_rule({ match = { fullscreen = true }, idle_inhibit = "fullscreen" })

-- Video/oyun içerikli pencerelerde blur kapalı
hl.window_rule({ match = { class = "^(mpv|vlc)$" }, no_blur = true })

-- Duvar kağıdı / kenarlık rengi seçicileri: ortada yüzen pencere (boyut pencerenin kendisinden)
hl.window_rule({ match = { class = "^(hypr\\.(wallpaper|border)-picker)$" }, float = true, center = true })

-- hyprland-run (hyprland-guiutils) küçük çalıştırıcı
hl.window_rule({ match = { class = "hyprland-run" }, move = { "20", "monitor_h-120" }, float = true })

-- Katman kuralları: bildirim ve launcher animasyonları hızlı
hl.layer_rule({ match = { namespace = "^(rofi)$" }, blur = true, ignore_alpha = 0.5 })
hl.layer_rule({ match = { namespace = "^(notifications)$" }, blur = true, ignore_alpha = 0.5 })
hl.layer_rule({ match = { namespace = "^(notifications)$" }, animation = "slide right" })
hl.layer_rule({ match = { namespace = "^(waybar)$" }, animation = "slide top" })
-- Çubuğun altından uzayan panel kendi animasyonunu çizer (waybar/panel.py)
hl.layer_rule({ match = { namespace = "^(waybar-panel)$" }, no_anim = true })
hl.layer_rule({ match = { namespace = "^(waybar-cover)$" }, animation = "popin 85%" })
-- Ekran görüntüsü: donuk ekran ve seçim katmanı animasyonsuz (yoksa ekran büyüyüp küçülür)
hl.layer_rule({ match = { namespace = "^(screen-freeze|selection)$" }, no_anim = true })
