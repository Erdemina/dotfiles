# dotfiles — KDE Plasma'nın yanına Hyprland (CachyOS)

[🇬🇧 English](README.md)

Zaten **KDE Plasma** kullanan CachyOS / Arch makineler için ikinci bir masaüstü.
Plasma'ya hiç dokunmadan yanına tam bir **Hyprland** oturumu gelir — ikisi de
giriş ekranından seçilir, aynı duvar kağıdını, imleci, temayı ve zaten kullandığın
KDE uygulamalarını paylaşır.

```
┌ giriş ekranı ──────────────┐
│  Plasma (Wayland)  ←  dokunulmadı
│  Hyprland          ←  bu repo
└────────────────────────────┘
```

## Neler var

| Parça | Seçim | Neden |
|---|---|---|
| Compositor | **Hyprland 0.56+** (Lua config, `.conf` artık deprecated) | modüler `hypr/*.lua` |
| Duvar kağıdı | **KDE ile senkron** | `hypr/scripts/wallpaper.sh` Plasma'nın config'ini okur; Hyprland'de değiştirince Plasma masaüstü + kilit ekranına da yazar |
| Çubuk | waybar | çalışma alanları, medya, hava, cpu/ram/sıcaklık, ağ, pil, ses, tepsi, güç |
| Başlatıcı | rofi 2 (yerel Wayland) | `Meta+R` |
| Terminal | ghostty | Catppuccin Mocha, 78% opacity + blur, Konsole-style tab/split keys |
| Kilit / boşta | hyprlock + hypridle | kilit ekranı da KDE duvar kağıdını kullanır |
| Bildirim | mako | |
| Pano | cliphist | Klipper gibi `Meta+V` |
| Ekran görüntüsü | donuk ekran (grim + `screen-freeze.py`) + slurp → **satty** düzenleyici (`Meta+Shift+W` bölge — KDE'de Spectacle için aynı tuş) | Spectacle KWin dışı Wayland'i reddediyor |
| Dosya / yetki / tepsi | Dolphin, polkit-kde-agent, KDE Connect, nm-applet, blueman | |
| Qt teması | `QT_QPA_PLATFORMTHEME=kde` | Qt uygulamaları `kdeglobals`'ı okur → Breeze Dark, ikonlar, fontlar Plasma ile birebir |
| Gizli anahtarlar | Secret portal → **KWallet** (`xdg-desktop-portal/hyprland-portals.conf`) | Chromium tabanlı tarayıcılar çerez/parolalarını korur — Plasma'dan geçince tekrar giriş yok |
| Ayarlar | `Meta+I` rofi menüsü (`hypr/scripts/settings.sh`) | ilk sırada ekran düzeni, ekran başına Hz ve Waybar seçimi; ayrıca duvar kağıdı, kenarlık rengi, boşluk, blur, animasyon, klavye düzeni, güç profili, config düzenle, dotfiles'a kaydet |

Görünüm: mavi→gök mavisi gradient kenarlık, 12px boşluk, 10px yuvarlatma, hafif blur.

## Kurulum

```sh
git clone https://github.com/Erdemina/dotfiles ~/dotfiles
cd ~/dotfiles
./install.sh            # paketler (sudo) + config'leri ~/.config'e kopyalar
```

Seçenekler: `--link` (kopya yerine symlink, repo kaynak kalır),
`--no-pkgs` (pacman adımını atla), `--dry-run`.

Betik değiştirdiği her şeyi `~/.config/<ad>.bak-<zaman>` olarak yedekler,
klavye düzenini `localectl`'den alır, ilk duvar kağıdını Plasma'dan çeker ve
`Hyprland --verify-config` çalıştırır. Yeniden başlat, giriş ekranında **Hyprland**'i seç.

### Gereksinimler
CachyOS veya Arch, KDE Plasma 6 kurulu, Wayland. Hyprland ≥ 0.55 (Lua config).

## Kısayollar

Öncelik: kendi KDE kurulumumdaki özel kısayollar → KDE varsayılanları → eski dotfiles.

| Tuş | İşlev |
|---|---|
| `Meta+Q` / `Meta+Enter` | terminal |
| `Meta+R` | uygulama başlatıcı |
| `Meta+E` | Dolphin |
| `Meta+C` / `Alt+F4` | pencereyi kapat |
| `Meta+F` | tam ekran · `Meta+PgUp` büyüt · `Meta+PgDn` diğer monitöre gönder (tek monitörde scratchpad) |
| `Meta+1..0` / `Meta+Shift+1..0` | çalışma alanı çiftine git / taşı (laptop 2N-1, HDMI 2N) · `Meta+Ctrl+←/→` önceki/sonraki |
| `Meta+←↑↓→` / `+Shift` / `+Ctrl+Shift` | odak / taşı / boyutlandır |
| `Alt+Tab`, `Meta+Tab` | pencereler arasında gez |
| `Meta+V` | pano geçmişi · `Meta+Shift+V` yüzen/döşeli |
| `Meta+S` / `Meta+Shift+S` | scratchpad göster / gönder |
| `Meta+G` | sekmeli grup · `Meta+P` pseudotile · `Meta+J` bölme yönü · `Meta+Shift+P` sabitle |
| `Print` / `Meta+Shift+Print` / `Meta+Print` | görüntü tam / bölge / pencere (satty) · `Meta+Shift+W` bölge |
| `Meta+Space` | seçili ya da sürüklenen dosyalar için Nashi çarkı (Nashi kuruluysa) · `Meta+Alt+Space` dosya işlemleri (KDE Connect, LocalSend) |
| `Meta+L` | kilitle · `Meta+M`, `Ctrl+Alt+Del` güç menüsü |
| `Meta+I` / `Meta+Shift+M` | ayar menüsü · `Meta+R` uygulamalar, `>` ile komutlar (`hypr/scripts/commands.sh`) · `Meta+Shift+B` duvar kağıdı seçici (KDE'ye de yazar) · `Meta+Shift+N` bildirimleri kapat |
| 3 parmak kaydırma | çalışma alanı (yatay), tam ekran (yukarı), kapat (aşağı) |

`hyprctl binds` hepsini açıklamalarıyla listeler.

Kilit komutları `systemd-cat` ile çalışır. Hyprlock çıktısı için
`journalctl --user -t hyprlock -b` kullan. Önceki açılış için `-b -1` kullan.
Hypridle, uyku öncesinde kilidin hazır olmasını `inhibit_sleep = 3` ile bekler.
Hypridle, kilit ekranının kısa süre görünmesini önlemek için önce ekranları kapatır.
Ekran kapatma komutu başarısız olsa da kilitleme isteğini gönderir.
Uyanınca ekranları açar. Uyku öncesinde kilidin hazır olmasını beklemeye devam eder.
Bu ayar ve günlük kaydı, kilit uygulamasının çökme nedenini tek başına kanıtlamaz.

Bardaki caffeine düğmesi (`waybar/scripts/caffeine.sh`) `caffeine-idle.service`
geçici kullanıcı birimini çalıştırır. Birim logind `idle` engeli tutar. Bar
gizliyken de (tam ekran) hypridle bu engele uyar: ekran kararmaz, kilitlenmez,
kapanmaz. Birim `systemctl suspend` komutunu engellemez.

## Ekran düzeni

`Meta+I` → **Displays**: ekranları fareyle sürükleyip üste, alta veya yana yerleştir.
Üstteki mod listesinden **Genişlet** veya **Yansıt · kaynak: ekran adı** seç.
Yansıtma, kaynak ekranın görüntüsünü diğer bağlı ekranlarda gösterir.
**Uygula** seçimi kalıcı kaydeder. **Genişlet** ile ayrı ekran düzenine dön.
Yakın kenarlar hizalanır; her ekranı seçip desteklediği çözünürlük/Hz modunu ve
Waybar'ın o ekranda görünüp görünmeyeceğini ayarla; tüm ekranlarda kapatabilirsin.
**Uygula** konumları ve modları `~/.config/hypr/monitors.lua` içine yazar.
Waybar seçimi ekran kombinasyonu başına `~/.local/state/hypr/display-waybar.json`
dosyasında saklanır. Ekran takılıp çıkarılınca ve oturum açılınca seçilen
kombinasyonun Waybar ayarı otomatik geri gelir; ilk kez görülen kombinasyonda
Waybar bütün ekranlarda açıktır. Eski Waybar seçimi ilk çalıştırmada taşınır.
**Vazgeç** hiçbir şeyi değiştirmez. Açılışta bağlı olmayan ekranlar genel
`preferred/auto` kuralını kullanır. Değişiklikleri repoya almak için ayarlar
menüsündeki **Save to dotfiles**'ı kullan; Waybar tercihleri yerel durum
dosyasında kalır.

Her ekran için **Çalışma alanı** listesinden `Serbest (mevcut davranış)` veya
`Yapışkan yan ekran (hep görünür)` seçebilirsin. Yapışkan mod, seçilen ekranın
mevcut görüntüsünü korur: harici ekranda 2–5 arasında geçerken laptop ekranı
ve üzerine fareyle sürükleyip bıraktığın pencereler yerinde kalır. Ayrı bir
masaüstü açman ya da sayı seçmen gerekmez. Hyprland her ekrana teknik olarak
bir çalışma alanı atar; uygulama bu numarayı içeride saklar. `Meta+N`,
önceki/sonraki alan ve Waybar kaydırması, odak yan ekranda olsa bile serbest
ekranın alanını değiştirir. Doğrudan Hyprland komutlarıyla yan ekranın alanını
değiştirmek hâlâ mümkündür (ekran kilidi değil). Seçim ekran kombinasyonu başına
`~/.local/state/hypr/display-workspaces.json` dosyasında saklanır; ekran
çıkarılıp geri takıldığında ilgili kombinasyon geri yüklenir. Bağlı olmayan
ekranların kuralları kaldırılır; `Serbest` seçimi eski davranışı korur. Ayar
Spotify'ı kendiliğinden başlatmaz; penceresini fareyle yan ekrana taşıyabilirsin.

## Duvar kağıdı senkronu nasıl çalışıyor

Tek kaynak Plasma. `hypr/scripts/wallpaper.sh`:

- `current` — `plasma-org.kde.plasma.desktop-appletsrc` içindeki masaüstü containment'ının `Image` değerini okur
- `apply` — Hyprland açılışında çalışır: `hyprpaper.conf` + `wallpaper.conf` (hyprlock için) yazar, hyprpaper'ı başlatır
- `set <dosya>` — Plasma masaüstü (Plasma çalışıyorsa `plasma-apply-wallpaperimage`, değilse `kwriteconfig6`) + kilit ekranı, sonra hyprpaper
- `pick` — `~/Pictures/Wallpapers` ve `/usr/share/wallpapers/cachyos-wallpapers` üzerinden rofi seçici

Plasma'da değiştir → Hyprland bir sonraki girişte alır. Hyprland'de değiştir → Plasma'da anında hazır.

## Dizin yapısı

```
hypr/         hyprland.lua (giriş) → monitors, environment, input, lookandfeel, rules, keybinds, autostart
              hyprlock.conf, hypridle.conf, scripts/{wallpaper,powermenu}.sh
waybar/       config, style.css, panel.py, mediaplayer.py, weather.py, scripts/
rofi/  ghostty/  mako/
autostart/    NotShowIn=KDE'li blueman.desktop (Plasma'da çift tepsi simgesi olmasın)
xdg-desktop-portal/  hyprland-portals.conf — Secret → kwallet, FileChooser → kde
install.sh
```

Düzenlemek isteyebileceklerin: `hypr/monitors.lua` (benim laptop paneli eDP-1 1920×1200; boş output kuralı gerisini kapsar),
`waybar/config` hava durumu şehri, `hypr/keybinds.lua` terminal.

## Teşekkür
Bu config'in büyüdüğü eski Hyprland dotfiles'ım (hyprlang dönemi). Lua API için Hyprland wiki.

## FL Studio (Bottles)

`hypr/fl-studio.lua` FL'nin ana penceresini döşer ve menülerini görünür tutar. `fl-studio/build.sh`, proton-cachyos
runner'ının yamalı bir kopyasını derler; OpenGL/Direct3D eklentileri (Vital, Serum 2) taşınırken kaybolmaz.
