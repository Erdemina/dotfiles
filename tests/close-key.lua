-- Meta+C: fare yüzen kapağın üstündeyse kapak çubuğa döner, değilse etkin pencere kapanır. Çalıştırma: lua tests/close-key.lua
local root = arg[0]:match("^(.*)/tests/") or "."
package.path = root .. "/hypr/?.lua;" .. package.path
local binds, done, win, pos, layers = {}, nil, nil, nil, nil
local function any(name)                                  -- bilinmeyen her hl.x.y(...) çağrısını kabul eder
    return setmetatable({}, { __index = function(_, k) return any(name .. "." .. k) end,
                              __call = function(_, a) return { name = name, arg = a } end })
end
hl = setmetatable({
    bind = function(keys, action) binds[keys] = action end,
    dispatch = function(d) done = d end,
    get_active_window = function() return win end,
    get_cursor_pos = function() return pos end,
    get_layers = function() return layers end,
}, { __index = function(_, k) return any(k) end })
dofile(root .. "/hypr/keybinds.lua")

local function press(x, y, fullscreen, mapped)
    win, pos = { fullscreen = fullscreen }, { x = x, y = y }
    layers = mapped == nil and {} or { { mapped = mapped, x = 100, y = 100, w = 190, h = 190 } }
    binds["SUPER + C"]()
    return done.name == "dsp.window.close" and "window" or done.arg:match("cover%-off$")
end
assert(press(150, 150, 0, true) == "cover-off")           -- kapağın üstünde
assert(press(290, 150, 0, true) == "window")              -- hemen yanında
assert(press(150, 150, 0, false) == "window")             -- kapak gizli
assert(press(150, 150, 0, nil) == "window")               -- kapak yok
assert(press(150, 150, 2, true) == "window")              -- tam ekran pencere kapağı örter
print("ok")
