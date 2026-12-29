-- Monitörler: https://wiki.hypr.land/Configuring/Core/Monitors/
-- Dahili panel 1920x1200@60, ölçek 1 (KDE ile aynı).
hl.monitor({ output = "eDP-1", mode = "1920x1200@60", position = "0x0", scale = 1 })
-- Harici monitörler: tercih edilen mod, sağa yerleştir
hl.monitor({ output = "HDMI-A-1", mode = "1920x1080@143.60", position = "1920x0", scale = 1 })
hl.monitor({ output = "",      mode = "preferred",    position = "auto-right", scale = 1 })

-- Display settings: begin
hl.monitor({ output = "eDP-1", mode = "1920x1200@60.00", position = "5517x3771", scale = 1, mirror = "" })
hl.monitor({ output = "DVI-I-1", mode = "1600x1000@90.00", position = "3917x3767", scale = 1, mirror = "" })
-- Display settings: end

-- Display workspaces: begin
hl.workspace_rule({ workspace = "1", monitor = "eDP-1", default = true, persistent = true })
return { ["eDP-1"] = 1 }
-- Display workspaces: end
