"""Safe tests for the shipped resources, Snapper decisions and onboarding bridge."""
import os
from pathlib import Path
import runpy
import struct
import tempfile
import unittest
from unittest.mock import patch, Mock
import xml.etree.ElementTree as ET

DATA = Path(__file__).resolve().parents[1] / "pkg/data"

def module(cmd):
    # Function globals let us replace external operations even for extensionless programs.
    return runpy.run_path(str(DATA / "bin" / cmd))["main"].__globals__

class Resources(unittest.TestCase):
    def test_new_user(self):
        defaults = DATA / "skel/.config"
        package = DATA / "plasma/look-and-feel/org.talos.perlica.desktop"
        self.assertIn("ColorScheme=PerlicaLight", (defaults / "kdeglobals").read_text())
        self.assertIn("Theme=org.talos.perlica.desktop", (defaults / "ksplashrc").read_text())
        self.assertIn("cursorTheme=Talos-Perlica-Cursors", (defaults / "kcminputrc").read_text())
        self.assertIn("Talos-Perlica/", (defaults / "kscreenlockerrc").read_text())
        self.assertIn("Talos-Perlica/", (package / "contents/layouts/org.kde.plasma.desktop-layout.js").read_text())
        for part in ["metadata.json", "contents/previews/preview.png", "contents/defaults", "contents/splash/Splash.qml", "contents/colors"]:
            self.assertTrue((package / part).is_file())
        self.assertTrue((DATA / "plasma/look-and-feel/org.talos.endfield.desktop/metadata.json").is_file())

    def test_cursors(self):
        for file in (DATA / "icons/Talos-Perlica-Cursors/cursors").iterdir():
            raw = file.read_bytes()
            self.assertEqual(struct.unpack_from("<4s3I", raw), (b"Xcur", 16, 65536, 6))
            for i, size in enumerate((24, 32, 40, 48, 64, 96)):
                typ, n, off = struct.unpack_from("<3I", raw, 16+12*i)
                self.assertEqual((typ, n), (0xfffd0002, size))
                h = struct.unpack_from("<9I", raw, off)
                self.assertEqual(h[:6], (36, typ, size, 1, size, size))
                self.assertLess(max(h[6:8]), size)
                px = raw[off+36:off+36+size*size*4]
                self.assertEqual(len(px), size*size*4)
                self.assertIn(255, px[3::4])
                self.assertIn(0, px[3::4])

    def test_themes(self):
        for dark in (True, False):
            suffix = "Dark" if dark else "Light"
            scheme = "Perlica" + suffix
            self.assertTrue((DATA / "color-schemes" / (scheme + ".colors")).is_file())
            self.assertTrue((DATA / "konsole" / (scheme + ".profile")).is_file())
            layer = "images_dark" if dark else "images"
            img = DATA / "wallpapers/Talos-Perlica/contents" / layer / "1672x941.png"
            self.assertEqual(struct.unpack_from(">II", img.read_bytes(), 16), (1672,941))
            icons = DATA / "icons" / ("Talos-Perlica-Dark" if dark else "Talos-Perlica")
            files = list(icons.rglob("*.svg"))
            self.assertGreater(len(files), 900)
            for svg in files:
                ET.parse(svg)
        self.assertIn("SIL OPEN FONT LICENSE", (DATA / "fonts/OFL.txt").read_text())

class Snapshots(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.snap = module("talos-snapshots")
        self.exec = Mock()
        self.state = Mock(return_value="available")
        self.snap.update(command=self.exec, CONFIGS=self.folder, state=self.state, os=Mock())
        self.snap["os"].geteuid.return_value = 0
        self.snap["os"].path.lexists.return_value = False

    def test_new(self):
        self.state.side_effect = ("available", "timers")
        self.snap["enable"]()
        calls = [c.args for c in self.exec.call_args_list]
        self.assertEqual([c[3] for c in calls[:3]], ["create-config","set-config","create"])
        self.assertEqual(calls[-1], ("/usr/bin/systemctl", "enable", "--now", *self.snap["TIMERS"]))

    def test_refusals(self):
        for status in ("unsupported", "missing", "live"):
            self.state.return_value = status
            with self.assertRaises(RuntimeError):
                self.snap["enable"]()
        self.state.return_value = "available"
        self.snap["os"].path.lexists.return_value = True
        with self.assertRaises(RuntimeError):
            self.snap["enable"]()
        (self.folder / "root").write_text('SUBVOLUME="/home"\n')
        with self.assertRaises(RuntimeError):
            self.snap["enable"]()
        self.exec.assert_not_called()

    def test_existing(self):
        cfg = self.folder / "root"
        original = 'SUBVOLUME="/"\nFSTYPE="btrfs"\nTIMELINE_CREATE="yes"\nTIMELINE_CLEANUP="yes"\n'
        cfg.write_text(original)
        self.state.side_effect = ("available", "timers", "timers")
        self.snap["enable"]()
        self.assertEqual(cfg.read_text(), original)
        self.assertEqual(self.exec.call_count, 1)
        (self.folder / "home").touch()
        with self.assertRaises(RuntimeError):
            self.snap["enable"]()
        self.assertEqual(self.exec.call_count, 1)

class Onboarding(unittest.TestCase):
    def test_safety_and_marker(self):
        mod = module("talos-onboarding")
        with tempfile.TemporaryDirectory() as tmp:
            marker = mod["STAMP"] = Path(tmp) / "talos/marker"
            for demo, live in ((True, False), (False, True)):
                controller = mod["Controller"](demo, live)
                with patch.object(controller, "job") as start, patch.dict(mod, QProcess=Mock()):
                    controller.snapshots()
                    controller.drivers()
                    if demo:
                        controller.apply("perlica", "dark", False)
                    start.assert_not_called()
                    mod["QProcess"].startDetached.assert_not_called()
                    self.assertFalse(controller.finish())
                    self.assertFalse(marker.exists())
            controller = mod["Controller"](False, False)
            with patch.object(controller, "job") as start:
                controller.apply("unknown", "light", True)
                start.assert_not_called()
                controller.apply("perlica", "dark", True)
                start.assert_called_once_with("theme", ["/usr/bin/talos-mood","perlica","dark","keep"])
                self.assertTrue(controller.finish())
                self.assertFalse(marker.exists())
                controller.changing = False
                self.assertFalse(controller.finish())
                self.assertTrue(marker.exists())

if __name__ == "__main__":
    unittest.main()
