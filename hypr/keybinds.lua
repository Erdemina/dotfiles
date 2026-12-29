-- ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
-- ┃  Kısayollar                                                ┃
-- ┃  Öncelik: KDE'deki özel kısayollar > KDE varsayılanları    ┃
-- ┃           > eski dotfiles                                  ┃
-- ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
local mod      = "SUPER"
local scripts  = os.getenv("HOME") .. "/.config/hypr/scripts"

-- KDE uygulamaları
local terminal    = "ghostty"
local fileManager = "dolphin"
local launcher    = [[rofi -show combi -theme-str 'entry { placeholder: "Search apps, or > for commands"; vertical-align: 0.5; }' -theme-str 'prompt { text-color: @hl-color; margin: 0 0 0 8px; vertical-align: 0.5; font: "JetBrainsMono Nerd Font Propo 17"; }']]   -- uygulamalar + ">" komutları (scripts/commands.sh)
local lock        = "systemd-cat -t hyprlock hyprlock --immediate-render --no-fade-in"
local powermenu   = scripts .. "/powermenu.sh"

-- ── Uygulamalar ─────────────────────────────────────────────────────────
hl.bind(mod .. " + Q",      hl.dsp.exec_cmd(terminal),    { description = "Terminal (ghostty) — KDE custom Meta+Q" })
hl.bind(mod .. " + RETURN", hl.dsp.exec_cmd(terminal),    { description = "Terminal (ghostty)" })
hl.bind(mod .. " + E",      hl.dsp.exec_cmd(fileManager), { description = "File manager (Dolphin)" })
hl.bind(mod .. " + R",      hl.dsp.exec_cmd(launcher),    { description = "App launcher; type > for commands (rofi)" })
hl.bind(mod .. " + L",      hl.dsp.exec_cmd(lock),        { description = "Lock screen" })
hl.bind(mod .. " + V",      hl.dsp.exec_cmd("cliphist list | rofi -dmenu -i -p 'Pano' | cliphist decode | wl-copy"), { description = "Clipboard history" })
hl.bind("CTRL + ALT + B", hl.dsp.exec_cmd("erdem-memory yakala --pencere"), { description = "erdem-memory: add clipboard to the inbox" })
hl.bind("CTRL + ALT + H", hl.dsp.exec_cmd("erdem-memory web"), { description = "erdem-memory: open the browser screen" })
hl.bind(mod .. " + SPACE", hl.dsp.exec_cmd("nashi press gesture"), { description = "Nashi wheel (selected files, or while dragging)" })
hl.bind(mod .. " + ALT + SPACE", hl.dsp.exec_cmd("nashi press actions"), { description = "Nashi file actions: send to phone, LocalSend, copy path" })
hl.bind(mod .. " + M",      hl.dsp.exec_cmd(powermenu),   { description = "Power menu" })
hl.bind("CTRL + ALT + Delete", hl.dsp.exec_cmd(powermenu), { description = "Power menu" })
hl.bind(mod .. " + SHIFT + B", hl.dsp.exec_cmd(scripts .. "/wallpaper.sh pick"), { description = "Wallpaper picker (synced with KDE)" })
hl.bind(mod .. " + SHIFT + N", hl.dsp.exec_cmd("makoctl dismiss --all"), { description = "Dismiss notifications" })
hl.bind(mod .. " + I",         hl.dsp.exec_cmd(scripts .. "/settings.sh"), { description = "Settings" })
hl.bind(mod .. " + SHIFT + M", hl.dsp.exec_cmd(scripts .. "/settings.sh"), { description = "Settings" })

-- ── Screenshot / OCR / recording (Spectacle KWin istiyor → grim+satty+tesseract) ─
local shot = scripts .. "/screenshot.sh"
hl.bind("Print",                   hl.dsp.exec_cmd(shot .. " menu"),   { description = "Screenshot menu (region / full / window / OCR / record)" })
hl.bind(mod .. " + SHIFT + W",     hl.dsp.exec_cmd(shot .. " menu"),   { description = "Screenshot menu (same key as KDE)" })
hl.bind(mod .. " + SHIFT + Print", hl.dsp.exec_cmd(shot .. " region"), { description = "Screenshot: region" })
hl.bind(mod .. " + Print",         hl.dsp.exec_cmd(shot .. " window"), { description = "Screenshot: active window" })
hl.bind("SHIFT + Print",           hl.dsp.exec_cmd(shot .. " full"),   { description = "Screenshot: full screen" })
hl.bind(mod .. " + SHIFT + T",     hl.dsp.exec_cmd(shot .. " ocr"),    { description = "OCR: copy text from screen region" })
hl.bind(mod .. " + SHIFT + R",     hl.dsp.exec_cmd(shot .. " record"), { description = "Screen recording start/stop (KDE: Meta+Shift+R)" })

-- ── Pencere ─────────────────────────────────────────────────────────────
-- Yüzen albüm kapağı pencere değil katmandır: fare onun üstündeyken Meta+C arkadaki pencereyi kapatmaz, kapağı çubuğa döndürür (iğneye yeniden basmak gibi).
local function over_cover()
    local w, c = hl.get_active_window(), hl.get_cursor_pos()
    if not c or (w and w.fullscreen == 2) then return false end      -- tam ekran pencere kapağı örter
    for _, l in ipairs(hl.get_layers({ namespace = "waybar-cover" })) do
        if l.mapped and c.x >= l.x and c.x < l.x + l.w and c.y >= l.y and c.y < l.y + l.h then return true end
    end
    return false
end
hl.bind(mod .. " + C", function()
    if over_cover() then
        hl.dispatch(hl.dsp.exec_cmd("~/.config/waybar/panel.py cover-off"))
    else
        hl.dispatch(hl.dsp.window.close())
    end
end, { description = "Close window (over the floating cover: unpin it)" })
hl.bind("ALT + F4",        hl.dsp.window.close(),      { description = "Close window" })
hl.bind(mod .. " + SHIFT + Q", hl.dsp.exec_cmd("hyprctl kill"), { description = "Click a window to force-kill it" })
hl.bind(mod .. " + F",     hl.dsp.window.fullscreen({ mode = "fullscreen" }), { description = "Fullscreen" })
hl.bind(mod .. " + Prior", hl.dsp.window.fullscreen({ mode = "maximized" }),  { description = "Maximize" })
-- Tam ekran pencere hedefteki diğer pencereleri örter; taşımadan önce tam ekranı kapat.
local function leave_fullscreen(w)
    if w.fullscreen == 2 then
        hl.dispatch(hl.dsp.window.fullscreen({ mode = "fullscreen" }))
    elseif w.fullscreen == 1 then
        hl.dispatch(hl.dsp.window.fullscreen({ mode = "maximized" }))
    end
end

-- Meta+Shift+S: monitör sayısından bağımsız, her zaman scratchpad.
local function send_to_scratchpad()
    local w = hl.get_active_window()
    if not w then return end
    leave_fullscreen(w)
    hl.dispatch(hl.dsp.window.move({ workspace = "special:magic" }))
end

-- Meta+PageDown: başka monitör (tablet/HDMI) varsa pencere oraya gider; tek monitörde scratchpad kullanılır.
local function minimize_window()
    local w = hl.get_active_window()
    if not w then return end
    leave_fullscreen(w)
    local here = hl.get_active_monitor()
    for _, m in ipairs(hl.get_monitors()) do
        if here and m.name ~= here.name then
            local ws = hl.get_active_workspace(m.name)
            if ws then
                hl.dispatch(hl.dsp.window.move({ workspace = ws.id, window = "address:" .. w.address, follow = false }))
                return
            end
        end
    end
    hl.dispatch(hl.dsp.window.move({ workspace = "special:magic" }))
end
hl.bind(mod .. " + Next",  minimize_window, { description = "Minimize → other monitor (scratchpad if single)" })
hl.bind(mod .. " + SHIFT + V", hl.dsp.window.float(), { description = "Toggle floating" })
hl.bind(mod .. " + P",     hl.dsp.window.pseudo(),     { description = "Pseudotile" })
hl.bind(mod .. " + J",     hl.dsp.layout("togglesplit"), { description = "Toggle split direction" })
hl.bind(mod .. " + G",     hl.dsp.group.toggle(),      { description = "Toggle tabbed group" })
hl.bind(mod .. " + SHIFT + G", hl.dsp.group.next(),    { description = "Next window in group" })
hl.bind(mod .. " + SHIFT + C", hl.dsp.window.center(), { description = "Center window" })
hl.bind(mod .. " + SHIFT + P", hl.dsp.window.pin(),    { description = "Pin window (all workspaces)" })

-- Alt+Tab / Meta+Tab: pencereler arasında dolaş (KDE)
local function cycle(next)
    return function()
        hl.dispatch(hl.dsp.window.cycle_next({ next = next }))
        hl.dispatch(hl.dsp.window.bring_to_top())
    end
end
hl.bind("ALT + Tab",          cycle(true),  { description = "Next window" })
hl.bind("ALT + SHIFT + Tab",  cycle(false), { description = "Previous window" })
hl.bind(mod .. " + Tab",      cycle(true),  { description = "Next window" })

-- Odak / taşı / boyutlandır
local dirs = { left = "left", right = "right", up = "up", down = "down" }
for key, dir in pairs(dirs) do
    hl.bind(mod .. " + " .. key,             hl.dsp.focus({ direction = dir }))
    hl.bind(mod .. " + SHIFT + " .. key,     hl.dsp.window.move({ direction = dir }))
end
hl.bind(mod .. " + CTRL + SHIFT + left",  hl.dsp.window.resize({ x = -40, y = 0,   relative = true }), { repeating = true })
hl.bind(mod .. " + CTRL + SHIFT + right", hl.dsp.window.resize({ x = 40,  y = 0,   relative = true }), { repeating = true })
hl.bind(mod .. " + CTRL + SHIFT + up",    hl.dsp.window.resize({ x = 0,   y = -40, relative = true }), { repeating = true })
hl.bind(mod .. " + CTRL + SHIFT + down",  hl.dsp.window.resize({ x = 0,   y = 40,  relative = true }), { repeating = true })

-- Fare ile taşı / boyutlandır
-- Hyprland 0.56: herhangi bir tuşa basınca sürükleme biter ve pencere yerinde kalır.
-- Bu yüzden sürükleme durumunu Lua'da izliyoruz: sürüklerken Meta+N → pencere N'e taşınır ve takip edilir.
local dragging = false
hl.bind(mod .. " + mouse:272", function() dragging = true  end, { non_consuming = true })
hl.bind(mod .. " + mouse:272", function() dragging = false end, { release = true, ignore_mods = true, non_consuming = true })
hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- ── Eşli çalışma alanları: Meta+N → laptop (2N-1) + HDMI (2N) ───────────
-- Yapışkan ekranda çiftin yalnızca serbest ekranını değiştir.
local sticky_monitors = require("monitors")
-- Waybar da bu fonksiyonu hyprctl eval üzerinden kullanır.
function switch_workspace_pair(group)
    local original = hl.get_active_monitor()
    local laptop = 2 * group - 1
    local hdmi = hl.get_monitor("HDMI-A-1")
    if type(sticky_monitors) == "table" then
        if sticky_monitors["eDP-1"] and hdmi then
            hl.dispatch(hl.dsp.focus({ workspace = sticky_monitors["eDP-1"] }))
            hl.dispatch(hl.dsp.focus({ monitor = "HDMI-A-1" }))
            hl.dispatch(hl.dsp.focus({ workspace = laptop + 1 }))
            return
        elseif sticky_monitors["HDMI-A-1"] and hl.get_monitor("eDP-1") then
            hl.dispatch(hl.dsp.focus({ workspace = sticky_monitors["HDMI-A-1"] }))
            hl.dispatch(hl.dsp.focus({ monitor = "eDP-1" }))
            hl.dispatch(hl.dsp.focus({ workspace = laptop }))
            return
        end
    end
    hl.dispatch(hl.dsp.focus({ workspace = laptop }))
    if hdmi then
        hl.dispatch(hl.dsp.focus({ workspace = laptop + 1 }))
        hl.dispatch(hl.dsp.focus({ monitor = original.name }))
    end
end

-- HDMI çıkınca çift alanların (2N) pencerelerini laptop alanına (2N-1) taşı.
-- Yoksa eDP-1'de aynı numarayı gösteren iki alan kalır.
local function merge_hdmi_workspaces()
    if hl.get_monitor("HDMI-A-1") then return end
    for _, ws in ipairs(hl.get_workspaces()) do
        -- Special and named workspaces have no numeric id.
        if type(ws.id) == "number" and ws.id > 0 and ws.id % 2 == 0 then
            for _, w in ipairs(hl.get_workspace_windows(ws.id)) do
                hl.dispatch(hl.dsp.window.move({ workspace = ws.id - 1, window = "address:" .. w.address, follow = false }))
            end
        end
    end
end
hl.on("monitor.removed", merge_hdmi_workspaces)

-- Monitör takılınca scratchpad'deki pencereleri yeni monitöre taşı.
hl.on("monitor.added", function(mon)
    local name = mon and mon.name
    if not name then return end
    local ws = hl.get_active_workspace(name)
    if not ws then return end
    for _, w in ipairs(hl.get_windows()) do
        if w.workspace and w.workspace.name == "special:magic" then
            hl.dispatch(hl.dsp.window.move({ workspace = ws.id, window = "address:" .. w.address, follow = false }))
        end
    end
end)

local function workspace_for_current_monitor(group)
    return 2 * group - (hl.get_active_monitor().name == "eDP-1" and 1 or 0)
end

local function move_to_pair(group, follow)
    hl.dispatch(hl.dsp.window.move({ workspace = workspace_for_current_monitor(group), follow = follow }))
    if follow then switch_workspace_pair(group) end
end

function step_workspace_pair(delta)
    local current = hl.get_active_workspace().id
    local group = math.floor((current + 1) / 2)
    switch_workspace_pair(math.max(1, math.min(10, group + delta)))
end

for i = 1, 10 do
    local key = i % 10
    hl.bind(mod .. " + " .. key, function()
        if dragging then
            dragging = false
            move_to_pair(i, true)
        else
            switch_workspace_pair(i)
        end
    end, { description = "Workspace pair " .. i .. " (while dragging: move window there)" })
    hl.bind(mod .. " + SHIFT + " .. key, function() move_to_pair(i, false) end)
    hl.bind(mod .. " + ALT + " .. key, function() move_to_pair(i, true) end)
end
hl.bind(mod .. " + CTRL + left", function() step_workspace_pair(-1) end, { description = "Previous workspace pair" })
hl.bind(mod .. " + CTRL + right", function() step_workspace_pair(1) end, { description = "Next workspace pair" })
hl.bind(mod .. " + mouse_down", function() step_workspace_pair(1) end)
hl.bind(mod .. " + mouse_up", function() step_workspace_pair(-1) end)

-- Scratchpad (dotfiles)
hl.bind(mod .. " + S",         hl.dsp.workspace.toggle_special("magic"), { description = "Toggle scratchpad" })
hl.bind(mod .. " + SHIFT + S", send_to_scratchpad, { description = "Send to scratchpad" })

-- Scratchpad'deki uygulama öne gelmek isterse (yeniden başlatma, tepsi simgesi, bildirim tıklaması)
-- Hyprland yalnız "urgent" işaretler ve pencere gizli kalır. Pencereyi etkin alana getir.
hl.on("window.urgent", function(w)
    if not w or not w.workspace or w.workspace.name ~= "special:magic" then return end
    local target = "address:" .. w.address
    hl.dispatch(hl.dsp.window.move({ workspace = hl.get_active_workspace().id, window = target, follow = false }))
    hl.dispatch(hl.dsp.focus({ window = target }))
end)

-- ── Medya / parlaklık (kilit ekranında da çalışır) ───────────────────────
local held = { locked = true, repeating = true }
local volume = scripts .. "/volume.sh"
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd(volume .. " up"),   held)
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd(volume .. " down"), held)
hl.bind("XF86AudioMute",        hl.dsp.exec_cmd(volume .. " mute"), { locked = true })
hl.bind("XF86AudioMicMute",     hl.dsp.exec_cmd(volume .. " mic"),  { locked = true })
hl.bind(mod .. " + XF86AudioMute", hl.dsp.exec_cmd(volume .. " mic"), { locked = true, description = "Mute microphone" })
local brightness = scripts .. "/brightness.sh"   -- OSD bildirimli (volume.sh gibi)
hl.bind("XF86MonBrightnessUp",  hl.dsp.exec_cmd(brightness .. " up"),   held)
hl.bind("XF86MonBrightnessDown",hl.dsp.exec_cmd(brightness .. " down"), held)
hl.bind("XF86AudioNext",  hl.dsp.exec_cmd("playerctl next"),       { locked = true })
hl.bind("XF86AudioPrev",  hl.dsp.exec_cmd("playerctl previous"),   { locked = true })
hl.bind("XF86AudioPlay",  hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPause", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioStop",  hl.dsp.exec_cmd("playerctl stop"),       { locked = true })
hl.bind("SUPER + mouse:274", hl.dsp.exec_cmd("~/.config/hypr/scripts/touchpad.sh"), { description = "Toggle touchpad" })
