#!/usr/bin/env python3
"""Safe, user-local installer for the AMOLED transparent system icon set.

- No sudo, no edits under /usr.
- Copies PNG and SVG icons into a user directory (~/.local/share/icons/amoled-icons).
- Copies system .desktop launchers into ~/.local/share/applications when needed.
- Changes only the main [Desktop Entry] Icon= line and verifies Exec= is unchanged.
- Skips apps that are not installed on the current system.
- Backs up pre-existing user launchers and writes a manifest for clean uninstall.
- Optionally installs the KDE Plasma light-mode switcher for white-on-dark marks.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def xdg_data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))


def desktop_search_dirs(user_apps: Path) -> list[Path]:
    dirs: list[Path] = [
        user_apps,
        xdg_data_home() / "flatpak/exports/share/applications",
    ]
    raw = os.environ.get("XDG_DATA_DIRS")
    if raw:
        for entry in raw.split(":"):
            entry = entry.strip()
            if entry:
                dirs.append(Path(entry) / "applications")
    else:
        dirs.extend([
            Path("/var/lib/flatpak/exports/share/applications"),
            Path("/usr/local/share/applications"),
            Path("/usr/share/applications"),
        ])
    seen: set[Path] = set()
    ordered: list[Path] = []
    for d in dirs:
        if d not in seen:
            seen.add(d)
            ordered.append(d)
    return ordered


def find_desktop(desktop_id: str, search_dirs: list[Path]) -> Path | None:
    for directory in search_dirs:
        candidate = directory / desktop_id
        if candidate.is_file():
            return candidate
    return None


def desktop_entry_fields(path: Path) -> tuple[str | None, str | None]:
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


def set_main_icon(path: Path, icon_path: Path) -> None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    section = None
    out: list[str] = []
    replaced = False
    entry_header_idx: int | None = None

    for idx, line in enumerate(lines):
        raw = line.strip()
        if raw.startswith("[") and raw.endswith("]"):
            section = raw[1:-1]
            if section == "Desktop Entry" and entry_header_idx is None:
                entry_header_idx = len(out)
        if section == "Desktop Entry" and raw.startswith("Icon=") and not replaced:
            newline = "\n" if line.endswith("\n") else ""
            out.append(f"Icon={icon_path}{newline}")
            replaced = True
            continue
        out.append(line)

    if not replaced:
        if entry_header_idx is None:
            raise RuntimeError(f"missing [Desktop Entry] section in {path}")
        out.insert(entry_header_idx + 1, f"Icon={icon_path}\n")

    path.write_text("".join(out), encoding="utf-8")


def detect_light_mode(mode: str) -> bool:
    if mode == "light":
        return True
    if mode == "dark":
        return False
    scheme_mod_path = REPO_ROOT / "scripts/amoled-icon-scheme.py"
    spec = importlib.util.spec_from_file_location("amoled_icon_scheme", scheme_mod_path)
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return bool(mod.is_light_scheme())
    return False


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
    parser = argparse.ArgumentParser(description="Install the AMOLED transparent system icon set.")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    parser.add_argument("--icons-dir", type=Path, default=None, help="Target directory for copied PNG/SVG icons.")
    parser.add_argument("--apps-dir", type=Path, default=None, help="Target user applications directory.")
    parser.add_argument("--state-dir", type=Path, default=None, help="Directory for backups and uninstall manifest.")
    parser.add_argument("--mode", choices=("auto", "dark", "light"), default="auto", help="Initial dark/light selection.")
    parser.add_argument("--no-switcher", action="store_true", help="Skip installing the KDE Plasma light-mode switcher.")
    parser.add_argument("--no-refresh", action="store_true", help="Skip desktop database and KDE cache refresh.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_home = xdg_data_home()
    config_home = xdg_config_home()

    icons_dir = (args.icons_dir or (data_home / "icons/amoled-icons")).expanduser().resolve()
    apps_dir = (args.apps_dir or (data_home / "applications")).expanduser().resolve()
    state_dir = (args.state_dir or (data_home / "amoled-icons")).expanduser().resolve()
    backups_dir = state_dir / "backups"
    manifest_path = state_dir / "manifest.json"
    config_path = state_dir / "config.json"

    png_src_dir = REPO_ROOT / "icons/png"
    svg_src_dir = REPO_ROOT / "icons/svg"
    map_src_path = REPO_ROOT / "map/launchers.json"

    launchers_data = json.loads(map_src_path.read_text(encoding="utf-8"))
    icon_entries = launchers_data["icons"]

    # Validate repository icon bundle before touching anything.
    png_files: list[Path] = []
    svg_files: list[Path] = []
    for entry in icon_entries:
        stem = entry["stem"]
        variants = [f"{stem}-amoled"]
        if entry.get("light_variant"):
            variants.append(f"{stem}-amoled-light")
        for name in variants:
            p = png_src_dir / f"{name}.png"
            s = svg_src_dir / f"{name}.svg"
            if not p.is_file() or not s.is_file():
                raise SystemExit(f"Repository asset missing for {name}")
            png_files.append(p)
            svg_files.append(s)

    light_mode = detect_light_mode(args.mode)
    search_dirs = desktop_search_dirs(apps_dir)

    existing_manifest: dict[str, dict] = {}
    if manifest_path.is_file():
        existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8")).get("launchers", {})

    if not args.dry_run:
        (icons_dir / "png").mkdir(parents=True, exist_ok=True)
        (icons_dir / "svg").mkdir(parents=True, exist_ok=True)
        apps_dir.mkdir(parents=True, exist_ok=True)
        backups_dir.mkdir(parents=True, exist_ok=True)

        for p in png_files:
            shutil.copy2(p, icons_dir / "png" / p.name)
        for s in svg_files:
            shutil.copy2(s, icons_dir / "svg" / s.name)
        shutil.copy2(map_src_path, state_dir / "launchers.json")
        config_path.write_text(
            json.dumps(
                {
                    "icons_dir": str(icons_dir),
                    "apps_dir": str(apps_dir),
                    "state_dir": str(state_dir),
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    updated: list[str] = []
    skipped_stems: list[str] = []
    manifest_launchers = dict(existing_manifest)

    for entry in icon_entries:
        stem = entry["stem"]
        suffix = "-amoled-light.png" if (entry.get("light_variant") and light_mode) else "-amoled.png"
        target_icon = icons_dir / "png" / f"{stem}{suffix}"
        matched_any = False

        for desktop_id in entry["desktop_ids"]:
            found = find_desktop(desktop_id, search_dirs)
            if found is None:
                continue
            matched_any = True
            user_path = apps_dir / desktop_id
            existed_in_user = found.resolve() == user_path.resolve()

            if args.dry_run:
                origin = "user" if existed_in_user else f"copy from {found}"
                updated.append(f"{desktop_id} ({origin}) -> {target_icon.name}")
                continue

            if desktop_id not in manifest_launchers:
                manifest_launchers[desktop_id] = {
                    "stem": stem,
                    "existed_in_user_dir": existed_in_user,
                    "source_path": str(found),
                }
                if existed_in_user:
                    backup_file = backups_dir / desktop_id
                    if not backup_file.exists():
                        shutil.copy2(user_path, backup_file)

            if not existed_in_user and not user_path.exists():
                shutil.copy2(found, user_path)

            before_icon, before_exec = desktop_entry_fields(user_path)
            set_main_icon(user_path, target_icon)
            after_icon, after_exec = desktop_entry_fields(user_path)

            if after_exec != before_exec:
                raise RuntimeError(f"Exec= changed unexpectedly in {desktop_id}")
            if after_icon != f"Icon={target_icon}":
                raise RuntimeError(f"Icon= verification failed in {desktop_id}")
            if not target_icon.is_file():
                raise RuntimeError(f"Installed icon missing: {target_icon}")

            updated.append(f"{desktop_id} -> {target_icon.name}")

        if not matched_any:
            skipped_stems.append(stem)

    if not args.dry_run:
        manifest_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "icons_dir": str(icons_dir),
                    "apps_dir": str(apps_dir),
                    "installed_at": datetime.now(timezone.utc).isoformat(),
                    "launchers": manifest_launchers,
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )

    switcher_status = "skipped (--no-switcher)"
    if not args.no_switcher:
        bin_dir = Path.home() / ".local/bin"
        bin_target = bin_dir / "amoled-icon-scheme.py"
        systemd_user_dir = config_home / "systemd/user"
        path_unit = systemd_user_dir / "amoled-icon-scheme.path"
        svc_unit = systemd_user_dir / "amoled-icon-scheme.service"

        if args.dry_run:
            switcher_status = f"would install {bin_target} and user systemd units in {systemd_user_dir}"
        else:
            bin_dir.mkdir(parents=True, exist_ok=True)
            systemd_user_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / "scripts/amoled-icon-scheme.py", bin_target)
            bin_target.chmod(bin_target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            shutil.copy2(REPO_ROOT / "systemd/amoled-icon-scheme.path", path_unit)
            shutil.copy2(REPO_ROOT / "systemd/amoled-icon-scheme.service", svc_unit)

            if systemd_user_available():
                subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
                subprocess.run(["systemctl", "--user", "enable", "--now", "amoled-icon-scheme.path"], check=False)
                switcher_status = "installed and enabled (systemd user path unit)"
            else:
                switcher_status = "installed (systemd user session unavailable; skipped enable)"

            env = dict(os.environ)
            env["AMOLED_ICONS_STATE_DIR"] = str(state_dir)
            env["AMOLED_ICONS_DIR"] = str(icons_dir)
            subprocess.run([sys.executable, str(bin_target)], env=env, check=False)

    if not args.dry_run and not args.no_refresh:
        if shutil.which("update-desktop-database"):
            subprocess.run(["update-desktop-database", str(apps_dir)], check=False)
        for cmd in ("kbuildsycoca6", "kbuildsycoca5"):
            if shutil.which(cmd):
                subprocess.run([cmd], check=False)
                break

    prefix = "[DRY-RUN] " if args.dry_run else ""
    print(f"{prefix}AMOLED Icons install complete (mode={'light' if light_mode else 'dark'})")
    print(f"{prefix}Icons copied: {len(png_files)} PNG, {len(svg_files)} SVG -> {icons_dir}")
    print(f"{prefix}Launchers updated: {len(updated)}")
    for row in updated:
        print(f"  - {row}")
    print(f"{prefix}Apps not installed (skipped): {len(skipped_stems)}")
    print(f"{prefix}Light-mode switcher: {switcher_status}")
    if not args.dry_run:
        print(f"Backups and manifest: {state_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
