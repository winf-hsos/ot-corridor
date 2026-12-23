"""The whole corridor in Blender: rebuild, light, bake and export.

Run:  node record.js
      blender -b --factory-startup -P corridor.py -- <stage> [samples] [atlas ...]
Stages: scene   save corridor.blend only
        render  plus still images
        unwrap  plus texture layout and geometry export, no bake
        bake    plus the baked light, for all atlases or only those named
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import helpers
from helpers import *

OUT = os.path.join(HERE, "out")
RAW = os.environ.get("BAKE_RAW", OUT)   # about 1 GB of raw light, best kept out of synchronised folders
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAGE = args[0] if args else "scene"
SAMPLES = int(args[1]) if len(args) > 1 else 128
ONLY = args[2:]
T0 = time.time()
say = lambda *a: print(f"[{time.time() - T0:.1f}s]", *a, flush=True)
data = json.load(open(os.path.join(OUT, "parts.json")))
HEIGHT, LEFT, END = 2.71, -1.35, 13.08

# ------------------------------------------------------------------ further materials


def carpet_nodes(n, l, p):
    a = add(n, "ShaderNodeTexNoise", Scale=260., Detail=2.)
    l.new(position(n, l), a.inputs["Vector"])
    l.new(ramp(n, l, a.outputs["Fac"], [(.35, "#1e232b"), (.65, "#3c4450")]), p.inputs["Base Color"])


def cobble_nodes(n, l, p):
    b = add(n, "ShaderNodeTexBrick", Scale=1.)
    b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value, b.inputs["Mortar Size"].default_value = .2, .1, .006
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = srgb("#6d7a80"), srgb("#5a666c"), srgb("#363f43")
    l.new(position(n, l), b.inputs["Vector"])
    l.new(b.outputs["Color"], p.inputs["Base Color"])


for name, color, rough in (("ceilingJoint", "#b9b4af", .9), ("frame", "#77797c", .45), ("leaf", "#c0c3c7", .45), ("leafDark", "#77797c", .45), ("alu", "#5b5957", .4),
                           ("rubber", "#1b1b1c", .7), ("white", "#efeeec", .45), ("offwhite", "#d8d6d2", .5), ("grey", "#8d8f92", .45), ("redLabel", "#a3262b", .6),
                           ("green", "#1f4a33", .5), ("lime", "#a9d21c", .7), ("glassStrip", "#3d4a52", .2), ("shutter", "#4d4340", .7), ("facade", "#dfe4e6", .9),
                           ("plinthOut", "#8d979c", .9), ("sill", "#b9c2c6", .8), ("brochurePaper", "#eeece7", .7), ("extinguisherRed", "#a80f18", .25)):
    material(name, color, rough)
material("carpet", "#2c323b", .95, build=carpet_nodes)
material("cobbles", "#5f6b70", .8, build=cobble_nodes)
material("sideboard", "#a98362", .5, build=laminate([(.36, "#7d5b40"), (.5, "#a17a58"), (.62, "#b18b68"), (.78, "#bf9b79")]))
material("glass", "#e6f0ee", .04, 0., "shiny", .10)
material("paneOut", "#6f8894", .3, 0., "glow", emit=.25)
SAME = {"floor": "tiles", "lampGlow": "lamp", "black": "blackPlastic", "blue": "blue", "red": "red"}   # coded name -> name here

# ------------------------------------------------------------------ rebuilding the coded parts
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # y up -> z up
BACK = C.inverted()
up = lambda x, y, z: (x, -z, y)   # a point of the coded model in a z-up local frame


def bar(mat, a, b, r, r2):
    """Cylinder or cone with slightly rounded rims; door levers get round ends."""
    a, b = Vector(a), Vector(b)
    axis, h = b - a, (b - a).length
    saved = helpers.M
    frame(saved @ Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4())
    e = min(.004, r * .3, max(r2, 1e-4) * .3, h * .3)
    if mat == "chrome" and h > .03 and r < .012:
        cap = lambda s: [(r * math.sin(t), s * r * math.cos(t)) for t in (0, .5, 1.05)]
        profile = [(x, -z) for x, z in cap(1)] + [(x, h + z) for x, z in cap(1)][::-1]
    else:
        profile = [(0, 0), (r - e, 0), (r - e * .3, e * .3), (r, e), (r2, h - e), (r2 - e * .3, h - e * .3), (r2 - e, h), (0, h)]
    lathe(mat, profile, sides=64 if r > .2 else 40 if r > .05 else 20 if r > .008 else 10)
    frame(saved)


def door_sign(image):
    """Curved sign: paper behind a cover, held by two grey strips."""
    w, h, steps = .075, .075, 14
    depth = lambda x: .006 + .013 * math.cos(x / w * math.pi / 2)
    xs = [w * (2 * i / steps - 1) for i in range(steps + 1)]
    bm = bmesh.new()
    low = [bm.verts.new((x, -depth(x), -h)) for x in xs] + [bm.verts.new((w, 0, -h)), bm.verts.new((-w, 0, -h))]
    high = [bm.verts.new((v.co.x, v.co.y, h)) for v in low]
    n = len(low)
    bm.faces.new(low); bm.faces.new(high)
    for i in range(n):
        bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
    finish(bm, "grey", False)
    corners = [(x * .995, -depth(x) - .0008, z) for z in (-h * .99, h * .99) for x in xs]
    uvs = [(x / w / 2 + .5, v) for v in (0, 1) for x in xs]
    k = steps + 1
    picture(image, corners, uvs, [(i, i + 1, i + 1 + k, i + k) for i in range(steps)])


def poster(image, w, h):
    """Snap frame: rounded aluminium profile with corner caps."""
    f, t = .026, .017
    for s in (-1, 1):
        box("brushed", -w + .012, w - .012, -t, 0, s * (h - f / 2) - f / 2, s * (h - f / 2) + f / 2, .0075, 4)
        box("brushed", s * (w - f / 2) - f / 2, s * (w - f / 2) + f / 2, -t, 0, -h + .012, h - .012, .0075, 4)
        for u in (-1, 1):
            box("steel", s * (w - .016) - .017, s * (w - .016) + .017, -t - .001, 0, u * (h - .016) - .017, u * (h - .016) + .017, .010, 4)
    box("white", -w + .01, w - .01, -.004, 0, -h + .01, h - .01, 0)
    decal(image, 2 * w - .03, 2 * h - .03, -.006)


def extinguisher(horn):
    """Wall-mounted extinguisher; the wall lies at y = +.09, the base at z = 0."""
    r = .068
    lathe("extinguisherRed", [(0, .004), (.050, .004), (.063, .010), (r, .026), (r, .42), (.064, .452), (.050, .482), (.032, .500), (.021, .508), (.019, .53), (0, .53)], sides=56)
    lathe("blackPlastic", [(0, 0), (.056, 0), (.060, .012), (.062, .02)])
    lathe("steel", [(0, .528), (.017, .528), (.017, .552), (.012, .556), (.012, .580), (0, .582)], sides=24)
    n, half = 16, 1.05   # label around the front
    xs = [half * (2 * i / n - 1) for i in range(n + 1)]
    corners = [((r + .0006) * math.sin(a), -(r + .0006) * math.cos(a), z) for z in (.05, .35) for a in xs]
    picture("extinguisher-label", corners, [(i / n, v) for v in (0, 1) for i in range(n + 1)], [(i, i + 1, i + 2 + n, i + 1 + n) for i in range(n)])
    tube("red", [(0, .025, .566), (0, -.02, .572), (0, -.075, .560), (0, -.10, .548)], .0075, flat=1.7)
    tube("red", [(0, .025, .580), (0, -.02, .592), (0, -.07, .618), (0, -.10, .634)], .0075, flat=1.7)
    tube("steel", [(.012, -.012, .578), (.03, -.02, .575), (.03, -.03, .55), (.014, -.016, .562)], .0014)
    lathe("greyPlastic", [(0, 0), (.013, 0), (.013, .012), (0, .013)], .02, -.004, .556, 20)
    tube("steel", [(r * math.sin(a), .0 - r * math.cos(a), .385) for a in [2 * math.pi * i / 24 for i in range(25)]], .003, steps=1, flat=2.6)
    box("steel", -.03, .03, .064, .09, .36, .41, .003)
    if horn:   # carbon dioxide: large horn next to the body
        tube("steel", [(-.012, 0, .556), (-.055, -.005, .556)], .010, steps=2)
        lathe("blackPlastic", [(0, .20), (.041, .20), (.044, .206), (.044, .47), (.040, .492), (.024, .505), (.020, .52), (.020, .575), (.012, .60)], -.118, -.015, 0, 36)
        tube("blackPlastic", [(-.05, -.005, .556), (-.06, .0, .62), (-.10, .005, .75), (-.165, .01, .845), (-.20, .012, .835), (-.185, .005, .74), (-.135, -.01, .64), (-.118, -.015, .585)], .0095, steps=8)
    else:
        tube("blackPlastic", [(.012, 0, .556), (.05, -.005, .555), (.088, -.012, .50), (.096, -.016, .36), (.090, -.016, .20), (.086, -.016, .12)], .0085)
        lathe("blackPlastic", [(0, .03), (.013, .03), (.014, .05), (.011, .13), (.009, .14)], .086, -.016, 0, 20)
        tube("blackPlastic", [(.066, 0, .16), (.10, -.03, .16), (.10, .0, .16)], .004, steps=3)


def rebuild(o):
    op, mat, a = o["op"], SAME.get(o["mat"], o["mat"]), o["a"]
    m = Matrix([o["m"][i::4] for i in range(4)])   # column major
    turned = C @ m @ BACK
    if op in ("box", "rod", "mesh"):
        frame(C @ m)
    else:
        frame(turned)
    if op == "box":
        x0, x1, y0, y1, z0, z1 = a
        big = mat in ("wall", "ceiling", "tiles", "carpet", "facade", "cobbles", "ceilingJoint")
        thin = min(x1 - x0, y1 - y0, z1 - z0)
        box(mat, *a, 0 if big else .004 if mat in ("leaf", "leafDark", "alu", "sideboard") and thin > .015 else .0015, 2)
    elif op == "rod":
        bar(mat, *a)
    elif op == "tube":
        tube(mat, [up(*p) for p in a[0]], a[1], steps=5, sides=12)
    elif op == "ball":
        x, y, z, r, s = a
        lathe(mat, [(r * math.sin(t), -r * s * math.cos(t)) for t in [math.pi * i / 14 for i in range(15)]], *up(x, y, z), 24)
    elif op == "lathe":
        lathe(mat, a[3], *up(*a[:3]), 48)
    elif op == "sheet":
        w, h, z, x, y = a
        frame(turned @ Matrix.Translation((x, 0, y)))
        decal(o["mat"], w, h, -z)
    elif op == "mesh":
        p, uv, index = a
        points = [p[i:i + 3] for i in range(0, len(p), 3)]
        picture(o["mat"], points, [uv[i:i + 2] for i in range(0, len(uv), 2)], [index[i:i + 3] for i in range(0, len(index), 3)])
    elif op == "chair":
        chair(0, 0, 0)
    elif op == "extinguisher":
        extinguisher(a[0])
    elif op == "downlight":
        lamp(0, 0, 16, (1., .965, .925), 0)
        lamp_object = scene.collection.objects[-1]
        lamp_object.location = helpers.M @ Vector((0, 0, -.01))
    elif op == "doorSign":
        door_sign(o["mat"])
    elif op == "callPoint":
        box("red", -.055, .055, -.035, 0, -.055, .055, .009, 4)
        decal("call-point", .096, .096, -.0356)
    elif op == "framedPoster":
        poster(o["mat"], *a)


def centre(o):
    a = o["a"]
    p = {"box": lambda: ((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, (a[4] + a[5]) / 2), "rod": lambda: [(u + v) / 2 for u, v in zip(a[0], a[1])],
         "tube": lambda: a[0][0], "ball": lambda: a[:3], "lathe": lambda: a[:3], "sheet": lambda: (a[3], a[4], a[2]), "mesh": lambda: a[0][:3]}.get(o["op"], lambda: (0, 0, 0))()
    q = Matrix([o["m"][i::4] for i in range(4)]) @ Vector(p)
    return q.x, -q.z, q.y


in_kitchen = lambda x, y: x < -1.565 and 5.4 < y < 8.19
STRUCTURE = {"wall": "walls", "ceiling": "ceilings", "tiles": "floors", "carpet": "carpets"}
for o in data["ops"]:
    x, y, z = centre(o)
    if in_kitchen(x, y):
        continue   # the kitchen comes from kitchen_model.py
    mat = SAME.get(o["mat"], o["mat"])
    dark = (x < -.93 and 8.25 < y < 13) or (x > 1.57 and -.02 < y < 3.3)
    if mat in STRUCTURE:
        group(STRUCTURE[mat], "corridor")
    elif mat in ("ceilingJoint", "skirting") and not dark and y > -4.4:
        group("shell", "corridor")
    elif y > END + .3:
        group("yard", "corridor")
    elif dark or y < -.3:
        group("rooms", "corridor")
    elif mat in ("frame", "leaf", "leafDark", "alu", "rubber", "glassStrip"):
        group("doors", "corridor")
    else:
        group("fittings", "corridor")
    rebuild(o)
frame(Matrix())
say(len(PARTS), "parts of the coded corridor rebuilt")
import kitchen_model
frame(Matrix())
say(len(PARTS), "parts with the kitchen,", len(DECALS), "pictures,", len(FLIPPED), "normals corrected")

# overcast sky above the courtyard
sky = bpy.data.lights.new("sky", "AREA")
sky.shape, sky.size, sky.size_y, sky.energy, sky.color = "RECTANGLE", 14, 4.4, 330, (.66, .84, 1.)
o = bpy.data.objects.new("sky", sky)
o.location = (.5, END + 2.75, 6.8)
scene.collection.objects.link(o)


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def merge(objects):
    select(objects)
    if len(objects) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


# Overlapping wall, ceiling and floor boxes become one body each, without inner faces.
# The kitchen's own walls, ceiling and floor join in, so that no seam remains at the passage.
for i, (ob, name, area) in enumerate(PARTS):
    mat = ob.data.materials[0].name
    if area == "kitchen" and mat in STRUCTURE and name in ("shell", "floor"):
        PARTS[i] = (ob, STRUCTURE[mat], area)
for name in STRUCTURE.values():
    mine = [p for p in PARTS if p[1] == name]
    ob = merge([p[0] for p in mine])
    for p in mine:
        PARTS.remove(p)
    if len(mine) > 1:
        far = bpy.data.meshes.new("far"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=.01); bm.transform(Matrix.Translation((0, 0, -50))); bm.to_mesh(far); bm.free()
        helper = bpy.data.objects.new("far", far); scene.collection.objects.link(helper)
        mod = ob.modifiers.new("union", "BOOLEAN")
        mod.operation, mod.solver, mod.object, mod.use_self = "UNION", "EXACT", helper, True
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -40], context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=.002, verts=bm.verts, edges=bm.edges)
        bm.to_mesh(mesh); bm.free()
        mat = ob.data.materials[0]
        ob.data = mesh
        if not mesh.materials: mesh.materials.append(mat)
        bpy.data.objects.remove(helper)
    PARTS.append((ob, "floor" if name in ("floors", "carpets") else "shell", "corridor"))
    say(name, len(mine), "boxes ->", len(ob.data.polygons), "faces")

# ------------------------------------------------------------------ rendering set-up
scene.world = bpy.data.worlds.new("dark")
scene.render.engine = "CYCLES"
c = scene.cycles
c.samples, c.use_denoising, c.max_bounces, c.diffuse_bounces, c.sample_clamp_indirect, c.transparent_max_bounces = SAMPLES, True, 12, 8, 8, 16
c.caustics_reflective = c.caustics_refractive = False
prefs = bpy.context.preferences.addons["cycles"].preferences
for backend in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = backend
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == backend]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == backend
            c.device = "GPU"
            say("device", backend, gpus[0].name)
            break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"


def camera(name, x, y, z, yaw, pitch, fov_v, size):
    d = bpy.data.cameras.new(name)
    d.sensor_fit, d.angle_y = "VERTICAL", math.radians(fov_v)
    d.clip_start = .02
    o = bpy.data.objects.new(name, d)
    o.location, o.rotation_euler = (x, y, z), (math.pi / 2 + pitch, 0, -yaw)   # yaw 0 looks along the corridor
    scene.collection.objects.link(o)
    o["size"] = size
    return o


CAMERAS = [camera("brochures", -.6, 1.2, 1.5, .75, -.3, 70, (720, 960)), camera("kitchen", -1.75, 6.55, 1.62, -1.44, -.16, 80, (960, 1200)), camera("entrance", .1, -3.3, 1.65, .02, -.08, 80, (720, 960)), camera("corridor", .3, 3.4, 1.65, -.12, -.06, 75, (720, 960)),
           camera("extinguisher", .5, 1.6, 1.4, -1.3, -.2, 70, (720, 960)), camera("recess", .6, 6.4, 1.6, -.62, -.12, 75, (720, 960))]
scene.camera = CAMERAS[0]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "corridor.blend"), compress=True)
say("saved corridor.blend")
if STAGE == "scene":
    sys.exit()

if STAGE == "render":
    scene.view_settings.exposure = .3
    for o in CAMERAS:
        if ONLY and o.name not in ONLY: continue
        scene.camera = o
        scene.render.resolution_x, scene.render.resolution_y = o["size"]
        scene.render.image_settings.file_format = "JPEG"
        scene.render.filepath = os.path.join(OUT, "render-" + o.name + ".jpg")
        bpy.ops.render.render(write_still=True)
    say("stills rendered")
    sys.exit()

# ------------------------------------------------------------------ joining into atlases
SIZES = {"floor": 4096, "shell": 4096, "doors": 2048, "fittings": 4096, "rooms": 2048, "yard": 1024, "units": 2048, "furniture": 2048, "props": 4096,
         "metal-corridor": 2048, "metal-kitchen": 2048, "chrome-corridor": 1024, "chrome-kitchen": 1024, "pictures": 1024}
if STAGE == "bake" and not ONLY:   # panoramas for the live reflections, linear light
    for name, where in (("kitchen", (-3.05, 6.75, 1.35)), ("corridor", (0, 5.0, 1.5))):
        d = bpy.data.cameras.new("panorama"); d.type = "PANO"; d.panorama_type = "EQUIRECTANGULAR"
        pano = bpy.data.objects.new("panorama", d)
        pano.location, pano.rotation_euler = where, (math.pi / 2, 0, 0)
        scene.collection.objects.link(pano)
        scene.camera, scene.render.resolution_x, scene.render.resolution_y = pano, 1024, 512
        scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "OPEN_EXR", "RGB"
        scene.render.filepath = os.path.join(OUT, f"panorama-{name}.exr")
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(scene.render.filepath)
        px = np.empty(1024 * 512 * 4, np.float32); image.pixels.foreach_get(px)
        np.save(os.path.join(RAW, f"panorama-{name}.npy"), px.reshape(512, 1024, 4)[::-1, :, :3])
        os.remove(scene.render.filepath)
    say("panoramas rendered")

deps = bpy.context.evaluated_depsgraph_get()
pieces = {}
for ob, name, area in PARTS:
    mat = ob.data.materials[0].name
    kind = MATERIALS[mat]["kind"]
    key = {"bake": name, "metal": "metal-" + area, "chrome": "chrome-" + area, "shiny": f"shiny:{mat}:{area}", "glow": "glow:" + mat}[kind]
    if ob.modifiers:
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
        ob.modifiers.clear(); ob.data = mesh
    pieces.setdefault(key, []).append(ob)
pieces["pictures"] = [ob for ob, _ in DECALS]
joined = {}
for key, obs in pieces.items():
    ob = joined[key] = merge(obs)
    ob.name = key
    if key in SIZES:
        layers = ob.data.uv_layers
        if layers and "UVMap" not in layers:
            layers[0].name = "UVMap"
        layers.new(name="Bake"); layers.active = layers["Bake"]
say(len(joined), "joined bodies")

# ------------------------------------------------------------------ what can be seen at all
# The visitor's eye stays at 1.68 m. Faces that no reachable place can see get no texture space.
spots = [(x, y) for x in (-1.0, -.35, .35, 1.0) for y in np.arange(-4.0, 12.9, .85) if x > -.6 or y < 8]
spots += [(x, y) for x in (-4.4, -3.6, -2.9, -2.2, -1.7) for y in (6.65, 7.05)] + [(-1.45, 6.5), (-1.2, 7.5), (-4.0, 6.75)]
spots += [(2.4, -1.2), (4.2, -1.2), (2.4, -2.6), (4.2, -2.6), (1.9, .5), (1.9, 1.1), (2.6, .7), (3.2, .9), (1.9, 2.4)]
spots += [(-1.2, 10.2), (-1.5, 9.2), (-3.0, 9.0), (-4.8, 9.0), (-5.0, 10.6), (-4.8, 12.3), (-3.0, 12.3), (-1.3, 12.2)]
eyes = np.array([(x, y, 1.68) for x, y in spots])
solid = [ob for key, ob in joined.items() if not (key.startswith("shiny:") and MATERIALS[key.split(":")[1]]["alpha"] < 1)]
verts, faces = [], []
for ob in solid:
    base = len(verts)
    verts.extend(v.co[:] for v in ob.data.vertices)
    faces.extend([base + i for i in p.vertices] for p in ob.data.polygons)
tree = BVHTree.FromPolygons(verts, faces)
visible = {}
for key, ob in joined.items():
    me = ob.data
    seen_vertices, flags = np.zeros(len(me.vertices), bool), np.zeros(len(me.polygons), bool)
    hint = 0
    for f in me.polygons:
        n = f.normal
        samples = [f.center]
        if f.area > .02:
            corners = [me.vertices[i].co for i in f.vertices]
            samples += [f.center.lerp(p, k) for p in corners for k in (.5, .93)]
            if f.area > .3:   # long walls: triangles, sampled densely
                for a, b in zip(corners, corners[1:] + corners[:1]):
                    samples += [f.center.lerp(a.lerp(b, u), v) for u in (.2, .4, .6, .8) for v in (.3, .6, .9)]
        for s in samples:
            p = np.array(s) + np.array(n) * .0008
            towards = eyes - p
            order = np.nonzero(towards @ np.array(n) > 1e-4)[0]
            if not len(order): break
            order = order[np.argsort(np.einsum("ij,ij->i", towards[order], towards[order]))]
            start = Vector(p)
            if hint in order[:40]: order = np.concatenate([[hint], order])
            for i in order[:70]:
                d = Vector(towards[i]); dist = d.length
                if tree.ray_cast(start, d, dist)[0] is None:
                    flags[f.index] = True; hint = i
                    break
            if flags[f.index]: break
        if flags[f.index]:
            for i in f.vertices: seen_vertices[i] = True
    for f in me.polygons:   # keep the neighbours, so that no holes appear
        if not flags[f.index] and f.area < .1 and any(seen_vertices[i] for i in f.vertices): flags[f.index] = True
    visible[key] = flags
say("visible faces:", sum(int(f.sum()) for f in visible.values()), "of", sum(len(f) for f in visible.values()))

for key, size in SIZES.items():
    ob = joined[key]; me = ob.data; flags = visible[key]
    select([ob])
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    me.polygons.foreach_set("select", flags)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0., area_weight=0.)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=2.5 / size, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    loops = np.zeros(len(me.loops), bool)
    start, total = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", start); me.polygons.foreach_get("loop_total", total)
    for s, t, f in zip(start, total, flags):
        if f: loops[s:s + t] = True
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["Bake"].uv.foreach_get("vector", uv)
    uv = uv.reshape(-1, 2); uv[~loops] = -1   # hidden faces lie outside the texture
    me.uv_layers["Bake"].uv.foreach_set("vector", uv.ravel())
    area = np.empty(len(me.polygons), np.float32); me.polygons.foreach_get("area", area)
    say(f"{key}: {int(flags.sum())} of {len(flags)} faces, {area[flags].sum():.1f} m2, {size}px, up to {uv[loops].max():.3f}")

# ------------------------------------------------------------------ geometry export
chunks, offset, manifest = [], 0, []


def store(key, info, ob, only=None, second=None):
    """Quantised positions, normals, texture coordinates and an index for the visible triangles."""
    global offset
    me = ob.data
    me.calc_loop_triangles()
    n = len(me.loops)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi)
    nor = np.empty(n * 3, np.float32); me.corner_normals.foreach_get("vector", nor)
    count = len(me.loop_triangles)
    tri = np.empty(count * 3, np.int32); me.loop_triangles.foreach_get("loops", tri)
    poly = np.empty(count, np.int32); me.loop_triangles.foreach_get("polygon_index", poly)
    slot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", slot)
    keep = visible[key.split("/")[0]][poly]
    if only is not None: keep &= slot[poly] == only
    tri = tri.reshape(-1, 3)[keep].ravel()
    if not len(tri): return
    flip = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)   # z up -> y up
    columns = [flip(co.reshape(-1, 3)[vi]), flip(nor.reshape(-1, 3))]
    for layer in (info.pop("uv"), second):
        a = np.zeros(n * 2, np.float32)
        if layer: me.uv_layers[layer].uv.foreach_get("vector", a)
        columns.append(a.reshape(-1, 2))
    rows, inverse = np.unique(np.round(np.concatenate(columns, 1)[tri], 5), axis=0, return_inverse=True)
    index = inverse.reshape(-1).astype(np.uint32)
    low, span = rows[:, :3].min(0), float(np.ptp(rows[:, :3], axis=0).max())
    manifest.append(dict(name=key, vertices=len(rows), indices=len(index), offset=offset, low=[float(v) for v in low], span=span, second=bool(second), **info))
    parts = [np.round((rows[:, :3] - low) / span * 65535).astype("<u2"), np.round(rows[:, 3:6] * 127).astype("i1"), np.round(np.clip(rows[:, 6:8], 0, 1) * 65535).astype("<u2")]
    if second: parts.append(np.round(np.clip(rows[:, 8:10], 0, 1) * 65535).astype("<u2"))
    for a in parts + [index.astype("<u4")]:
        raw = a.tobytes(); raw += b"\0" * (-len(raw) % 4)
        chunks.append(raw); offset += len(raw)


for key, ob in joined.items():
    if key == "pictures":
        for i, m in enumerate(ob.data.materials):
            image = m.name.removeprefix("photo-")
            store(f"pictures/{image}", dict(kind="picture", image=image, readable=image in data["readable"], glow=image in ("exit-sign", "terminal-screen"), uv="UVMap"), ob, i, "Bake")
    elif key in SIZES:
        store(key, dict(kind=key.split("-")[0] if "-" in key else "bake", area=key.split("-")[1] if "-" in key else "", uv="Bake"), ob)
    else:
        name, m = key.split(":")[1], MATERIALS[key.split(":")[1]]
        store(key, dict(kind=m["kind"], area=key.split(":")[2] if key.count(":") > 1 else "", color=m["color"], rough=m["rough"], metal=m["metal"], alpha=m["alpha"], uv=None), ob)

# Obstacles: those of the coded model outside the kitchen, and the kitchen's own.
blocks = [b for b in data["colliders"] if not (in_kitchen((b[0] + b[1]) / 2, -(b[4] + b[5]) / 2) and b[3] < 2.5)]
blocks += [[x0, x1, 0, h, -y1, -y0] for x0, x1, y0, y1, h in (
    (-4.98, -1.86, 7.33, 7.95, 2.0), (-3.54, -2.82, 5.66, 6.46, .75), (-4.98, -4.54, 5.92, 6.64, 1.33), (-4.96, -4.64, 6.70, 6.98, .30),
    (-2.29, -1.85, 5.70, 6.20, .85), (-2.79, -2.35, 5.70, 6.20, .85), (-4.54, -3.57, 5.70, 6.20, .85))]
with open(os.path.join(OUT, "corridor.bin"), "wb") as f:
    f.write(b"".join(chunks))
with open(os.path.join(OUT, "corridor.json"), "w") as f:
    json.dump(dict(meshes=manifest, colliders=blocks, lamps=[[l["x"], l["y"], l["z"]] for l in data["lamps"]]), f)
say(f"exported {offset / 1e6:.1f} MB, {sum(m['vertices'] for m in manifest)} vertices")
if STAGE != "bake":
    sys.exit()

# ------------------------------------------------------------------ bake
nodes = []
for m in MATERIALS.values():
    tree_nodes = m["material"].node_tree.nodes
    node = tree_nodes.new("ShaderNodeTexImage")
    nodes.append(node); tree_nodes.active = node
    if m["kind"] in ("metal", "chrome"):   # metal has no diffuse part that could be baked
        next(x for x in tree_nodes if x.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 0
c.use_denoising = False
for key, size in SIZES.items():
    if ONLY and key not in ONLY: continue
    ob = joined[key]
    img = bpy.data.images.new("bake-" + key, size, size, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    for node in nodes:
        node.image = img
    select([ob])
    # Light and colour separately: only the light is noisy and needs smoothing later.
    for part, passes, samples in (("light", {"DIRECT", "INDIRECT"}, SAMPLES * (4 if key in ("rooms", "yard") else 1)), ("color", {"COLOR"}, 12)):
        if part == "color" and key == "pictures": continue
        c.samples = samples
        bpy.ops.object.bake(type="DIFFUSE", pass_filter=passes, use_clear=True, margin=6)
        px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px)
        np.save(os.path.join(RAW, f"{part}-{key}.npy"), px.reshape(size, size, 4)[::-1, :, :3].astype(np.float16))
    bpy.data.images.remove(img)
    say("baked", key)
