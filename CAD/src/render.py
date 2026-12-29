"""Render the README pictures from build/cad.json (see console_dump.py) with Blender 5.3.

    blender -b -P CAD/src/render.py -- [console|open|top] [samples]
Writes Docs/images/<view>.jpg. Docs/images/display.png is the picture on the display.
"""
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARGS = sys.argv[sys.argv.index("--") + 1:]
VIEW, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 160
S = .01  # one Blender unit is 100 mm

# view: camera position, target (mm), focal length, size
CAMERA = {
    "console": ((-170, -430, 480), (0, -14, 22), 59, (1800, 1000)),
    "open": ((-300, -560, 330), (0, 0, 78), 62, (1600, 1300)),
    "top": ((0, -60, 700), (0, -6, 20), 85, (1200, 1000)),
}
LIFT = {"Gehaeuse": 130, "Beschriftung": 130, "Tastenkappen": 130, "Symbole": 130, "Drehknoepfe": 165}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, colour, rough, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*colour, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


CASE = material("case", (.022, .024, .028), .55)
WHITE = material("white", (.85, .85, .83), .5)
KNOB = material("knob", (.012, .012, .014), .3)
STEEL = material("steel", (.55, .56, .58), .3, 1)
LAMP = material("lamp", (.03, .03, .033), .38, .4)
BOARD = material("board", (.62, .36, .12), .6)
PICO = material("pico", (.02, .2, .07), .45)
BLUE = material("module", (.02, .05, .22), .4)
GLASS = material("glass", (.004, .004, .008), .12)
FLOOR = material("floor", (.78, .8, .83), .6)
SCREEN = material("screen", (0, 0, 0), .2)
nodes, links = SCREEN.node_tree.nodes, SCREEN.node_tree.links
picture = nodes.new("ShaderNodeTexImage")
picture.image = bpy.data.images.load(str(ROOT / "Docs/images/display.png"))
links.new(picture.outputs["Color"], nodes["Principled BSDF"].inputs["Emission Color"])
nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6


def look(part, name):
    if name == "Bild":
        return SCREEN
    if name == "Glas":
        return GLASS
    if part in ("Beschriftung", "Tastenkappen"):
        return WHITE
    if part in ("Gehaeuse", "Bodenplatte", "Displayhalter"):
        return CASE
    if part == "Symbole":
        return CASE
    if part == "Drehknoepfe":
        return KNOB
    if part.startswith("Lampe"):
        return LAMP
    if name in ("Pico W",):
        return PICO
    if part.startswith("Display"):
        return BLUE
    if "platine" in name.lower():
        return BOARD
    if "Stiftleiste" in name:
        return KNOB
    return STEEL


def add(body):
    part, name = body["part"], body["name"]
    if VIEW == "open" and part.startswith("Lampe") and name == "Stange":
        return
    up = LIFT.get(part, 0) if VIEW == "open" else 0
    p, t = body["xyz"], body["tri"]
    pts = [(p[i] * S, p[i + 1] * S, (p[i + 2] + up) * S) for i in range(0, len(p), 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], [t[i:i + 3] for i in range(0, len(t), 3)])
    if name == "Bild":
        uv = mesh.uv_layers.new()
        lo = [min(q[k] for q in pts) for k in (0, 1)]
        hi = [max(q[k] for q in pts) for k in (0, 1)]
        for loop in mesh.loops:
            q = pts[loop.vertex_index]
            uv.data[loop.index].uv = [(q[k] - lo[k]) / (hi[k] - lo[k]) for k in (0, 1)]
    mesh.materials.append(look(part, name))
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    o.select_set(False)


bodies = json.loads((ROOT / "build/cad.json").read_text(encoding="utf-8"))["bodies"]
for b in bodies:
    add(b)
low = min(min(b["xyz"][2::3]) for b in bodies) * S


def light(pos, size, power):
    d = bpy.data.lights.new("area", "AREA")
    d.size, d.energy = size, power
    o = bpy.data.objects.new("area", d)
    o.location = pos
    o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


# floor that curves up into the background
rows = [(-40, 0)] + [(12 + 6 * math.sin(a * math.pi / 40), 6 - 6 * math.cos(a * math.pi / 40)) for a in range(21)] + [(18, 40)]
floor = bpy.data.meshes.new("floor")
floor.from_pydata([(x, y, z + low) for y, z in rows for x in (-60, 60)], [],
                  [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows) - 1)])
floor.materials.append(FLOOR)
for f in floor.polygons:
    f.use_smooth = True
scene.collection.objects.link(bpy.data.objects.new("floor", floor))

light((-5, 3, 6), 4, 420)
light((5, -3, 5), 5, 200)
light((0, 6, 4), 3, 220)
scene.world = bpy.data.worlds.new("world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.8, .87, 1, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .35

pos, target, lens, size = CAMERA[VIEW]
cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
cam.data.lens = lens
cam.location = Vector(pos) * S
cam.rotation_euler = (Vector(target) * S - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x, scene.render.resolution_y = size
scene.render.filepath = str(ROOT / "Docs/images" / (VIEW + ".jpg"))
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
bpy.ops.render.render(write_still=True)
