"""A deterministic sampling plan shared by Blender and the atlas packer."""
import json
import math
import re
from pathlib import Path

# directions, samples per second, square cell edge
TIERS = {"minimum": (4, 8, 128), "medium": (8, 12, 192), "best": (16, 24, 256)}
EDGE = 2048
PAD = 2


def grid(count, cell):
    side = EDGE // cell
    if not 1 <= count <= side**2:
        raise ValueError(f"{count} frames outside page capacity 1..{side**2}. Split long clips.")
    rows = math.ceil(count / min(side, count))
    return math.ceil(count / rows), rows


def phase(index, count, loop):
    return index / (count if loop or count == 1 else count - 1)


def plan(file, tier):
    source = json.loads(Path(file).read_text(encoding="utf-8"))
    directions, fps, size = TIERS[tier]
    n = source.get("directions", directions)
    pitch, span, center = source["pitch"], source["span"], source["center"]
    if type(n) is not int or not 1 <= n <= 64 or not -89 <= pitch <= 89 or not span > 0:
        raise ValueError("Check directions, elevation and orthographic span")
    anchor = .5 + center * math.cos(math.radians(pitch)) / span
    if not 0 <= anchor <= 1:
        raise ValueError("World origin outside cell")
    clips = {}
    for name, c in source["clips"].items():
        if not re.fullmatch("[a-z][a-z0-9_-]*", name):
            raise ValueError("Use lowercase clip IDs")
        start, end = c["range"]
        loop = c["loop"]
        if type(loop) is not bool or not end >= start or not c["seconds"] > 0:
            raise ValueError(f"Invalid frame range, loop or seconds for {name}")
        count = 1 if end == start else max(2, round(c["seconds"]*fps*c.get("rate", 1)))
        if not 0 <= c.get("still", 0) <= 1 or count > 4096 or c.get("rate", 1) <= 0:
            raise ValueError(f"Check still, rate or frame count for {name}")
        clips[name] = dict(c, count=count)
        if "events" in c:
            events = []
            for event in c["events"]:
                at = event["at"]
                if not 0 <= at <= 1 or (loop and at == 1) or not re.fullmatch("[a-z][a-z0-9_-]*", event["name"]):
                    raise ValueError(f"Invalid event for {name}")
                # First sampled pose at or past the authored phase, clamped to the last cell.
                index = min(count-1, math.ceil(at*(count if loop else count-1)-1e-9))
                events.append({"name":event["name"], "at":index/count})
            clips[name]["events"] = sorted(events, key=lambda event:event["at"])
    if not clips:
        raise ValueError("At least one clip is required")
    job = dict(version=1, tier=tier, directions=n, size=size, pitch=pitch, span=span,
               center=center, anchor=[.5, anchor], clips=clips)
    if "budgetMiB" in source:
        job["budgetMiB"] = source["budgetMiB"]
    return job


def estimate(job):
    cell = job["size"] + 2 * PAD
    pages = [math.prod(grid(c["count"], cell)) * cell**2 * 4 for c in job["clips"].values()]
    total = sum(pages) * job["directions"]
    if "budgetMiB" in job and not total <= job["budgetMiB"]*2**20:
        raise ValueError(f"All pages decoded need {total/2**20:.2f} MiB, over budget")
    return total, max(pages)


def frames(job):
    for name, clip in job["clips"].items():
        a, b = clip["range"]
        for d in range(job["directions"]):
            for i in range(clip["count"]):
                u = phase(i, clip["count"], clip["loop"])
                yield name, d, i, a + u*(b-a), f"{name}-{d:02}-{i:04}.png"


if __name__ == "__main__":
    import sys
    for tier in TIERS:
        job = plan(sys.argv[1], tier)
        total = sum(c["count"] for c in job["clips"].values())*job["directions"]
        try:
            decoded, largest = estimate(job)
            print(tier, total, "snapshots,", round(decoded/2**20, 2), "MiB decoded,",
                  round(largest/2**20, 2), "MiB largest page")
        except ValueError as error:
            print(tier, error)
