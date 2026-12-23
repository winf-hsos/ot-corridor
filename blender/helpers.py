"""Tools for building the corridor in Blender: materials, bodies, lamps, chairs.

Units are metres. x points to the right and y along the corridor, exactly as in the
corridor model (there called d); z points up.
"""
import math, os, random
import bpy, bmesh
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS, OWN_ASSETS = os.path.join(HERE, "..", "assets"), os.path.join(HERE, "assets")
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ materials
MATERIALS = {}   # name -> dict(material, kind, params)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c] + [1]


def material(name, color, rough=.5, metal=0., kind="bake", alpha=1., build=None, emit=0.):
    """kind: bake (light goes into a texture), metal and chrome (baked light plus live
    reflections), shiny (live reflections only), glow, decal."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    if emit:
        p.inputs["Emission Color"].default_value = srgb(color)
        p.inputs["Emission Strength"].default_value = emit
    if build:
        build(n, l, p)
    MATERIALS[name] = dict(material=m, kind=kind, color=color, rough=rough, metal=metal, alpha=alpha)
    return m


def add(n, kind, **values):
    node = n.new(kind)
    for k, v in values.items():
        if k in node.inputs:
            node.inputs[k].default_value = v
        else:
            setattr(node, k, v)
    return node


def position(n, l, scale=(1, 1, 1)):
    g, m = add(n, "ShaderNodeNewGeometry"), add(n, "ShaderNodeMapping", Scale=scale)
    l.new(g.outputs["Position"], m.inputs["Vector"])
    return m.outputs["Vector"]


def ramp(n, l, source, stops):
    r = add(n, "ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for item, (at, color) in zip(e, stops):
        item.position, item.color = at, srgb(color)
    l.new(source, r.inputs["Fac"])
    return r.outputs["Color"]


def bump(n, l, p, source, strength, distance=.002):
    b = add(n, "ShaderNodeBump", Strength=strength, Distance=distance)
    l.new(source, b.inputs["Height"])
    l.new(b.outputs["Normal"], p.inputs["Normal"])


def wood(axis, stops, stretch=9.):
    """Long fibres along the given axis, with a few dark heartwood streaks."""
    def build(n, l, p):
        s = [stretch * 2.2] * 3
        s[axis] = stretch * .16
        v = position(n, l, s)
        a = add(n, "ShaderNodeTexNoise", Scale=1., Detail=7., Roughness=.62, Distortion=.7)
        l.new(v, a.inputs["Vector"])
        fine = add(n, "ShaderNodeTexNoise", Scale=9., Detail=3.)
        l.new(v, fine.inputs["Vector"])
        mix = add(n, "ShaderNodeMath", operation="MULTIPLY_ADD")
        l.new(fine.outputs["Fac"], mix.inputs[0])
        mix.inputs[1].default_value = .22
        l.new(a.outputs["Fac"], mix.inputs[2])
        l.new(ramp(n, l, mix.outputs[0], stops), p.inputs["Base Color"])
    return build


def laminate(stops, stretch=9.):
    """Veneer with horizontal grain on every upright face, also on the narrow sides."""
    def build(n, l, p):
        g = add(n, "ShaderNodeNewGeometry")
        at, normal = add(n, "ShaderNodeSeparateXYZ"), add(n, "ShaderNodeSeparateXYZ")
        l.new(g.outputs["Position"], at.inputs[0]); l.new(g.outputs["True Normal"], normal.inputs[0])
        along = add(n, "ShaderNodeMath", operation="ADD")
        l.new(at.outputs["X"], along.inputs[0]); l.new(at.outputs["Y"], along.inputs[1])
        side, top = add(n, "ShaderNodeCombineXYZ"), add(n, "ShaderNodeCombineXYZ")
        l.new(along.outputs[0], side.inputs["X"]); l.new(at.outputs["Z"], side.inputs["Y"])
        l.new(at.outputs["Y"], top.inputs["X"]); l.new(at.outputs["X"], top.inputs["Y"])
        flat = add(n, "ShaderNodeMath", operation="ABSOLUTE"); l.new(normal.outputs["Z"], flat.inputs[0])
        mask = add(n, "ShaderNodeMath", operation="GREATER_THAN"); mask.inputs[1].default_value = .7; l.new(flat.outputs[0], mask.inputs[0])
        mix = add(n, "ShaderNodeMix", data_type="VECTOR")
        l.new(mask.outputs[0], mix.inputs["Factor"])
        vectors = [i for i in mix.inputs if i.type == "VECTOR" and i.name in "AB"]
        l.new(side.outputs[0], vectors[0]); l.new(top.outputs[0], vectors[1])
        scale = add(n, "ShaderNodeMapping"); scale.inputs["Scale"].default_value = (stretch * .16, stretch * 2.2, 1)
        l.new(next(o for o in mix.outputs if o.type == "VECTOR"), scale.inputs["Vector"])
        a = add(n, "ShaderNodeTexNoise", Scale=1., Detail=7., Roughness=.62, Distortion=.7)
        fine = add(n, "ShaderNodeTexNoise", Scale=9., Detail=3.)
        for t in (a, fine): l.new(scale.outputs[0], t.inputs["Vector"])
        both = add(n, "ShaderNodeMath", operation="MULTIPLY_ADD"); both.inputs[1].default_value = .22
        l.new(fine.outputs["Fac"], both.inputs[0]); l.new(a.outputs["Fac"], both.inputs[2])
        l.new(ramp(n, l, both.outputs[0], stops), p.inputs["Base Color"])
    return build


OAK = [(.36, "#5a3112"), (.44, "#9a5f28"), (.56, "#bd7d3b"), (.74, "#d29a55")]
BEECH = [(.38, "#b98a5d"), (.55, "#cfa577"), (.75, "#dcb88d")]


def floor_nodes(n, l, p):
    g, s, c = add(n, "ShaderNodeNewGeometry"), add(n, "ShaderNodeSeparateXYZ"), add(n, "ShaderNodeCombineXYZ")
    l.new(g.outputs["Position"], s.inputs[0])
    for source, target, size in (("Y", "X", 2.344), ("X", "Y", 2.44)):
        d = add(n, "ShaderNodeMath", operation="DIVIDE")
        d.inputs[1].default_value = size
        l.new(s.outputs[source], d.inputs[0])
        l.new(d.outputs[0], c.inputs[target])
    t = add(n, "ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(ASSETS, "floor.jpg")))
    l.new(c.outputs[0], t.inputs["Vector"])
    l.new(t.outputs["Color"], p.inputs["Base Color"])


def worktop_nodes(n, l, p):
    a = add(n, "ShaderNodeTexNoise", Scale=34., Detail=9., Roughness=.72)
    l.new(position(n, l), a.inputs["Vector"])
    l.new(ramp(n, l, a.outputs["Fac"], [(.34, "#1f1d1f"), (.5, "#363235"), (.66, "#55504f")]), p.inputs["Base Color"])


def wicker_nodes(n, l, p):
    g, s, c = add(n, "ShaderNodeNewGeometry"), add(n, "ShaderNodeSeparateXYZ"), add(n, "ShaderNodeCombineXYZ")
    l.new(g.outputs["Position"], s.inputs[0])
    m = add(n, "ShaderNodeMath", operation="ADD")
    l.new(s.outputs["X"], m.inputs[0]); l.new(s.outputs["Y"], m.inputs[1])
    l.new(m.outputs[0], c.inputs["X"]); l.new(s.outputs["Z"], c.inputs["Y"])
    b = add(n, "ShaderNodeTexBrick", Scale=1.)
    b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = .022, .0085
    b.inputs["Mortar Size"].default_value, b.inputs["Mortar Smooth"].default_value = .0013, .6
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = srgb("#a0673a"), srgb("#6f4022"), srgb("#1e0f07")
    l.new(c.outputs[0], b.inputs["Vector"])
    l.new(b.outputs["Color"], p.inputs["Base Color"])
    inv = add(n, "ShaderNodeMath", operation="SUBTRACT"); inv.inputs[0].default_value = 1
    l.new(b.outputs["Fac"], inv.inputs[1]); bump(n, l, p, inv.outputs[0], .9, .004)


def fabric_nodes(n, l, p):
    a = add(n, "ShaderNodeTexNoise", Scale=420., Detail=2.)
    l.new(position(n, l), a.inputs["Vector"])
    l.new(ramp(n, l, a.outputs["Fac"], [(.3, "#101012"), (.7, "#2a2a2d")]), p.inputs["Base Color"])


def towel_nodes(n, l, p):   # thin light checks on dark violet
    s = add(n, "ShaderNodeSeparateXYZ"); u = add(n, "ShaderNodeUVMap", uv_map="UVMap")
    l.new(u.outputs[0], s.inputs[0])
    lines = []
    for axis, count in (("X", 13), ("Y", 30)):
        m = add(n, "ShaderNodeMath", operation="MULTIPLY"); m.inputs[1].default_value = count; l.new(s.outputs[axis], m.inputs[0])
        f = add(n, "ShaderNodeMath", operation="FRACT"); l.new(m.outputs[0], f.inputs[0])
        t = add(n, "ShaderNodeMath", operation="LESS_THAN"); t.inputs[1].default_value = .1; l.new(f.outputs[0], t.inputs[0])
        lines.append(t)
    x = add(n, "ShaderNodeMath", operation="MAXIMUM"); l.new(lines[0].outputs[0], x.inputs[0]); l.new(lines[1].outputs[0], x.inputs[1])
    l.new(ramp(n, l, x.outputs[0], [(0, "#2b1f2d"), (1, "#a79aa6")]), p.inputs["Base Color"])


material("wall", "#ebe8e3", .9)
material("ceiling", "#e6e3df", .9)
material("tiles", "#4a4a4c", .5, build=floor_nodes)
material("skirting", "#343336", .5)
material("lacquer", "#eeedea", .35)
material("splashback", "#dddcd9", .45)
material("plinth", "#1c1b1c", .6)
material("gap", "#2a2928", .8)
material("worktop", "#363235", .45, build=worktop_nodes)
material("oak", "#bd7d3b", .5, build=laminate(OAK))
material("oakY", "#bd7d3b", .5, build=wood(1, OAK))
material("beech", "#cfa577", .5, build=wood(0, BEECH))
material("fabric", "#1b1b1d", .95, build=fabric_nodes)
material("frameGrey", "#a9adb3", .4)
material("wicker", "#8a5530", .8, build=wicker_nodes)
material("china", "#f1f0ec", .25)
material("paper", "#f3f2ef", .9)
material("yellow", "#f2b705", .9)
material("tray", "#cdbfb4", .3)
material("crate", "#16301f", .5)
material("bottleGreen", "#1c5a2c", .2)
material("capGreen", "#3b9a4a", .4)
material("blackPlastic", "#1a1a1c", .45)
material("greyPlastic", "#8f9194", .4)
material("bowl", "#e8eae8", .4)
material("cloth", "#e3d8c5", .95)
material("towel", "#2b1f2d", .95, build=towel_nodes)
material("red", "#c3202a", .5)
material("pink", "#d8437a", .5)
material("blue", "#1f6fb4", .4)
material("soapGreen", "#7fc4a0", .3)
material("radiator", "#eceae6", .4)
material("switch", "#f4f3f0", .4)
# metal and chrome: the light is baked, the reflections are added live in the browser.
material("silver", "#9b9da0", .42, 1., "metal")
material("brushed", "#b4b2ad", .35, 1., "metal")
# shiny: no baked light at all, only live reflections.
material("steel", "#b9b7b2", .33, 1., "metal")
material("chrome", "#d5d5d3", .12, 1., "chrome")
material("mirror", "#c9c9c9", .05, 1., "chrome")
material("hotplate", "#2f2c2a", .5, .6, "metal")
material("darkGlass", "#050506", .06, 0., "shiny")
material("gloss", "#0c0c0d", .18, 0., "shiny")
material("clear", "#dfe9e6", .05, 0., "shiny", .22)
material("coffee", "#1a0d06", .1, 0., "shiny")
material("lamp", "#fff6e8", .5, 0., "glow", emit=14.)
material("display", "#3b6bff", .5, 0., "glow", emit=1.5)
material("displayRed", "#ff3b30", .5, 0., "glow", emit=1.5)

# ------------------------------------------------------------------ geometry helpers
M = Matrix()
FLIPPED = []     # bodies whose normals had to be corrected
PARTS = []       # (object, group, area)
GROUP, AREA = "props", "kitchen"


def group(name, area=None):
    """Everything built from now on goes into this texture atlas; area selects the reflections."""
    global GROUP, AREA
    GROUP, AREA = name, area or AREA


def frame(matrix):
    """Set the local frame outright, used for the parts of the coded model."""
    global M
    M = matrix


class placed:
    """Local frame: with placed(x, y, z, turn): ..."""
    def __init__(self, x=0, y=0, z=0, turn=0, tilt=0, roll=0):
        self.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y")

    def __enter__(self):
        global M
        self.saved, M = M, M @ self.m

    def __exit__(self, *_):
        global M
        M = self.saved


def finish(bm, mat, smooth, export=True):
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # The recalculation turns some thin bodies inside out, and those would bake black.
    if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
        FLIPPED.append(mat)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    if smooth:
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38):
                e.smooth = False
    mesh = bpy.data.meshes.new(mat)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MATERIALS[mat]["material"])
    ob = bpy.data.objects.new(mat, mesh)
    scene.collection.objects.link(ob)
    if export:
        PARTS.append((ob, GROUP, AREA))
    return ob


def box(mat, x0, x1, y0, y1, z0, z1, bevel=.0015, segments=2, export=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    bevel = min(bevel, .45 * min(x1 - x0, y1 - y0, z1 - z0))
    if bevel > .0004:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segments, profile=.5, affect="EDGES")
    return finish(bm, mat, segments > 2, export)


def lathe(mat, profile, x=0, y=0, z=0, sides=40, rounded=0):
    """Turned body from (radius, height) points; rounded > 0 smooths the profile."""
    pts = [Vector((r, 0, h)) for r, h in profile]
    if rounded:
        pts = spline(pts, rounded)
    bm = bmesh.new()
    rings = []
    for p in pts:
        if p.x < 1e-5:
            rings.append([bm.verts.new((x, y, z + p.z))])
        else:
            rings.append([bm.verts.new((x + p.x * math.cos(a), y + p.x * math.sin(a), z + p.z)) for a in (2 * math.pi * i / sides for i in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            f = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) > 2:
                bm.faces.new(f)
    return finish(bm, mat, True)


def rod(mat, a, b, r, r2=None, sides=20):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    bm.transform(Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4())
    return finish(bm, mat, True)


def spline(pts, steps):
    pts = [Vector(p) for p in pts]
    q, out = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]], []
    for i in range(1, len(q) - 2):
        for k in range(steps):
            t = k / steps
            out.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return out + [pts[-1]]


def tube(mat, points, r, steps=6, sides=12, flat=1.):
    pts = spline(points, steps) if steps else [Vector(p) for p in points]
    bm, rings, side = bmesh.new(), [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = (d.orthogonal() if side is None else side - d * side.dot(d)).normalized()
        up = d.cross(side)
        rings.append([bm.verts.new(p + (side * math.cos(a) + up * math.sin(a) * flat) * r) for a in (2 * math.pi * k / sides for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    return finish(bm, mat, True)


def pad(mat, w, l, t, sag=0., power=4.):
    """Upholstered cushion around the origin, w by l, thickness t, optionally bent by sag."""
    bm, sides, radii = bmesh.new(), 56, [0, .3, .6, .8, .9, .96, .99, 1]
    def ring(rho, top):
        h = t / 2 * (1 - rho ** 7) ** .5 * (1 if top else -1)
        out = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            k = (abs(math.cos(a)) ** power + abs(math.sin(a)) ** power) ** (-1 / power) * rho
            x, y = w / 2 * k * math.cos(a), l / 2 * k * math.sin(a)
            out.append(bm.verts.new((x, y, h + sag * ((2 * x / w) ** 2))))
        return out
    rings = [ring(r, True) for r in radii[1:]] + [ring(r, False) for r in radii[-2:0:-1]]
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    for r, z in ((rings[0], t / 2), (rings[-1], -t / 2)):
        c = bm.verts.new((0, 0, z))
        for i in range(sides):
            bm.faces.new((r[i], r[(i + 1) % sides], c))
    return finish(bm, mat, True)


def sheet_grid(mat, nx, ny, fn):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    g = [[bm.verts.new(fn(i / nx, j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (a / nx, b / ny)
    ob = finish(bm, mat, True)
    s = ob.modifiers.new("thickness", "SOLIDIFY")
    s.thickness = .0025
    return ob


DECALS = []      # (object, image)


def picture(image, corners, uvs, faces):
    """Photo on a surface given by points in the local frame."""
    name = "photo-" + image
    if name not in MATERIALS:
        file = next(os.path.join(folder, image + ext) for folder in (ASSETS, OWN_ASSETS) for ext in (".jpg", ".png") if os.path.exists(os.path.join(folder, image + ext)))
        def build(n, l, p):
            t = add(n, "ShaderNodeTexImage", image=bpy.data.images.load(file))
            l.new(t.outputs["Color"], p.inputs["Base Color"])
        material(name, "#ffffff", .8, kind="decal", build=build)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    points = [bm.verts.new(c) for c in corners]
    for f in faces:
        face = bm.faces.new([points[i] for i in f])
        face.smooth = len(faces) > 2
        for loop, i in zip(face.loops, f):
            loop[uv].uv = uvs[i]
    bm.transform(M)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    mesh.materials.append(MATERIALS[name]["material"])
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    DECALS.append((ob, image))


def decal(image, w, h, y=-.002):
    """Flat photo, facing -y of the local frame."""
    picture(image, ((-w / 2, y, -h / 2), (w / 2, y, -h / 2), (w / 2, y, h / 2), (-w / 2, y, h / 2)), ((0, 0), (1, 0), (1, 1), (0, 1)), ((0, 1, 2, 3),))


def lamp(x, y, power, color=(1., .955, .89), top=2.71):
    for s in (-1, 1):
        box("lacquer", x - .13, x + .13, y + s * .1175 - .0125, y + s * .1175 + .0125, top - .006, top, .001)
        box("lacquer", x + s * .1175 - .0125, x + s * .1175 + .0125, y - .105, y + .105, top - .006, top, .001)
    box("lamp", x - .105, x + .105, y - .105, y + .105, top - .0025, top - .001, 0)
    d = bpy.data.lights.new("lamp", "AREA")
    d.size, d.energy, d.color, d.spread = .2, power, color, math.radians(135)
    o = bpy.data.objects.new("lamp", d)
    o.location = (x, y, top - .01)
    scene.collection.objects.link(o)


def chair(x, y, turn):
    """Stacking chair; the seat faces -y of the local frame."""
    with placed(x, y, 0, turn):
        for s in (-1, 1):
            tube("frameGrey", [(s * .245, -.245, .008), (s * .238, -.232, .25), (s * .232, -.222, .425), (s * .226, -.195, .452), (s * .222, -.05, .452), (s * .222, .17, .448)], .0105)
            tube("frameGrey", [(s * .245, .275, .008), (s * .235, .222, .28), (s * .226, .196, .46), (s * .215, .206, .60), (s * .198, .25, .80)], .0105)
            for yy, xx in ((-.245, .245), (.275, .245)):
                lathe("blackPlastic", [(0, 0), (.013, 0), (.013, .02), (.0106, .022)], s * xx, yy, 0, 18)
        tube("frameGrey", [(-.226, -.2, .450), (.226, -.2, .450)], .0095, steps=0); tube("frameGrey", [(-.222, .16, .446), (.222, .16, .446)], .0095, steps=0)
        with placed(0, -.02, .478, 0, .035):
            pad("fabric", .47, .45, .05, .006)
        with placed(0, .207, .70, 0, math.pi / 2 - .20):
            pad("fabric", .43, .33, .036, -.022, 3.2)
