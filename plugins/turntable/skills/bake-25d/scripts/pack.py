"""Pack one clip and angle at a time. No image content is trimmed or rescaled."""
from pathlib import Path
import json
import hashlib
import sys
import re
from PIL import Image
from plan import frames, TIERS, PAD, grid, estimate


def pack(src, out):
    src, out = Path(src), Path(out)
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    if any(not re.fullmatch("[a-z][a-z0-9_-]*", k) for k in job["clips"]):
        raise ValueError("Invalid clip ID")
    if job["size"] != TIERS[job["tier"]][2] or not 1 <= job["directions"] <= 64:
        raise ValueError("Invalid job dimensions")
    n = job["size"]
    estimate(job)
    job["sha256"] = {}
    cell = n + 2*PAD
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Pack into an empty directory")
    total = raw = largest = count = 0
    for name, d, i, _, filename in frames(job):
        clip = job["clips"][name]
        if i == 0:
            cols, rows = grid(clip["count"], cell)
            clip.update(cols=cols, rows=rows)
            page = Image.new("RGBA", (cols*cell, rows*cell))
        with Image.open(src / filename) as im:
            if im.mode != "RGBA" or im.size != (n, n):
                raise ValueError(f"Expected RGBA {n}px in {filename}")
            box = im.getchannel("A").getbbox()
            if not box or min(box[0], box[1], n-box[2], n-box[3]) < 1:
                raise ValueError(f"Empty or clipped sprite in {filename}. Check span and center")
            page.paste(im, (i%cols*cell+PAD, i//cols*cell+PAD))
            count += 1
        if i == clip["count"]-1:
            path = out / f"{name}-{d}.webp"
            page.save(path, quality=91, method=5)
            job["sha256"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            total += path.stat().st_size
            used = page.width*page.height*4
            largest = max(largest, used)
            raw += used
    job.update(pad=PAD, snapshots=count, bytes=total, decoded=raw, largest=largest)
    data = json.dumps(job, indent=2)
    (out / "manifest.json").write_text(data+"\n", encoding="utf-8")
    # Classic scripts also work in a file:// demo, where fetch() may be unavailable.
    (out / "manifest.js").write_text("Turntable.register("+data+");\n", encoding="utf-8")
    print(out, count, "frames", total, "bytes", raw, "decoded bytes", largest, "peak page")
    return job


if __name__ == "__main__":
    pack(*sys.argv[1:])
