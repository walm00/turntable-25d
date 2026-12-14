"""Test named Blender markers in world space before a full bake."""
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector


def check(scene, spec):
    samples = spec.get("samples", 121)
    if samples < 2:
        raise ValueError("Check at least two samples")
    errors = []
    for pin in spec["pins"]:
        start, end = pin["range"]
        tolerance = pin["tolerance"]
        follow = pin.get("target")
        delta = Vector(pin.get("travel", [0, 0, 0]))
        anchor = None
        worst = 0
        for i in range(samples):
            t = i/(samples-1)
            frame = start+(end-start)*t
            scene.frame_set(math.floor(frame), subframe=frame % 1)
            point = scene.objects[pin["marker"]].matrix_world.translation.copy()
            if follow:
                point -= scene.objects[follow].matrix_world.translation
            if anchor is None:
                anchor = point.copy()
            drift = (point-anchor-delta*t).length
            if "floor" in pin:
                drift = max(drift, abs(point.z-pin["floor"]))
            if not math.isfinite(drift):
                raise ValueError("Non-finite pose")
            worst = max(worst, drift)
        print(pin["marker"], "max error", round(worst, 6), "scene units")
        if worst > tolerance:
            errors.append(pin["marker"])
    if errors:
        raise ValueError("Contact drift: "+", ".join(errors))


if __name__ == "__main__":
    check(bpy.context.scene, json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8")))
