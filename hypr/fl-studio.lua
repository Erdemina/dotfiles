-- FL Studio (Bottles/Proton, XWayland, class steam_proton).
-- Eklentiler ve mikser FL'nin içindeki alt pencerelerdir; Hyprland onları görmez. Buradaki kurallar ana pencere,
-- menüler ve iletişim kutuları içindir. Fikir kaynağı: github.com/y-essine/fl-studio-linux (hyprland/fl-studio.lua)

local CLASS = "steam_proton"
local MAIN  = "^(.+ - )?FL Studio( \\d+)?$"

local function is_main(w)
    return w and w.class == CLASS and (w.title or ""):match("FL Studio[%d ]*$") ~= nil
end
local function untitled(w)
    return w and w.class == CLASS and (w.title or ""):match("^%s*$") ~= nil
end

-- Bütün Proton pencereleri: Wine odağı geri almasın; konum değişimi canlandırılmasın.
hl.window_rule({
    name = "fl-studio-base",
    match = { class = "^steam_proton$" },
    suppress_event = "activate activatefocus",
    no_anim = true, no_blur = true, no_shadow = true,
})
-- Ana pencere: çubuğun altında döşenir, ekranı kaplama isteği yok sayılır.
hl.window_rule({
    name = "fl-studio-main",
    match = { class = "^steam_proton$", initial_title = MAIN },
    tile = true, no_max_size = true,
    suppress_event = "fullscreen maximize activate activatefocus",
})
-- Başlıksız pencereler FL'nin menüleri, ipuçları ve sürükleme görüntüleridir: görünür kalır, odak almaz.
hl.window_rule({
    name = "fl-studio-popup",
    match = { class = "^steam_proton$", title = "^$" },
    float = true, no_focus = true, no_initial_focus = true,
    border_size = 0, rounding = 0,
})

-- Wine konumunu yalnız tam ekran durumu değişince yeniden okur; okumazsa menüler ve tıklamalar kayar.
-- Bu yüzden istemci durumu önce 0, kısa süre sonra 2 yapılır. Pencere gerçekte tam ekran olmaz.
local function client_state(addr, state)
    hl.dispatch(hl.dsp.window.fullscreen_state({ internal = 0, client = state, window = "address:" .. addr }))
end
local function find(addr)
    for _, w in ipairs(hl.get_windows()) do if w.address == addr then return w end end
end
local function settle(addr)
    local w = find(addr)
    if not w then return end
    if w.floating then hl.dispatch(hl.dsp.window.float({ action = "toggle", window = "address:" .. addr })) end
    client_state(addr, 0)
    hl.timer(function() if find(addr) then client_state(addr, 2) end end, { timeout = 250, type = "oneshot" })
end

hl.on("window.open", function(w)
    if not is_main(w) then return end
    local addr, pid = w.address, w.pid
    for _, ms in ipairs({ 50, 1000, 3000 }) do
        hl.timer(function() settle(addr) end, { timeout = ms, type = "oneshot" })
    end
    -- Ana pencereden önce açılmış başlıksız pencere, Delphi'nin boş TApplication penceresidir. Menüler sonra açılır.
    for _, o in ipairs(hl.get_windows()) do
        if untitled(o) and o.pid == pid then
            hl.dispatch(hl.dsp.window.move({ workspace = "special:flghost", follow = false, window = "address:" .. o.address }))
        end
    end
end)

hl.on("window.move_to_workspace", function(w)
    if not is_main(w) then return end
    local addr = w.address
    hl.timer(function() settle(addr) end, { timeout = 100, type = "oneshot" })
end)
