"""Blender background renderer. Arguments after -- are config, tier, output directory."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from plan import plan, frames, estimate

config, tier, target = sys.argv[sys.argv.index("--")+1:]
job = plan(config, tier)
estimate(job)  # Reject a clip that cannot fit a page before rendering.
out = Path(target).resolve()
out.mkdir(parents=True, exist_ok=True)
if any(out.iterdir()):
    raise ValueError("Choose a fresh frame directory to avoid mixing revisions")
scene = bpy.context.scene
render = scene.render
render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
render.use_persistent_data = True
render.resolution_percentage = 100
render.resolution_x = render.resolution_y = job["size"]
render.pixel_aspect_x = render.pixel_aspect_y = 1
render.use_border = render.use_sequencer = False
render.film_transparent = True
render.image_settings.file_format = "PNG"
render.image_settings.color_mode = "RGBA"
render.image_settings.color_depth = "8"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Fill")
scene.world.color = (.5, .61, .8)
camera = bpy.data.objects.new("Ortho", bpy.data.cameras.new("Ortho"))
scene.collection.objects.link(camera)
camera.data.type = "ORTHO"
camera.data.ortho_scale = job["span"]
scene.camera = camera
aim = Vector((0, 0, job["center"]))
pitch = math.radians(job["pitch"])
scale = job["span"]/4
lights = []
for pos, watts, color in [((-4,-5,7), 970, (1,.86,.66)), ((3,-4,4), 390, (.65,.86,1)),
                          ((2,4,5), 1200, (1,.93,.78))]:
    lamp = bpy.data.lights.new("Softbox", "AREA")
    lamp.energy, lamp.color, lamp.size = watts*scale**2, color, 4*scale
    obj = bpy.data.objects.new("Softbox", lamp)
    scene.collection.objects.link(obj)
    lights.append((obj, Vector(pos)*scale))

for clip, d, i, frame, filename in frames(job):
    scene.frame_set(math.floor(frame), subframe=frame % 1)
    angle = -2*math.pi*d/job["directions"]
    for obj, offset in lights + [(camera, Vector((0,-math.cos(pitch),math.sin(pitch)))*10*scale)]:
        obj.location = aim + Vector((offset.x*math.cos(angle)-offset.y*math.sin(angle),
                                     offset.y*math.cos(angle)+offset.x*math.sin(angle), offset.z))
        obj.rotation_euler = (aim-obj.location).to_track_quat("-Z","Y").to_euler()
    render.filepath = str(out / filename)
    bpy.ops.render.render(write_still=True)
(out / "job.json").write_text(json.dumps(job, indent=2), encoding="utf-8")
