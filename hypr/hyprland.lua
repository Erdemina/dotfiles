-- ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
-- ┃  Hyprland (KDE ile yan yana)                               ┃
-- ┃  Duvar kağıdı, tema ve kısayollar KDE'den alınır.          ┃
-- ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
-- Modüller ~/.config/hypr/*.lua altında; sırayla yüklenir.

require("monitors")
require("environment")
require("input")
require("lookandfeel")
require("rules")
require("theme")       -- etkin tema (Meta+Shift+A)
require("keybinds")
require("autostart")
