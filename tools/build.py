"""Reproduce the two demo actors or just the eight approval renders."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/turntable/skills/bake-25d/scripts"
sys.path.insert(0, str(SCRIPTS))
from plan import TIERS
from pack import pack


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
    parser.add_argument("--out", type=Path, default=ROOT / "work/rebuild")
    parser.add_argument("--proof", action="store_true")
    parser.add_argument("--tier", choices=[*TIERS, "all"], default="medium")
    a = parser.parse_args()
    base = a.out.resolve()
    base.mkdir(parents=True, exist_ok=True)
    def run(script, *args, scene=None):
        command = [a.blender, "-b", "--factory-startup", "--disable-autoexec"]
        if scene:
            command.append(scene)
        subprocess.run([*command, "--python-exit-code", "1", "-P", script, "--", *args], check=True)

    for name in (["courier"] if a.proof else ["courier", "signal"]):
        blend = base / (name+".blend")
        if blend.exists():
            raise FileExistsError("Use a fresh destination")
        run(ROOT/"examples/studio.py", name, blend)
        if name == "courier":
            run(ROOT/"plugins/turntable/skills/motion-25d/scripts/contacts.py", ROOT/"examples/contacts.json", scene=blend)
        for tier in (TIERS if a.tier == "all" else [a.tier]):
            source = ROOT/"examples"/("proof.json" if a.proof else name+".json")
            raw = base/"frames"/tier/name
            run(SCRIPTS/"bake.py", source, tier, raw, scene=blend)
            pack(raw, base/"media"/tier/name)


if __name__ == "__main__":
    main()
