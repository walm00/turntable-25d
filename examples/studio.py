"""Make original, editable rigs. Run inside Blender with -- courier|signal path.blend."""
import math
import sys
from pathlib import Path
import bpy

kind, dest = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 48
scene.frame_start = 0
scene.frame_end = 144
pi, sin, cos = math.pi, math.sin, math.cos


def paint(name, hex_color, metallic=0.1, light=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    rgb = [int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    color = [v**2.2 for v in rgb] + [1]
    m.diffuse_color = color
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = .36
    shader.inputs["Metallic"].default_value = metallic
    if light:
        shader.inputs["Emission Color"].default_value = color
        shader.inputs["Emission Strength"].default_value = light
    return m


sun = paint("Saffron enamel", "ff9e14")
trim = paint("Lemon", "ffd348")
ink = paint("Midnight rubber", "162137")
metal = paint("Brass", "b65623", .45)
mint = paint("Jade", "03aaa4")
ice = paint("Lamp", "96fff2", 0, 2.2)
glass = paint("Visor", "06273e", .38)
ivory = paint("Ceramic", "fff0cf")
red = paint("Vermilion", "ff451c")


def joint(name, parent=None, at=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent, obj.location = parent, at
    obj.empty_display_size = .08
    return obj


def part(parent, pos, size, material, radius=None):
    if radius is None:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
    else:
        bpy.ops.mesh.primitive_cube_add(size=2)
    obj = bpy.context.object
    obj.name = material.name
    obj.parent, obj.location = parent, pos
    for v in obj.data.vertices:
        for i in range(3):
            v.co[i] *= size[i] / 2
    if radius:
        bevel = obj.modifiers.new("Soft rim", "BEVEL")
        bevel.segments, bevel.width = 5, radius
        bevel.harden_normals = True
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    else:
        for f in obj.data.polygons:
            f.use_smooth = True
    obj.data.materials.append(material)
    return obj


def pose(obj, frame, at=None, angles=None):
    if at is not None:
        obj.location = at
        obj.keyframe_insert("location", frame=frame)
    if angles is not None:
        obj.rotation_euler = angles
        obj.keyframe_insert("rotation_euler", frame=frame)


def courier():
    body = joint("Hull")
    head = joint("Helmet", body, (0, 0, .63))
    part(body, (0, 0, 0), (1.02, .78, .87), sun, .28)
    part(body, (0, -.37, .02), (.52, .11, .38), metal, .05)
    part(body, (0, -.42, .03), (.43, .06, .29), ivory, .028)
    part(body, (0, -.46, .03), (.16, .04, .16), mint, .018).rotation_euler.y = pi/4
    part(body, (0, .44, .07), (.88, .46, .86), mint, .14)
    part(body, (0, .49, .24), (.94, .46, .32), ink, .12)
    part(body, (0, .73, .13), (.21, .08, .28), trim, .04)
    part(body, (0, 0, -.34), (.95, .72, .24), ink, .12)
    part(head, (0, 0, .18), (1.58, 1.22, 1.22), sun, .45)
    part(head, (0, -.39, .16), (1.46, .64, .95), trim, .32)
    part(head, (0, -.49, .15), (1.37, .55, .85), ink, .275)
    part(head, (0, -.63, .14), (1.28, .36, .74), glass, .18)
    part(head, (0, 0, .8), (.36, .36, .18), metal)
    aerial = joint("Aerial", head, (0, 0, .83))
    part(aerial, (0, 0, .16), (.065, .065, .38), ink, .03)
    part(aerial, (0, 0, .36), (.245, .245, .245), red)
    for i in range(3):
        part(head, ((i-1)*.19, .604, .18), (.08, .045, .28), metal, .02)
    for s in (-1, 1):
        part(head, (.28*s, -.81, .15), (.136, .068, .29), ice, .034)
        part(head, (.77*s, .04, .15), (.25, .6, .6), ink)
        part(head, (.85*s, .04, .15), (.19, .45, .45), mint)
        part(head, (.92*s, .04, .15), (.08, .22, .22), ivory)
        arm = joint("Shoulder", body, (.56*s, 0, .19))
        part(arm, (0, 0, -.24), (.26, .27, .61), ink, .12)
        part(arm, (0, 0, 0), (.38, .44, .4), trim)
        part(arm, (0, 0, -.47), (.39, .42, .31), mint, .12)
        part(arm, (0, 0, -.65), (.38, .43, .42), ink)
        part(arm, (-.14*s, -.15, -.59), (.17, .2, .22), ink)
        foot = joint("Sole")
        part(foot, (0, -.045, .105), (.44, .66, .21), ink, .09)
        part(foot, (0, -.075, .205), (.43, .6, .29), sun, .135)
        part(foot, (0, 0, .33), (.31, .33, .18), metal, .06)
        leg = joint("Piston")
        part(leg, (0, 0, 0), (.25, .26, 1), ink, .12)
        for f in range(145):
            u = (f % 48) / 48
            t = u*2*pi
            walk = f < 48
            wave = sin(pi*u)**2 if f >= 96 else 0
            z = .98 + (.085*sin(t)**2 if walk else .03*(1-cos(t)))
            if s == 1:
                pose(body, f, (0, 0, z), (0, 0, 0))
                pose(head, f, angles=(.045*sin(t), -.13*wave, .08*sin(t)))
                pose(aerial, f, angles=(.12*sin(t), -.38+.09*cos(t*2), 0))
            # Half a cycle planted, the return path lifted. Stride length is 1.76.
            q = (u + (.5 if s == -1 else 0)) % 1
            y = .44*(4*q-1 if q < .5 else cos(2*pi*(q-.5))) if walk else 0
            lift = .23*sin(2*pi*q)**2 if walk and q > .5 else 0
            pose(foot, f, (.255*s, y, lift))
            dz = z-.19-(lift+.29)
            leg.scale.z = math.hypot(y, dz)
            leg.keyframe_insert("scale", frame=f)
            pose(leg, f, (.255*s, y/2, z-.19-dz/2), (math.atan2(y, dz), 0, 0))
            swing = -.55*y/.44 if walk else .07*sin(t)
            greet = wave*(2.03+.31*sin(3*t)) if s == 1 else 0
            pose(arm, f, angles=(swing-.32*wave, -s*(.22+greet), 0))


def signal():
    base = joint("Plinth")
    for z, width, h, color in [( .13, 1.36, .26, ink), (.32, 1.12, .2, mint),
                                (.62, .83, .55, sun), (.96, 1.16, .21, ink),
                                (1.1, .92, .09, trim)]:
        part(base, (0, 0, z), (width, width, h), color, min(h*.38, .12))
    for x in (-.22, 0, .22):
        part(base, (x, -.418, .64), (.11, .05, .27), metal, .022)
    crystal = joint("Rotor", base)
    part(crystal, (0, 0, 0), (.7, .7, .7), mint, .08).rotation_euler.y = pi/4
    part(crystal, (0, 0, 0), (.84, .84, .12), ice, .055)
    part(crystal, (0, 0, .56), (.18, .18, .18), ice)
    for f in range(97):
        u = min(f/48, 1)
        z = 1.18 + .73*(3*u*u - 2*u**3)
        if f > 48:
            z += .09*sin(2*pi*(f-48)/48)
        pose(crystal, f, (0, 0, z), (0, 0, 2*pi*f/48))
        crystal.scale = (.08+.92*u,)*3
        crystal.keyframe_insert("scale", frame=f)


{"courier": courier, "signal": signal}[kind]()
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dest).resolve()))
