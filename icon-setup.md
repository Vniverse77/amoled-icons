# Agent Icon Setup Guide (`icon-setup.md`)

Ready-to-use instructions and prompts for AI agents to install, verify, uninstall, or extend **Vniverse77/amoled-icons** on any Linux desktop.

- **English:** Paste one of the prompts below into your coding or desktop agent.
- **Türkçe:** Aşağıdaki hazır istemlerden birini kopyalayıp ajana yapıştırabilirsiniz.
- **Türkmençe:** Aşakdaky taýýar görkezmelerden birini göçürip agente berip bilersiňiz.

---

## Repository Contract

- **Repo URL:** `https://github.com/Vniverse77/amoled-icons.git` (default branch: `master`)
- **Asset inventory:** See [`inventory.md`](inventory.md) and [`map/launchers.json`](map/launchers.json) (92 dark `*-amoled.{png,svg}` marks + 9 light `*-amoled-light.{png,svg}` black copies = 101 PNG + 101 SVG, 101 `.desktop` aliases).
- **Installer / Uninstaller:** `./install.sh` (supports `--dry-run`, `--icons-dir`, `--apps-dir`, `--state-dir`, `--mode auto|dark|light`, `--no-switcher`, `--no-refresh`) and `./uninstall.sh`.
- **Light-mode switcher (KDE Plasma):** `scripts/amoled-icon-scheme.py` + `systemd/amoled-icon-scheme.{path,service}`, watching `~/.config/kdeglobals` and switching white marks (`light_variant: true` in `map/launchers.json`) to pure black (`#000000`) when a light scheme is active.

## Non-Negotiable Safety Rules

1. Never use `sudo` and never modify files under `/usr`.
2. If an application only has a system `.desktop` file, copy it to `~/.local/share/applications/` and edit only the user copy.
3. Change only the main `Icon=` line inside `[Desktop Entry]`. Preserve `Exec=` and all launch flags byte-for-byte.
4. Skip applications that are not installed on the current system.
5. Always keep pre-install backups (`~/.local/share/amoled-icons/backups/`) and the manifest (`~/.local/share/amoled-icons/manifest.json`) so uninstall works cleanly.

## Design Specification (When Adding a New App)

- **Background:** 100% transparent. No tile, rounded square, box, frame, rim, glow, or backdrop.
- **Color:** Exactly one flat primary brand color per mark. No gradients, drop shadows, or multicolor logos. Internal cutouts must be transparent, not black.
- **Optical weight:** Consistent padding and dock-size legibility across the set.
- **Light mode:** If the dark-mode mark is pure white (`#FFFFFF`), also produce a pure black (`#000000`) companion named `<stem>-amoled-light.{png,svg}` and set `"light_variant": true` in `map/launchers.json`.
- **Deliverables:** Both `<stem>-amoled.svg` (clean single-color flat vector, no embedded raster) and `<stem>-amoled.png` (`1024x1024` RGBA PNG with all four corner pixels `(0,0)`, `(1023,0)`, `(0,1023)`, `(1023,1023)` having `alpha == 0`).
- **Approval gate:** Before applying a newly drawn icon, render a labeled preview showing both dark and light backgrounds (including ~44px dock size) and wait for human approval.

---

## Prompt 1: Install on a Clean or Existing Linux Desktop

```text
Install the Vniverse77 transparent AMOLED system icon set on this Linux machine:

1. Clone https://github.com/Vniverse77/amoled-icons.git (branch master) into a working folder, or pull the latest master if already cloned.
2. Run `./install.sh --dry-run` first and inspect what will be updated and skipped.
3. Run `./install.sh` (do NOT use sudo and do NOT edit anything under /usr).
4. Verify:
   - Every updated `.desktop` file in `~/.local/share/applications/` points to an existing PNG under `~/.local/share/icons/amoled-icons/png/`.
   - No `Exec=` line was altered.
   - If KDE Plasma and systemd user sessions are active, confirm `amoled-icon-scheme.path` is enabled and running.
5. Report: count of updated launchers, count of skipped apps, switcher status, and backup path.
```

---

## Prompt 2: Verify an Existing Installation

```text
Verify the installed Vniverse77/amoled-icons setup on this machine without changing any desktop files:

1. Read `~/.local/share/amoled-icons/manifest.json`, `~/.local/share/amoled-icons/config.json`, and `~/.local/share/amoled-icons/launchers.json`.
2. For every managed `.desktop` file in `~/.local/share/applications/`:
   - Confirm the `[Desktop Entry]` `Icon=` path exists on disk.
   - Confirm the PNG is 1024x1024 RGBA and all four corner pixels (0,0), (1023,0), (0,1023), (1023,1023) have alpha == 0.
   - If a backup exists in `~/.local/share/amoled-icons/backups/`, confirm `[Desktop Entry]` `Exec=` matches the backup byte-for-byte.
3. Check whether any visible installed `.desktop` launcher is missing from `launchers.json` (list any unmapped apps).
4. If KDE Plasma is installed, check `systemctl --user status amoled-icon-scheme.path` and confirm the 9 light-variant launchers match the active dark or light color scheme.
5. Report pass/fail per check and list any missing or unmapped launchers.
```

---

## Prompt 3: Uninstall Cleanly

```text
Uninstall the Vniverse77/amoled-icons set cleanly from this machine:

1. Run `./uninstall.sh --dry-run` from the cloned `amoled-icons` repo and review the restore plan.
2. Run `./uninstall.sh` (no sudo, no /usr edits).
3. Verify:
   - Pre-existing user launchers were restored from `~/.local/share/amoled-icons/backups/`.
   - Copied system launcher overrides were removed from `~/.local/share/applications/`.
   - `amoled-icon-scheme.path` is disabled and removed, along with `~/.local/bin/amoled-icon-scheme.py`.
   - `~/.local/share/icons/amoled-icons/` and `~/.local/share/amoled-icons/` are removed.
4. Report how many launchers were restored or removed and confirm caches were refreshed.
```

---

## Prompt 4: Add a Newly Installed App in the Exact Same Style

```text
Add a matching transparent single-color icon for a newly installed app using the Vniverse77/amoled-icons style:

1. Inventory visible `.desktop` launchers across user, Flatpak, and system application directories (using each effective launcher ID once). Identify apps whose launcher is not yet in `map/launchers.json` (helper launchers should reuse the parent stem).
2. Read `icon-setup.md` and `inventory.md` in the `amoled-icons` repo to match exact style rules:
   - Fully transparent background and transparent internal cutouts; no tile, frame, or border.
   - Exactly one flat primary brand color (no gradients, shadows, or multicolor fills).
   - Clean vector `<stem>-amoled.svg` + `1024x1024` RGBA `<stem>-amoled.png` with transparent corners (alpha == 0).
   - If the mark is pure white (`#FFFFFF`), also create pure black (`#000000`) `<stem>-amoled-light.svg` and `<stem>-amoled-light.png`.
3. Render a labeled preview showing the new icon(s) on both dark and light backgrounds, including 44px dock size. STOP and wait for my approval before applying.
4. After I approve:
   - Place the approved files in `icons/png/` and `icons/svg/`.
   - Add the stem, `.desktop` ID(s), and `light_variant` flag to `map/launchers.json`, and update `inventory.md`.
   - Re-run `./install.sh` (no sudo, no `/usr` edits, preserve `Exec=`) and verify the new launcher's `Icon=` resolves and works in both dark and light schemes if white.
```
