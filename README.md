<div align="center">

<img src="assets/hero.png" alt="Cathedral of Magic — A Harry Potter Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# Cathedral of Magic for Omarchy

**A Harry Potter Theme — Deep CarbonOLED black (`#050608`) framed by backlit gothic stained-glass jewel tones: Patronus Blue (`#38BDF8`), Golden Snitch Amber (`#FBBF24`), Basilisk Emerald (`#10B981`), and Fawkes Crimson (`#DC2626`) on Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-38bdf8?style=for-the-badge&labelColor=050608)](https://omarchy.org/)
[![Mode: Dark OLED](https://img.shields.io/badge/Mode-CarbonOLED%20Dark-fbbf24?style=for-the-badge&labelColor=050608)](#color-palette--wcag-contrast-matrix)
[![26 Cathedral Plates](https://img.shields.io/badge/Wallpapers-26%20Plates%202880%C3%971800-38bdf8?style=for-the-badge&labelColor=050608)](#26-plate-28801800-stained-glass-cathedral-gallery-webp)
[![Hyprland](https://img.shields.io/badge/Hyprland-Patronus%20%E2%86%92%20Snitch%2045%C2%B0-fbbf24?style=for-the-badge&labelColor=050608)](https://hyprland.org/)
[![Cursors](https://img.shields.io/badge/Cursors-ElderWand-10b981?style=for-the-badge&labelColor=050608)](#custom-cursor-pack--elderwand)
[![Art Credit](https://img.shields.io/badge/Stained%20Glass%20Art-%40ItsDone2000-dc2626?style=for-the-badge&labelColor=050608)](CREDITS.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-7a8499?style=for-the-badge&labelColor=050608)](LICENSE)
[![More Themes](https://img.shields.io/badge/Techaeris-Omarchy%20Themes-38bdf8?style=for-the-badge&labelColor=050608)](https://techaeris.com/omarchy-themes-github/)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-cathedral-of-magic
```

</div>

---

## Design Philosophy

**Cathedral of Magic** (`cathedral-of-magic` — *A Harry Potter Theme*) turns an OLED desktop into a midnight gothic cathedral lit solely through luminous wizarding stained glass:

- **True-Black CarbonOLED Stone Canvas (`#050608` / `#000000`):** Keeps OLED margins pitch black while **Lead Came Shadow (`#0D0F14`)** elevates panels, cards, and modals and **Frosted Parchment (`#E8ECF2`, `17.3:1` WCAG AAA)** keeps typography razor-sharp.
- **Jewel-Tone Stained-Glass Accent Hierarchy:** **Patronus / Moonlight Blue (`#38BDF8` / `#0EA5E9`)** drives primary focus and active borders; **Golden Snitch / Candlelight Amber (`#FBBF24` / `#F59E0B`)** illuminates secondary accents and highlights; **Slytherin / Basilisk Emerald (`#10B981` / `#22C55E`)** marks success and git diffs; **Gryffindor / Fawkes Crimson (`#DC2626` / `#EF4444`)** signals alerts and urgent indicators.
- **26 Native `2880×1800` Stained-Glass Cathedral Wallpapers:** 18 solo plates (`01`–`11` and `17`–`23`) frame each of **@ItsDone2000**'s vertical stained-glass artworks intact at their exact natural 1:2 portrait aspect ratio in an **alternating left/right editorial split layout** (odd plates left-aligned, even plates right-aligned) with a balanced cathedral nameplate in the open opposite half. 8 bonus multi-window plates (`12`–`16` and `24`–`26`) pair complementary windows into **Waybar-cleared cathedral wall diptychs & triptychs**.

Built natively on Omarchy 4.6's `colors.toml` + `shell.toml` template engine—shipping **zero forbidden `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Included

- **Omarchy 4.6+ Native Palette ([`colors.toml`](colors.toml)):** Drives `45deg` Patronus Blue → Golden Snitch Amber active Hyprland borders, **Ghostty**, **Foot**, **Alacritty**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and keyboard RGB directly via Omarchy's template engine.
- **Omarchy 4.6+ Shell, Walker, Notifications & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** CarbonOLED bar, launcher/Walker, desktop menus, Mako/notifications, OSD, polkit, image picker, and lockscreen styling.
- **System Monitors, Browser, GTK, Strata & Discord ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`gtk.css`](gtk.css), [`icons.theme`](icons.theme), [`cursor.theme`](cursor.theme), [`strata.toml`](strata.toml), [`vencord.theme.css`](vencord.theme.css)):** Cohesive OLED jewel-tone theming across desktop apps.
- **26 Stained-Glass Cathedral `2880×1800` WebP Wallpapers ([`backgrounds/`](backgrounds/)):** 18 alternating split-layout solo lancets + 8 Waybar-cleared cathedral wall diptychs/triptychs generated reproducibly via [`scripts/generate-wallpapers.py`](scripts/generate-wallpapers.py) and [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh).
- **Custom Dual Cursor Pack ([`cursors/ElderWand/`](cursors/ElderWand/)):** Multi-size XCursor (`24`, `32`, `48` px, 94 entries/symlinks) + native SVG Hyprcursor (`24` `.hlc` archives) with an 8-frame rotating Cathedral Rose / Deathly Hallows orbital spinner.
- **2 Lockscreen Explorer QML Presets ([`lock-designs/PatronusArch.qml`](lock-designs/PatronusArch.qml) & [`lock-designs/GreatHallAmber.qml`](lock-designs/GreatHallAmber.qml)):** Backlit Patronus Blue gothic pointed-arch frame and warm Great Hall candlelight amber/crimson rail.
- **Fastfetch & Theme Hook ([`fastfetch/config.jsonc`](fastfetch/config.jsonc), [`ascii/cathedral-of-magic.txt`](ascii/cathedral-of-magic.txt), [`hooks/65-fastfetch-sync`](hooks/65-fastfetch-sync)):** Stained-glass lancet & Hallows ASCII logo synced automatically on `omarchy-theme-set cathedral-of-magic`.
- **Custom ASCII Screensaver ([`screensaver/cathedral-of-magic.txt`](screensaver/cathedral-of-magic.txt)):** Zero-wrap `68×20` gothic stained-glass cathedral window block art styled for `#38BDF8`, `#FBBF24`, `#10B981`, and `#DC2626`.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Cathedral of Magic Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6+ CarbonOLED desktop featuring Hero Plate 01 (<code>01-harry-potter-patronus.webp</code>), 45° Patronus Blue → Golden Snitch Amber active Hyprland border, Ghostty Fastfetch telemetry, and Jewel-Tone Palette Matrix</em>
</div>

---

## Application Launcher, Context Menu & Notifications

<div align="center">
  <img src="assets/launcher-menu-preview.webp" alt="Cathedral of Magic Application Launcher and Desktop Menu Preview" width="100%" />
  <br />
  <em>Omarchy 4.6+ shell launcher (Walker), context menu, and notification chrome styled from <code>shell.toml</code> over Plate 02 (<code>02-hogwarts-and-hedwig.webp</code>)</em>
</div>

---

## Color Palette — WCAG Contrast Matrix

All foreground and semantic accent colors are validated against **CarbonOLED Black (`#050608`)** via `omarchy agent look theme` (`problems: none`).

| Role | Name | Hex | Contrast on `#050608` |
| :--- | :--- | :---: | :---: |
| Canvas / Background (`color0`) | CarbonOLED Black | `#050608` | — |
| Elevated Surface | Lead Came Shadow | `#0D0F14` | — |
| Primary Accent (`color4`) | Patronus / Moonlight Blue | `#38BDF8` | `9.9:1` (AAA) |
| Deep Primary (`color6`) | Deep Patronus Blue | `#0EA5E9` | `7.2:1` (AAA) |
| Secondary Accent (`color3`) | Golden Snitch Amber | `#FBBF24` | `12.1:1` (AAA) |
| Warm Secondary (`orange`) | Candlelight Amber | `#F59E0B` | `9.5:1` (AAA) |
| Alert / Urgent Badge | Gryffindor / Fawkes Crimson | `#DC2626` | `4.0:1` (AA Large / UI) |
| Terminal Red (`color1`) | Fawkes Bright Crimson | `#EF4444` | `4.9:1` (AA) |
| Success / Git Diff (`color2`) | Slytherin / Basilisk Emerald | `#10B981` | `8.0:1` (AAA) |
| Bright Emerald (`color10`) | Venom Emerald | `#22C55E` | `9.3:1` (AAA) |
| Foreground / Ink (`color7`) | Frosted Parchment | `#E8ECF2` | `17.3:1` (AAA) |
| Muted / Dark Foreground | Lead Slate | `#7A8499` | `5.4:1` (AA) |
| Hyprland Active Border | Patronus → Snitch (`45deg`) | `#38BDF8` → `#FBBF24` | — |

---

## 26-Plate `2880×1800` Stained-Glass Cathedral Gallery (WebP)

Source stained-glass artwork by **@ItsDone2000**. Solo plates (`01`–`11`, `17`–`23`) alternate cleanly between **left-aligned** (odd) and **right-aligned** (even) gothic lancets with editorial nameplates in the open CarbonOLED half; multi-window plates (`12`–`16`, `24`–`26`) combine complementary windows into diptychs & triptychs with top Waybar clearance. Click any preview to open the full `2880×1800` WebP master.

<div align="center">

#### Hero Plate `01 / 26` — *HARRY POTTER: EXPECTO PATRONUM* (`2880×1800` WebP, Left-Aligned Split)

[![Plate 01 Harry Potter Patronus](assets/preview-01-harry-potter-patronus.webp)](backgrounds/01-harry-potter-patronus.webp)

</div>

| `PLATE 02 / 26` *(Right)*<br/>*Hogwarts & Hedwig* | `PLATE 03 / 26` *(Left)*<br/>*Dumbledore & Fawkes* | `PLATE 04 / 26` *(Right)*<br/>*Hermione Granger* |
| :---: | :---: | :---: |
| [![Plate 02](assets/preview-02-hogwarts-and-hedwig.webp)](backgrounds/02-hogwarts-and-hedwig.webp) | [![Plate 03](assets/preview-03-dumbledore-and-fawkes.webp)](backgrounds/03-dumbledore-and-fawkes.webp) | [![Plate 04](assets/preview-04-hermione-granger-time-turner.webp)](backgrounds/04-hermione-granger-time-turner.webp) |

| `PLATE 05 / 26` *(Left)*<br/>*Harry Potter — Golden Snitch* | `PLATE 06 / 26` *(Right)*<br/>*Rubeus Hagrid* | `PLATE 07 / 26` *(Left)*<br/>*Hogwarts Express* |
| :---: | :---: | :---: |
| [![Plate 05](assets/preview-05-harry-potter-golden-snitch.webp)](backgrounds/05-harry-potter-golden-snitch.webp) | [![Plate 06](assets/preview-06-rubeus-hagrid.webp)](backgrounds/06-rubeus-hagrid.webp) | [![Plate 07](assets/preview-07-hogwarts-express.webp)](backgrounds/07-hogwarts-express.webp) |

| `PLATE 08 / 26` *(Right)*<br/>*Luna Lovegood & Thestral* | `PLATE 09 / 26` *(Left)*<br/>*Sirius Black — Padfoot* | `PLATE 10 / 26` *(Right)*<br/>*The Basilisk — Chamber of Secrets* |
| :---: | :---: | :---: |
| [![Plate 08](assets/preview-08-luna-lovegood-thestral.webp)](backgrounds/08-luna-lovegood-thestral.webp) | [![Plate 09](assets/preview-09-sirius-black-padfoot.webp)](backgrounds/09-sirius-black-padfoot.webp) | [![Plate 10](assets/preview-10-the-basilisk-chamber-of-secrets.webp)](backgrounds/10-the-basilisk-chamber-of-secrets.webp) |

| `PLATE 11 / 26` *(Left)*<br/>*Lord Voldemort — The Dark Mark* | `PLATE 12 / 26` *(Diptych)*<br/>*Light & Dark* | `PLATE 13 / 26` *(Triptych)*<br/>*Wizards & Legends* |
| :---: | :---: | :---: |
| [![Plate 11](assets/preview-11-lord-voldemort-dark-mark.webp)](backgrounds/11-lord-voldemort-dark-mark.webp) | [![Plate 12](assets/preview-12-light-and-dark.webp)](backgrounds/12-light-and-dark.webp) | [![Plate 13](assets/preview-13-wizards-and-legends.webp)](backgrounds/13-wizards-and-legends.webp) |

| `PLATE 14 / 26` *(Triptych)*<br/>*Guardians & Creatures* | `PLATE 15 / 26` *(Triptych)*<br/>*The Journey to Hogwarts* | `PLATE 16 / 26` *(Diptych)*<br/>*Phoenix & Serpent* |
| :---: | :---: | :---: |
| [![Plate 14](assets/preview-14-guardians-and-creatures.webp)](backgrounds/14-guardians-and-creatures.webp) | [![Plate 15](assets/preview-15-the-journey-to-hogwarts.webp)](backgrounds/15-the-journey-to-hogwarts.webp) | [![Plate 16](assets/preview-16-phoenix-and-serpent.webp)](backgrounds/16-phoenix-and-serpent.webp) |

| `PLATE 17 / 26` *(Left)*<br/>*Hedwig — The Hogwarts Letter* | `PLATE 18 / 26` *(Right)*<br/>*Dobby — A Free Elf* | `PLATE 19 / 26` *(Left)*<br/>*Luna — Spectrespecs & Hare Patronus* |
| :---: | :---: | :---: |
| [![Plate 17](assets/preview-17-hedwig-hogwarts-letter.webp)](backgrounds/17-hedwig-hogwarts-letter.webp) | [![Plate 18](assets/preview-18-dobby-the-free-elf.webp)](backgrounds/18-dobby-the-free-elf.webp) | [![Plate 19](assets/preview-19-luna-lovegood-hare-patronus.webp)](backgrounds/19-luna-lovegood-hare-patronus.webp) |

| `PLATE 20 / 26` *(Right)*<br/>*The Burrow — Home of the Weasleys* | `PLATE 21 / 26` *(Left)*<br/>*Hogsmeade — Winter with the Golden Trio* | `PLATE 22 / 26` *(Right)*<br/>*The Ford Anglia* |
| :---: | :---: | :---: |
| [![Plate 20](assets/preview-20-the-burrow.webp)](backgrounds/20-the-burrow.webp) | [![Plate 21](assets/preview-21-winter-in-hogsmeade.webp)](backgrounds/21-winter-in-hogsmeade.webp) | [![Plate 22](assets/preview-22-flying-ford-anglia.webp)](backgrounds/22-flying-ford-anglia.webp) |

| `PLATE 23 / 26` *(Left)*<br/>*Hermione Granger — The Yule Ball* | `PLATE 24 / 26` *(Triptych)*<br/>*Winter at Hogwarts* | `PLATE 25 / 26` *(Triptych)*<br/>*Flights of Magic* |
| :---: | :---: | :---: |
| [![Plate 23](assets/preview-23-hermione-yule-ball.webp)](backgrounds/23-hermione-yule-ball.webp) | [![Plate 24](assets/preview-24-winter-at-hogwarts.webp)](backgrounds/24-winter-at-hogwarts.webp) | [![Plate 25](assets/preview-25-flights-of-magic.webp)](backgrounds/25-flights-of-magic.webp) |

<div align="center">

#### `PLATE 26 / 26` *(Diptych)* — *WONDER & FREEDOM* (`Dobby` & `Luna Lovegood`)

[![Plate 26 Wonder and Freedom](assets/preview-26-wonder-and-freedom.webp)](backgrounds/26-wonder-and-freedom.webp)

</div>

See [`CREDITS.md`](CREDITS.md) for the complete 26-plate mapping and source artwork index.

---

## Custom Cursor Pack — `ElderWand`

<div align="center">
  <img src="assets/cursor-preview.webp" alt="ElderWand Custom Cursor Pack Preview" width="100%" />
</div>

The bundled **`ElderWand`** cursor pack ships both **multi-size XCursor** (`24`, `32`, `48` px, 94 entries & symlinks) and **native SVG Hyprcursor** (`24` `.hlc` archives) in [`cursors/ElderWand/`](cursors/ElderWand/) with validated `index.theme` and `manifest.hl` metadata:

- **Pointer (`default` / `left_ptr`):** Dark-lead CarbonOLED (`#050608` / `#0D0F14`) gothic geometry with Patronus Blue (`#38BDF8`) outer rim, Elder-Wand shaft nodes, and Golden Snitch Amber (`#FBBF24`) tip spark & chevron inlay.
- **Wait / Progress Spinner:** 8-frame rotating Cathedral Rose & Deathly Hallows orbital spinner cycling `#38BDF8` → `#FBBF24` → `#10B981`.

```bash
mkdir -p ~/.icons ~/.local/share/icons
cp -a cursors/ElderWand ~/.icons/ElderWand
cp -a cursors/ElderWand ~/.local/share/icons/ElderWand
hyprctl setcursor ElderWand 24
gsettings set org.gnome.desktop.interface cursor-theme "ElderWand"
```

---

## Lockscreen Explorer QML Presets

Two custom QML lockscreen presets are included in [`lock-designs/`](lock-designs/) for **Omarchy Lockscreen Explorer**:

| `PatronusArch.qml` — Backlit Gothic Arch | `GreatHallAmber.qml` — Candlelight Amber Rail |
| :---: | :---: |
| ![PatronusArch Lockscreen Preview](assets/lockscreen-patronus-arch.webp) | ![GreatHallAmber Lockscreen Preview](assets/lockscreen-great-hall-amber.webp) |
| Centered Canvas-drawn backlit gothic pointed-arch stained-glass frame with rose oculus & Hallows finial, glowing Patronus Blue (`#38BDF8`) clock typography, and `ALOHOMORA // PASSCODE` entry. | Asymmetric bottom-left Great Hall candlelight rail featuring a Canvas-drawn floating-candle shield crest, warm Golden Snitch Amber (`#FBBF24`) clock, and subtle Gryffindor Crimson (`#DC2626`) accents. |

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/PatronusArch.qml lock-designs/GreatHallAmber.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

---

## Fastfetch Telemetry & Theme Hook

<div align="center">
  <img src="assets/fastfetch-preview.webp" alt="Cathedral of Magic Fastfetch Preview" width="90%" />
</div>

[`fastfetch/config.jsonc`](fastfetch/config.jsonc) pairs the custom stained-glass lancet & Hallows ASCII logo ([`ascii/cathedral-of-magic.txt`](ascii/cathedral-of-magic.txt) & [`fastfetch/cathedral-of-magic.txt`](fastfetch/cathedral-of-magic.txt)) with true-color `#38BDF8`, `#FBBF24`, `#10B981`, and `#DC2626` telemetry. Installing [`hooks/65-fastfetch-sync`](hooks/65-fastfetch-sync) switches Fastfetch automatically whenever you run `omarchy-theme-set cathedral-of-magic`.

---

## Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="Cathedral of Magic Custom ASCII Screensaver Preview" width="88%" />
</div>

[`screensaver/cathedral-of-magic.txt`](screensaver/cathedral-of-magic.txt) provides zero-wrap `68×20` gothic stained-glass cathedral window UTF-8 block art styled for `omarchy-screensaver` / `tte` in `#38BDF8`, `#FBBF24`, `#10B981`, and `#DC2626`.

```bash
cp ~/.config/omarchy/branding/screensaver.txt ~/.config/omarchy/branding/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)
cp screensaver/cathedral-of-magic.txt ~/.config/omarchy/branding/screensaver.txt
```

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-cathedral-of-magic
```

### Option 2: Full Local Install (Includes Hooks, Lockscreen QML Presets, Strata Palette & Optional `ElderWand` Cursors)

```bash
git clone https://github.com/techaeris/omarchy-theme-cathedral-of-magic.git
cd omarchy-theme-cathedral-of-magic
./install.sh --install-cursor
omarchy-theme-set cathedral-of-magic
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

---

## Credits & License

- **Source Stained-Glass Artwork:** **[@ItsDone2000](https://x.com/ItsDone2000)**
- **Theme Engineering, Cathedral Framing Pipeline, `ElderWand` Cursors, QML Lockscreens, Fastfetch & Screensaver:** **Alex Hernandez / Techaeris**
- Released under the **MIT License** (see [`LICENSE`](LICENSE)). See [`CREDITS.md`](CREDITS.md) for the complete 26-plate index and artwork disclaimer.

---

<div align="center">

Explore more custom Omarchy themes at **[techaeris.com/omarchy-themes-github](https://techaeris.com/omarchy-themes-github/)**

</div>
