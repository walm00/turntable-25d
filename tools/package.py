"""Create both host-ready archives from the same plugin. Run from a clean checkout."""
from pathlib import Path
import argparse
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path("plugins/turntable")
CATALOGS = [Path(".agents/plugins/marketplace.json"), Path(".claude-plugin/marketplace.json")]


def members(folder):
    for path in sorted((ROOT/folder).rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink {path}")
        if path.is_file() and "__pycache__" not in path.parts:
            if path.name != "LICENSE" and path.suffix not in {".md",".json",".js",".py",".yaml",".txt",".html",".css",
                                   ".webp",".gif",".png",".cjs"} or path.name.startswith(".env"):
                raise ValueError(f"Review unexpected file {path}")
            yield path.relative_to(ROOT)


def package(out):
    out.mkdir(parents=True,exist_ok=True)
    metadata = json.loads((ROOT/PLUGIN/"plugin.json").read_text(encoding="utf-8"))
    claude = json.loads((ROOT/PLUGIN/".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    if any(claude[k] != metadata[k] for k in ("name","version","description","license")):
        raise ValueError("Host manifests disagree")
    shared = [*CATALOGS, *members(PLUGIN), Path("docs/plugin.md"), Path("LICENSE")]
    for kind in ("plugin","toolkit"):
        archive = out/f"turntable-{kind}-{metadata['version']}.zip"
        files = set(shared)
        if kind == "toolkit":
            files.update(map(Path,["README.md","requirements.txt",".gitignore","index.html",".nojekyll"]))
            for folder in ("demo","examples","docs","tests","tools"):
                files.update(members(folder))
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
            for file in sorted(files):
                z.write(ROOT/file,Path("turntable-25d")/file)
            if kind == "plugin":
                z.writestr("turntable-25d/README.md",
                           "# Turntable 2.5D\n\n"
                           "I built a strategy game, a kids’ learning app and a personal health coach. "
                           "I kept coming back to the same trick for all three. Animate in 3D, "
                           "render the views people need and let the 2D app control playback. "
                           "These are the tools I pulled together along the way.\n\n"
                           "[Install for Claude Code or Codex](docs/plugin.md) · "
                           "[Explore the nine skills](plugins/turntable/README.md) · "
                           "[MIT code and CC0 demo art](plugins/turntable/ASSETS.md)\n")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("Damaged archive")
            print(archive,len(z.namelist()),"files",archive.stat().st_size,"bytes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=ROOT/"work/release")
    package(cli.parse_args().out)
