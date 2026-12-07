# 阈值沿用 Iris main acc2737（v0.0.13 之后）crates/iris/src/theme/contrast.rs 的插件主题护栏。
# Alpenl/iris#150 起宿主只把 window_bg 强制为不透明，这里保留原阈值，作为 Slate 自己的可读性下限。

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package", ROOT / "package.py")
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


def rgba(value):
    value = value.lstrip("#")
    if len(value) == 6:
        value += "FF"
    return tuple(int(value[i:i + 2], 16) / 255 for i in range(0, 8, 2))


# Direct translations of the host's luminance and compositing math.
def linearize_srgb(channel):
    c = min(max(channel, 0.0), 1.0)
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(color):
    return (0.2126 * linearize_srgb(color[0])
            + 0.7152 * linearize_srgb(color[1])
            + 0.0722 * linearize_srgb(color[2]))


def composite(foreground, background):
    a = foreground[3]
    return tuple(foreground[i] * a + background[i] * (1.0 - a) for i in range(3)) + (1.0,)


def contrast(foreground, background):
    a = relative_luminance(composite(foreground, background))
    b = relative_luminance(background)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def assert_guardrails_unchanged(test, theme):
    colors = {key: rgba(theme[key]) for key in package.COLOR_FIELDS}
    window, white, black = colors["window_bg"], rgba("#FFFFFF"), rgba("#000000")
    test.assertEqual(window[3], 1.0)
    test.assertGreaterEqual(contrast(white, window), contrast(black, window))
    surfaces = {"window": window}
    for key in ("panel", "hover", "selected", "titlebar_bg", "sidebar_bg", "card_bg"):
        test.assertEqual(colors[key][3], 1.0, key)
        test.assertGreaterEqual(contrast(white, colors[key]), 4.5, key)
        surfaces[key] = colors[key]
    test.assertGreaterEqual(colors["dock_bg"][3], 0.78)
    surfaces["dock"] = composite(colors["dock_bg"], window)
    test.assertGreaterEqual(contrast(white, surfaces["dock"]), 4.5)
    test.assertGreaterEqual(colors["overlay"][3], 0.85)
    for name, bg in (("overlay_black", black), ("overlay_white", white)):
        surfaces[name] = composite(colors["overlay"], bg)
        test.assertGreaterEqual(contrast(white, surfaces[name]), 4.5, name)
    test.assertEqual(len(surfaces), 10)
    for key, minimum in (("text", 4.5), ("text_muted", 4.5), ("text_dim", 3.0),
                         ("text_faint", 1.8), ("accent", 3.2), ("danger", 3.2)):
        test.assertGreaterEqual(colors[key][3], 0.9, key)
        for name, bg in surfaces.items():
            test.assertGreaterEqual(contrast(colors[key], bg), minimum, f"{key} on {name}")
    text, muted, dim, faint = [relative_luminance(colors[key])
                               for key in ("text", "text_muted", "text_dim", "text_faint")]
    test.assertGreater(text, muted)
    test.assertGreater(muted, dim)
    test.assertGreaterEqual(dim, faint)
    for key, minimum in (("line", 1.2), ("line_strong", 1.5)):
        test.assertGreaterEqual(colors[key][3], 0.9, key)
        for bg in (window, colors["panel"]):
            test.assertGreaterEqual(contrast(colors[key], bg), minimum, key)
    test.assertGreaterEqual(colors["scrim"][3], 0.35)


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))

    def test_manifest(self):
        package.validate_manifest(self.manifest)

    def test_invalid_manifests(self):
        cases = [
            ("theme", "unknown", "#123456"), ("theme", "panel", "#xyzxyz"),
            ("theme", "panel", "#123456\n"), ("theme", "icons", {}),
            ("theme", "preferred_chrome_style", "minmal"), ("theme", "mode", "Dark"),
            ("theme", "density", "dense"), ("theme", "preferred_chrome_style", None),
            ("theme", "mode", ["dark"]),
            (None, "entry", "plugin.wasm"), (None, "permissions", []),
            (None, "id", "iris.slate"), (None, "protocol", 1), (None, "abi", 1),
            (None, "theme", {}), (None, "theme", []), (None, "version", "1.0"),
            (None, "name", "a\nb"), (None, "name", "中" * 86),
            (None, "version", "1" * 61 + ".0.0"), (None, "id", ""),
        ]
        for parent, key, value in cases:
            with self.subTest(parent=parent, key=key, value=value):
                manifest = copy.deepcopy(self.manifest)
                target = manifest if parent is None else manifest[parent]
                target[key] = value
                with self.assertRaises(ValueError):
                    package.validate_manifest(manifest)

    def test_archive_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            paths = [Path(directory) / "test.irisplugin" for directory in (first, second)]
            for path in paths:
                package.write_archive(path, self.manifest)
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
            with zipfile.ZipFile(paths[0]) as archive:
                self.assertEqual(archive.namelist(), ["plugin.json"])
                expected = (json.dumps(self.manifest, ensure_ascii=False, sort_keys=True,
                                       separators=(",", ":")) + "\n").encode("utf-8")
                self.assertEqual(archive.read("plugin.json"), expected)
                info = archive.getinfo("plugin.json")
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(info.create_system, 3)
                self.assertEqual(info.external_attr, 0o100644 << 16)

    def test_versioned_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run([sys.executable, "-B", str(ROOT / "package.py"),
                            "--versioned-copy", "--output", directory],
                           check=True, capture_output=True, text=True)
            output = Path(directory)
            version = self.manifest["version"]
            names = sorted(["community.slate.irisplugin", f"community.slate-v{version}.irisplugin"])
            data = [(output / name).read_bytes() for name in names]
            self.assertEqual(data[0], data[1])
            digest = hashlib.sha256(data[0]).hexdigest()
            expected = "".join(f"{digest}  {name}\n" for name in names).encode("utf-8")
            self.assertEqual((output / "SHA256SUMS").read_bytes(), expected)

    def test_guardrails_leave_theme_unchanged(self):
        assert_guardrails_unchanged(self, self.manifest["theme"])


if __name__ == "__main__":
    unittest.main()
