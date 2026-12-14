import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
import re

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from package import PLUGIN, CATALOGS, package


class PluginTests(unittest.TestCase):
    def test_manifests(self):
        def read(file):
            return json.loads((ROOT/file).read_text(encoding="utf-8"))
        codex = read(PLUGIN/"plugin.json")
        claude = read(PLUGIN/".claude-plugin/plugin.json")
        self.assertEqual(codex["name"],"turntable")
        self.assertEqual(codex["version"],claude["version"])
        self.assertEqual(codex["license"],"MIT")
        self.assertEqual(claude["license"],"MIT")
        for path in CATALOGS:
            catalog = read(path)
            self.assertEqual(catalog["name"],"turntable-tools")
            entry, = catalog["plugins"]
            self.assertEqual(entry["name"],codex["name"])
            source = entry["source"]
            self.assertEqual(Path(source if isinstance(source,str) else source["path"]), PLUGIN)

    def test_packages(self):
        with tempfile.TemporaryDirectory() as tmp:
            package(Path(tmp))
            archives = sorted(Path(tmp).glob("*.zip"))
            self.assertEqual(len(archives),2)
            payloads = []
            for archive in archives:
                with zipfile.ZipFile(archive) as z:
                    files = z.namelist()
                    plugin_root = "turntable-25d/plugins/turntable/"
                    self.assertEqual(z.read("turntable-25d/LICENSE"), z.read(plugin_root+"LICENSE"))
                    self.assertIn(b"MIT License", z.read(plugin_root+"LICENSE"))
                    self.assertIn(b"CC0 1.0 Universal", z.read(plugin_root+"LICENSES/CC0-1.0.txt"))
                    self.assertIn(b"assets/icon.png", z.read(plugin_root+"ASSETS.md"))
                    self.assertFalse(any(f.lower().endswith((".mp4",".webm",".mov",".glb",".blend")) for f in files))
                    self.assertEqual(len([f for f in files if f.endswith("/SKILL.md")]),9)
                    self.assertFalse(any("/work/" in f or "__pycache__" in f for f in files))
                    self.assertEqual("turntable-25d/demo/index.html" in files,"toolkit" in archive.name)
                    payloads.append({f:z.read(f) for f in files if "/plugins/turntable/" in f})
                    z.extractall(Path(tmp)/archive.stem)
                root=Path(tmp)/archive.stem/"turntable-25d"
                for md in root.rglob("*.md"):
                    for link in re.findall(r"\]\(([^)]+)\)",md.read_text(encoding="utf-8")):
                        if not link.startswith("https://"):
                            target, _, anchor = link.partition("#")
                            dest = md.parent/target if target else md
                            self.assertTrue(dest.exists(),(md,link))
                            if anchor and dest.suffix == ".md":
                                headings = re.findall(r"^#+ (.+)$",dest.read_text(encoding="utf-8"),re.M)
                                self.assertIn(anchor,[h.lower().replace(" ","-") for h in headings])
            self.assertEqual(*payloads)
