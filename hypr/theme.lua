-- Etkin temanın Hyprland kısmı (scripts/theme.sh yazar). Klasikte hiçbir şey yüklenmez.
local home = os.getenv("HOME")
local f = io.open((os.getenv("XDG_STATE_HOME") or home .. "/.local/state") .. "/hypr/theme")
local name = f and f:read("l")
if f then f:close() end
if name == "macos" then dofile(home .. "/.config/hypr/themes/macos/hyprland.lua") end
