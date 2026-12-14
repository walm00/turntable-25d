"""Read the current scene or import one GLB into an empty background scene."""
import argparse
import bpy
import json
from pathlib import Path
import sys


def report():
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    armatures = {}
    bindings = {}
    for obj in scene.objects:
        if obj.type == "ARMATURE":
            armatures[obj.name] = [{"name":b.name,"parent":b.parent.name if b.parent else None,
                                    "worldHead":list(obj.matrix_world @ b.head_local)}
                                   for b in obj.data.bones]
        if obj.animation_data:
            ad = obj.animation_data
            bindings[obj.name] = {"active":ad.action.name if ad.action else None,
                                  "tracks":[{"name":t.name,"mute":t.mute,
                                             "strips":[s.name for s in t.strips]} for t in ad.nla_tracks]}
    return {"blender":bpy.app.version_string,"scene":scene.name,"fps":scene.render.fps/scene.render.fps_base,
            "timeline":[scene.frame_start,scene.frame_end],
            "meshCount":sum(o.type=="MESH" for o in scene.objects),
            "roots":[o.name for o in scene.objects if not o.parent],
            "objects":{o.name:{"type":o.type,"parent":o.parent.name if o.parent else None,
                                "parentBone":o.parent_bone or None,
                                "materials":[s.material.name if s.material else None for s in o.material_slots]}
                       for o in scene.objects},
            "armatures":armatures,"bindings":bindings,
            "actions":{a.name:list(a.frame_range) for a in bpy.data.actions},
            "missingImages":[im.name for im in bpy.data.images if im.source=="FILE" and im.filepath
                             and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).exists()]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--glb",type=Path)
    parser.add_argument("--save",type=Path)
    parser.add_argument("--json",type=Path,required=True)
    a = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not bpy.app.background or a.json.exists() or (a.save and a.save.exists()):
        parser.error("Use a background process and new output paths")
    if a.glb:
        if bpy.data.filepath or not a.glb.is_file() or a.glb.suffix.lower() != ".glb":
            parser.error("Use a new Blender process and an existing GLB")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if "FINISHED" not in bpy.ops.import_scene.gltf(filepath=str(a.glb.resolve())):
            raise ValueError("Import failed")
    if a.save:
        if not a.glb or a.save.suffix.lower() != ".blend":
            parser.error("Use --save new.blend with --glb")
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(a.save.resolve())):
            raise ValueError("Save failed")
    with a.json.open("x",encoding="utf-8") as file:
        json.dump(report(),file,indent=2)
