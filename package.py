#!/usr/bin/env python3
"""Build the declarative Slate theme package with Python 3.10+."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

ROOT = Path(__file__).resolve().parent
COLOR_FIELDS = set("""
window_bg panel hover selected line line_strong text text_muted text_dim text_faint
accent danger overlay scrim titlebar_bg dock_bg sidebar_bg card_bg timeline_track
timeline_buffer timeline_fill timeline_ab timeline_marker
""".split())
THEME_FIELDS = COLOR_FIELDS | set("""
name mode titlebar_height dock_height row_height corner_radius density
preferred_chrome_style ui_font mono_font
""".split())
# Iris v0.0.14+ (Alpenl/iris#150) reads an unknown enum string as "not set" without failing
# the theme load, so a misspelt value would silently drop the minimal layout. Reject it here.
THEME_ENUMS = {
    "mode": {"dark", "light"},
    "density": {"compact", "standard", "comfortable"},
    "preferred_chrome_style": {"standard", "floating", "dual_row", "minimal"},
}


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("plugin.json must be a JSON object")
    plugin_id = manifest.get("id")
    if not isinstance(plugin_id, str) or not plugin_id.strip():
        raise ValueError("manifest 'id' must be non-empty")
    if plugin_id.lower().startswith("iris."):
        raise ValueError("manifest 'id' must not use reserved iris.* namespace")
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", plugin_id):
        raise ValueError("manifest 'id' must be a safe package filename")
    if manifest.get("protocol") != 2 or manifest.get("abi") != 2:
        raise ValueError("manifest must declare protocol=2 and abi=2")
    for field, limit in (("name", 256), ("version", 64)):
        value = manifest.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.encode("utf-8")) > limit:
            raise ValueError(f"manifest '{field}' must be non-empty (<= {limit} UTF-8 bytes)")
        if any(ord(ch) < 32 for ch in value):
            raise ValueError(f"manifest '{field}' must be a single line without control characters")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", manifest["version"]):
        raise ValueError("manifest 'version' must have X.Y.Z form")
    if manifest.get("entry") is not None:
        raise ValueError("manifest 'entry' must be null")
    if manifest.get("permissions") != ["ui_theme"]:
        raise ValueError('manifest permissions must equal ["ui_theme"]')
    theme = manifest.get("theme")
    if not isinstance(theme, dict) or not theme:
        raise ValueError("manifest 'theme' must be a non-empty object")
    if "icons" in theme:
        raise ValueError("theme 'icons' overrides are not allowed")
    unknown = theme.keys() - THEME_FIELDS
    if unknown:
        raise ValueError(f"unknown theme fields: {sorted(unknown)}")
    for field in theme.keys() & COLOR_FIELDS:
        value = theme[field]
        if not isinstance(value, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?", value):
            raise ValueError(f"theme '{field}' must be #RRGGBB or #RRGGBBAA")
    for field in theme.keys() & THEME_ENUMS.keys():
        if not isinstance(theme[field], str) or theme[field] not in THEME_ENUMS[field]:
            raise ValueError(f"theme '{field}' must be one of {sorted(THEME_ENUMS[field])}")


def canonical_manifest_bytes(manifest):
    return (json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def write_archive(path, manifest):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
        info = zipfile.ZipInfo("plugin.json", (1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        archive.writestr(info, canonical_manifest_bytes(manifest))


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--versioned-copy", action="store_true")
    parser.add_argument("--manifest-only-check", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    validate_manifest(manifest)
    plugin_id, version = manifest["id"], manifest["version"]
    if args.manifest_only_check:
        print(f"Manifest OK: {plugin_id} v{version}")
        return 0
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{plugin_id}.irisplugin"
    write_archive(archive, manifest)
    if args.versioned_copy:
        versioned = output / f"{plugin_id}-v{version}.irisplugin"
        shutil.copyfile(archive, versioned)
        sums = "".join(f"{sha256_file(p)}  {p.name}\n" for p in sorted([archive, versioned]))
        (output / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
    print(f"Packaged {archive} (sha256={sha256_file(archive)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
