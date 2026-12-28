#!/usr/bin/env python3
"""Cleanly uninstall the AMOLED transparent system icon set and restore backed-up launchers."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def xdg_data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))


def desktop_icon_line(path: Path) -> str | None:
    section = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
            continue
        if section == "Desktop Entry" and raw.startswith("Icon="):
            return raw
    return None


def systemd_user_available() -> bool:
    if not shutil.which("systemctl"):
        return False
    res = subprocess.run(
        ["systemctl", "--user", "show-environment"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return res.returncode == 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Uninstall the AMOLED transparent system icon set.")
    parser.add_argument("--dry-run", action="store_true", help="Show planned restore actions without changing files.")
    parser.add_argument("--state-dir", type=Path, default=None, help="State directory created by install.py.")
    parser.add_argument("--no-switcher", action="store_true", help="Skip removing switcher units and script.")
    parser.add_argument("--no-refresh", action="store_true", help="Skip desktop database and KDE cache refresh.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_home = xdg_data_home()
    config_home = xdg_config_home()

    state_dir = (args.state_dir or (data_home / "amoled-icons")).expanduser().resolve()
    manifest_path = state_dir / "manifest.json"
    backups_dir = state_dir / "backups"

    if not manifest_path.is_file():
        print(f"No install manifest found at {manifest_path}; nothing to restore.")
        return 0

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    icons_dir = Path(manifest.get("icons_dir") or (data_home / "icons/amoled-icons"))
    apps_dir = Path(manifest.get("apps_dir") or (data_home / "applications"))
    launchers = manifest.get("launchers", {})

    restored: list[str] = []
    removed_copies: list[str] = []
    kept_modified: list[str] = []

    for desktop_id, info in launchers.items():
        user_path = apps_dir / desktop_id
        existed = bool(info.get("existed_in_user_dir"))
        backup_file = backups_dir / desktop_id

        if existed:
            if backup_file.is_file():
                if not args.dry_run:
                    shutil.copy2(backup_file, user_path)
                restored.append(desktop_id)
        else:
            if user_path.is_file():
                icon_line = desktop_icon_line(user_path) or ""
                if str(icons_dir) in icon_line:
                    if not args.dry_run:
                        user_path.unlink()
                    removed_copies.append(desktop_id)
                else:
                    kept_modified.append(desktop_id)

    switcher_removed = False
    if not args.no_switcher:
        systemd_user_dir = config_home / "systemd/user"
        path_unit = systemd_user_dir / "amoled-icon-scheme.path"
        svc_unit = systemd_user_dir / "amoled-icon-scheme.service"
        bin_target = Path.home() / ".local/bin/amoled-icon-scheme.py"

        if not args.dry_run:
            if systemd_user_available():
                subprocess.run(["systemctl", "--user", "disable", "--now", "amoled-icon-scheme.path"], check=False)
            for p in (path_unit, svc_unit, bin_target):
                if p.exists():
                    p.unlink()
                    switcher_removed = True
            if systemd_user_available():
                subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
        else:
            switcher_removed = any(p.exists() for p in (path_unit, svc_unit, bin_target))

    if not args.dry_run:
        if icons_dir.exists():
            shutil.rmtree(icons_dir)
        if state_dir.exists():
            shutil.rmtree(state_dir)

        if not args.no_refresh:
            if shutil.which("update-desktop-database"):
                subprocess.run(["update-desktop-database", str(apps_dir)], check=False)
            for cmd in ("kbuildsycoca6", "kbuildsycoca5"):
                if shutil.which(cmd):
                    subprocess.run([cmd], check=False)
                    break

    prefix = "[DRY-RUN] " if args.dry_run else ""
    print(f"{prefix}AMOLED Icons uninstall complete")
    print(f"{prefix}Restored backed-up user launchers: {len(restored)}")
    print(f"{prefix}Removed copied system launcher overrides: {len(removed_copies)}")
    if kept_modified:
        print(f"{prefix}Kept user-modified launchers (icon changed externally): {len(kept_modified)}")
    print(f"{prefix}Light-mode switcher cleaned: {'yes' if switcher_removed else 'none found'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
