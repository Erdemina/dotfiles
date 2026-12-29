# dotfiles — Hyprland alongside KDE Plasma (CachyOS)

[🇹🇷 Türkçe](README.tr.md)

A second desktop for CachyOS / Arch machines that already run **KDE Plasma**.
You keep Plasma exactly as it is and get a full **Hyprland** session next to it —
both selectable from the login screen, both sharing the same wallpaper, cursor,
theme and the KDE apps you already use.

```
┌ login screen ──────────────┐
│  Plasma (Wayland)  ←  untouched
│  Hyprland          ←  this repo
└────────────────────────────┘
```

## What you get

| Piece | Choice | Why |
|---|---|---|
| Compositor | **Hyprland 0.56+** (Lua config, `.conf` is deprecated) | modular `hypr/*.lua` |
| Wallpaper | **synced with KDE** | `hypr/scripts/wallpaper.sh` reads Plasma's config; changing it in Hyprland writes back to Plasma desktop + lock screen |
| Bar | waybar | workspaces, now playing with a live sound wave, brightness/volume, clock/weather, cpu/mem/temp, net, tray, battery. Clicking a pill opens a panel that grows out of it (`waybar/panel.py`): mini player (with a floating cover), calendar, weather, volume mixer, system, Wi-Fi, power |
| Launcher | rofi 2 (native Wayland) | `Meta+R` |
| Terminal | ghostty | Catppuccin Mocha, 78% opacity + blur, Konsole-style tab/split keys |
| Lock / idle | hyprlock + hypridle | lock screen uses the KDE wallpaper too |
| Notifications | mako | |
| Clipboard | cliphist | `Meta+V`, like Klipper |
| Screenshots | frozen screen (grim + `screen-freeze.py`) + slurp → **satty** editor (`Meta+Shift+W` region — same key set in KDE for Spectacle) | Spectacle refuses non-KWin Wayland |
| Files / auth / tray | Dolphin, polkit-kde-agent, KDE Connect, nm-applet, blueman | |
| Qt theming | `QT_QPA_PLATFORMTHEME=kde` | Qt apps read your `kdeglobals` → Breeze Dark, icons, fonts identical to Plasma |
| Secrets | Secret portal → **KWallet** (`xdg-desktop-portal/hyprland-portals.conf`) | Chromium-based browsers keep their cookies/passwords — no re-login when switching from Plasma |
| Settings | `Meta+I` rofi menu (`hypr/scripts/settings.sh`) | display layout, per-output refresh rate and Waybar visibility first; wallpaper, border colour, gaps, blur, animations, keyboard layout, power profile, edit configs, sync to dotfiles |

Look: gradient borders taken from the wallpaper, 12px gaps, rounding 10, light blur.

## Install

```sh
git clone https://github.com/Erdemina/dotfiles ~/dotfiles
cd ~/dotfiles
./install.sh            # packages (sudo) + copies configs into ~/.config
```

Options: `--link` (symlink instead of copy, repo stays the source of truth),
`--no-pkgs` (skip pacman), `--dry-run`.

The installer backs up anything it replaces to `~/.config/<name>.bak-<timestamp>`,
picks your keyboard layout from `localectl`, seeds the wallpaper from Plasma and
runs `Hyprland --verify-config`. Reboot, choose **Hyprland** on the login screen.

### Requirements
CachyOS or Arch, KDE Plasma 6 installed, Wayland. Hyprland ≥ 0.55 (Lua config).

## Keybindings

Priority: custom shortcuts from my KDE setup → KDE defaults → old dotfiles.

| Keys | Action |
|---|---|
| `Meta+Q` / `Meta+Enter` | terminal |
| `Meta+R` | app launcher |
| `Meta+E` | Dolphin |
| `Meta+C` / `Alt+F4` | close window |
| `Meta+F` | fullscreen · `Meta+PgUp` maximize · `Meta+PgDn` send to the other monitor (scratchpad if there is only one) |
| `Meta+1..0` / `Meta+Shift+1..0` | go to / move to workspace pair (laptop 2N-1, HDMI 2N) · `Meta+Ctrl+←/→` prev/next |
| `Meta+←↑↓→` / `+Shift` / `+Ctrl+Shift` | focus / move / resize |
| `Alt+Tab`, `Meta+Tab` | cycle windows |
| `Meta+V` | clipboard history · `Meta+Shift+V` toggle floating |
| `Meta+S` / `Meta+Shift+S` | scratchpad show / send |
| `Meta+G` | tabbed group · `Meta+P` pseudotile · `Meta+J` toggle split · `Meta+Shift+P` pin |
| `Print` / `Meta+Shift+Print` / `Meta+Print` | screenshot full / region / window (satty) · `Meta+Shift+W` region |
| `Meta+Space` | Nashi file wheel for selected or dragged files, if Nashi is installed · `Meta+Alt+Space` file actions (KDE Connect, LocalSend) |
| `Meta+L` | lock · `Meta+M`, `Ctrl+Alt+Del` power menu |
| `Meta+I` / `Meta+Shift+M` | settings menu · `Meta+R` apps, `>` for commands (`hypr/scripts/commands.sh`) · `Meta+Shift+B` wallpaper picker (syncs to KDE) · `Meta+Shift+N` dismiss notifications |
| 3-finger swipe | workspaces (horizontal), fullscreen (up), close (down) |

`hyprctl binds` lists everything with descriptions.

Lock commands run through `systemd-cat`. Read Hyprlock output with
`journalctl --user -t hyprlock -b`; use `-b -1` for the previous boot.
Hypridle waits for the session-lock notification before sleep with `inhibit_sleep = 3`.
Before requesting the lock, Hypridle turns the displays off to hide the lock-screen
transition. It still requests the lock if display blanking fails. After wake,
it turns the displays back on; the session-lock wait remains enabled.
These settings and logging do not by themselves establish the cause of a lock-client crash.

The bar's caffeine button (`waybar/scripts/caffeine.sh`) runs
`caffeine-idle.service`, a transient user unit holding a logind `idle`
inhibitor. hypridle honors it even when the bar is hidden (fullscreen), so the
screen does not dim, lock or turn off. It does not block `systemctl suspend`.

## Display layout

`Meta+I` → **Displays**: drag screens above, below or beside each other. Nearby
edges snap together. Select each screen to choose a supported resolution/refresh
rate and whether Waybar appears there (at least one screen must retain Waybar).
**Apply** writes the positions/modes to `~/.config/hypr/monitors.lua` and Waybar's
output list to `~/.config/waybar/config`, then reloads the session. **Cancel**
leaves both unchanged. Disconnected outputs use the existing `preferred/auto`
fallback until connected and configured. Use **Save to dotfiles** in Settings
to copy your choices into the repository.

## Wallpaper sync — how it works

Plasma is the single source of truth. `hypr/scripts/wallpaper.sh`:

- `current` — reads the desktop containment's `Image` from `plasma-org.kde.plasma.desktop-appletsrc`
- `apply` — run at Hyprland start: writes `hyprpaper.conf` + `wallpaper.conf` (for hyprlock) and starts hyprpaper
- `set <file>` — writes Plasma desktop (`plasma-apply-wallpaperimage` if Plasma is running, else `kwriteconfig6`) + lock screen, then hyprpaper
- `pick` — rofi picker over `~/Pictures/Wallpapers` and `/usr/share/wallpapers/cachyos-wallpapers`

`apply`, `set` and the picker preview also colour the borders: `wallpaper-colors.py` finds the two main hues of
the image and `border-color.sh` writes them to Hyprland, hyprlock, mako, rofi and ghostty (Waybar reads them from
`lookandfeel.lua`). A colour picked by hand in `Meta+I` → Border colour is remembered for that wallpaper;
"From wallpaper" goes back to the automatic one.

Change the wallpaper in Plasma → Hyprland picks it up on next login. Change it in Hyprland → Plasma has it immediately.

## Layout

```
hypr/         hyprland.lua (entry) → monitors, environment, input, lookandfeel, rules, keybinds, autostart
              hyprlock.conf, hypridle.conf, scripts/{wallpaper,powermenu}.sh
waybar/       config, style.css, panel.py, mediaplayer.py, weather.py, scripts/
rofi/  ghostty/  mako/
autostart/    blueman.desktop with NotShowIn=KDE (no duplicate tray icon in Plasma)
xdg-desktop-portal/  hyprland-portals.conf — Secret → kwallet, FileChooser → kde
install.sh
```

Things you may want to edit: `hypr/monitors.lua` (my laptop panel is eDP-1 1920×1200; the empty-output rule covers everything else),
weather city in the weather panel, `hypr/keybinds.lua` terminal.

## Credits
Old config this grew from: my previous Hyprland dotfiles (hyprlang era). Hyprland wiki for the Lua API.

## FL Studio (Bottles)

`hypr/fl-studio.lua` tiles FL's main window and keeps its menus visible. `fl-studio/build.sh` builds a patched
copy of the proton-cachyos runner so OpenGL/Direct3D plugins (Vital, Serum 2) do not vanish while dragged.
