#!/usr/bin/env python3
"""Switch white AMOLED system marks to black copies when KDE Plasma uses a light scheme."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def xdg_data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))


def load_config() -> tuple[Path, Path, dict[str, str]]:
    state_dir = Path(os.environ.get("AMOLED_ICONS_STATE_DIR") or (xdg_data_home() / "amoled-icons"))
    cfg_path = state_dir / "config.json"
    map_path = state_dir / "launchers.json"

    icons_dir = Path(os.environ.get("AMOLED_ICONS_DIR") or (xdg_data_home() / "icons/amoled-icons"))
    apps_dir = xdg_data_home() / "applications"
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        if not os.environ.get("AMOLED_ICONS_DIR") and cfg.get("icons_dir"):
            icons_dir = Path(cfg["icons_dir"])
        if cfg.get("apps_dir"):
            apps_dir = Path(cfg["apps_dir"])

    switched: dict[str, str] = {}
    if map_path.is_file():
        data = json.loads(map_path.read_text(encoding="utf-8"))
        for item in data.get("icons", []):
            if item.get("light_variant"):
                stem = item["stem"]
                for desktop_id in item.get("desktop_ids", []):
                    switched[desktop_id] = stem
    return icons_dir / "png", apps_dir, switched


def parse_color(value: str) -> tuple[int, int, int] | None:
    value = value.strip()
    if value.startswith("#") and len(value) == 7:
        try:
            return (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))
        except ValueError:
            return None
    parts = [p.strip() for p in value.split(",")]
    if len(parts) >= 3:
        try:
            return (int(float(parts[0])), int(float(parts[1])), int(float(parts[2])))
        except ValueError:
            return None
    return None


def scheme_name() -> str:
    kde = xdg_config_home() / "kdeglobals"
    if not kde.is_file():
        return ""
    section = None
    for line in kde.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
        elif section == "General" and raw.startswith("ColorScheme="):
            return raw.split("=", 1)[1].strip()
    return ""


def scheme_file(name: str) -> Path | None:
    if not name:
        return None
    candidates = [
        xdg_data_home() / f"color-schemes/{name}.colors",
        Path(f"/usr/share/color-schemes/{name}.colors"),
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def is_light_scheme() -> bool:
    name = scheme_name()
    lower = name.lower()
    if "light" in lower:
        return True
    if any(token in lower for token in ("dark", "black", "oled", "amoled")):
        return False
    path = scheme_file(name)
    if path is None:
        return False
    section = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
        elif section == "Colors:Window" and raw.startswith("BackgroundNormal="):
            rgb = parse_color(raw.split("=", 1)[1])
            if rgb is None:
                break
            lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
            return lum >= 140
    return False


def desktop_fields(path: Path) -> tuple[str | None, str | None]:
    icon = exe = None
    section = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
            continue
        if section != "Desktop Entry":
            continue
        if raw.startswith("Icon=") and icon is None:
            icon = raw
        elif raw.startswith("Exec=") and exe is None:
            exe = raw
    return icon, exe


def set_main_icon(desktop: Path, icon_path: Path, png_dir: Path) -> bool:
    if not desktop.is_file():
        return False
    before_icon, before_exec = desktop_fields(desktop)
    # Only touch launchers currently managed by this icon set.
    if not before_icon or str(png_dir) not in before_icon:
        return False
    target = f"Icon={icon_path}"
    if before_icon == target:
        return False

    lines = desktop.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    section = None
    replaced = False
    out = []
    for line in lines:
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
        if section == "Desktop Entry" and raw.startswith("Icon=") and not replaced:
            newline = "\n" if line.endswith("\n") else ""
            out.append(f"{target}{newline}")
            replaced = True
            continue
        out.append(line)
    if not replaced:
        return False
    desktop.write_text("".join(out), encoding="utf-8")
    after_icon, after_exec = desktop_fields(desktop)
    if after_exec != before_exec or after_icon != target:
        raise RuntimeError(f"verification failed while updating {desktop}")
    return True


def main() -> int:
    png_dir, apps_dir, switched = load_config()
    light = is_light_scheme()
    changed = []
    for desktop_id, stem in switched.items():
        suffix = "-amoled-light.png" if light else "-amoled.png"
        icon = png_dir / f"{stem}{suffix}"
        if not icon.is_file():
            continue
        if set_main_icon(apps_dir / desktop_id, icon, png_dir):
            changed.append(desktop_id)
    mode = "light" if light else "dark"
    print(f"mode={mode} scheme={scheme_name() or 'default'} changed={','.join(changed) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
