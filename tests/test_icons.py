"""Talos icon lookup, resource integrity and paired theme checks (no KDE needed)."""
from configparser import ConfigParser
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "pkg/data/icons"


def paths(theme):
    return {f.relative_to(theme).as_posix() for f in theme.rglob("*.svg")}


class IconTest(unittest.TestCase):
    def test_registered_icons(self):
        for suffix in ("", "-Dark"):
            ef = ROOT / ("Talos-Endfield" + suffix)
            perlica = ROOT / ("Talos-Perlica" + suffix)
            icons = paths(ef)
            self.assertEqual(icons, paths(perlica))
            ini = ConfigParser()
            ini.read(ef / "index.theme", encoding="utf-8")
            dirs = set(ini["Icon Theme"]["Directories"].split(","))
            self.assertEqual(dirs, {p.rsplit("/", 1)[0] for p in icons})
            self.assertIn("breeze", ini["Icon Theme"]["Inherits"].split(","))
            self.assertTrue(ini.getboolean("Icon Theme", "FollowsColorScheme"))
            for name in icons:
                path = ef / name
                root = ET.parse(path).getroot()
                size = ini.getint(name.rsplit("/", 1)[0], "Size")
                self.assertEqual(root.get("viewBox"), f"0 0 {size} {size}", name)
                self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                if not name.startswith("status/"):
                    self.assertNotEqual(path.read_bytes(), (perlica / name).read_bytes(), name)

    def test_consistent_aliases(self):
        for theme in ("Talos-Endfield", "Talos-Endfield-Dark"):
            for group in [
                ("apps/talos-os", "apps/talos-onboarding", "apps/start-here", "apps/distributor-logo"),
                ("places/folder", "mimetypes/inode-directory"),
                ("apps/dolphin", "apps/org.kde.dolphin", "apps/system-file-manager"),
                ("places/folder-downloads", "places/folder-download"),
                ("apps/utilities-terminal", "apps/konsole", "apps/org.kde.konsole"),
                ("apps/systemsettings", "apps/org.kde.systemsettings", "apps/systemsettings5")
            ]:
                shapes = {(ROOT / theme / ctx / "scalable" / (name + ".svg")).read_bytes()
                          for ctx, name in (entry.split("/") for entry in group)}
                self.assertEqual(len(shapes), 1, (theme, group))
                self.assertIn(b"#FFE000", shapes.pop())

    def test_kde_apps(self):
        import runpy
        catalog = runpy.run_path(str(ROOT.parents[2] / "tools/gen_kde_apps.py"))["NAMES"]
        self.assertGreaterEqual(len(catalog), 40)
        for family in ("Endfield", "Perlica"):
            for suffix in ("", "-Dark"):
                theme = ROOT / ("Talos-" + family + suffix)
                shapes = set()
                for app, names in catalog.items():
                    data = {(theme / "apps/scalable" / (name + ".svg")).read_bytes() for name in names.split()}
                    self.assertEqual(len(data), 1, app)
                    shapes.update(data)
                self.assertEqual(len(shapes), len(catalog))
                self.assertNotIn((theme / "places/scalable/folder.svg").read_bytes(), shapes)

    def test_light_and_dark(self):
        light, dark = ROOT / "Talos-Endfield", ROOT / "Talos-Endfield-Dark"
        self.assertEqual(paths(light), paths(dark))
        for name in ("places/scalable/folder.svg", "apps/scalable/talos-os.svg",
                     "apps/scalable/konsole.svg", "mimetypes/scalable/text-plain.svg"):
            self.assertNotEqual((light / name).read_bytes(), (dark / name).read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
