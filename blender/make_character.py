"""Builds a simple stylised 3D signer (rigged, with finger bones) + studio background in Blender.
Run:  blender -b -P blender/make_character.py -- out_dir   (or with the pip 'bpy' module: python blender/make_character.py out_dir)
Output: out_dir/signer.blend and out_dir/still.png
Palette follows character.png. Primitive-based = a first 3D draft, not a final professional model.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "out")
os.makedirs(OUT, exist_ok=True)

def srgb(r, g, b):
    f = lambda c: (c / 255.0) ** 2.2
    return (f(r), f(g), f(b), 1)

SKIN, HAIR, SHIRT, PANTS = srgb(245, 175, 120), srgb(75, 45, 30), srgb(44, 128, 205), srgb(19, 41, 69)
WHITE, DARK, LIP = srgb(250, 250, 250), srgb(30, 20, 20), srgb(190, 90, 80)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

_mats = {}
def mat(name, col, rough=0.55):
    if name not in _mats:
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        _mats[name] = m
    return _mats[name]

# ---------------- skeleton ----------------
BONES = {}  # name -> (head, tail, parent)
def bone(name, head, tail, parent=None):
    BONES[name] = (Vector(head), Vector(tail), parent)

bone("hips", (0, 0, .95), (0, 0, 1.08))
bone("spine", (0, 0, 1.08), (0, 0, 1.30), "hips")
bone("chest", (0, 0, 1.30), (0, 0, 1.50), "spine")
bone("neck", (0, 0, 1.50), (0, 0, 1.62), "chest")
bone("head", (0, 0, 1.62), (0, 0, 1.92), "neck")
bone("jaw", (0, -.02, 1.69), (0, -.10, 1.64), "head")

A = math.radians(18)
FING = {  # name: (lateral offset on palm (y), segment lengths, radius)
    "thumb": (-.040, (.040, .032, .028), .0125),
    "index": (-.030, (.040, .024, .020), .0105),
    "middle": (-.010, (.044, .027, .021), .0105),
    "ring": (.010, (.040, .025, .019), .0100),
    "pinky": (.030, (.032, .020, .017), .0090),
}
ARM = {}
for side, sx, suf in (("L", 1, ".L"), ("R", -1, ".R")):
    d = Vector((sx * math.sin(A), 0, -math.cos(A)))
    sh = Vector((sx * .21, 0, 1.46))
    el = sh + d * .30
    wr = el + d * .27
    bone("upper_arm" + suf, sh, el, "chest")
    bone("forearm" + suf, el, wr, "upper_arm" + suf)
    bone("hand" + suf, wr, wr + d * .09, "forearm" + suf)
    ARM[side] = (sh, el, wr, d, sx)
    for fn, (off, segs, rad) in FING.items():
        p = wr + d * (.085 if fn != "thumb" else .03) + Vector((sx * (.03 if fn == "thumb" else 0), off, 0))
        fd = d if fn != "thumb" else (d + Vector((sx * .6, -.5, 0))).normalized()
        parent = "hand" + suf
        for i, ln in enumerate(segs):
            n = f"{fn}{i+1}{suf}"
            bone(n, p, p + fd * ln, parent)
            p = p + fd * ln; parent = n

# ---------------- armature ----------------
bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
arm = bpy.context.object; arm.name = "SignerRig"
ad = arm.data; ad.name = "SignerRigData"
for b in list(ad.edit_bones): ad.edit_bones.remove(b)
for n, (h, t, p) in BONES.items():
    eb = ad.edit_bones.new(n); eb.head, eb.tail = h, t
    if abs((t - h).normalized().dot(Vector((0, 0, 1)))) > .99: eb.roll = 0
for n, (h, t, p) in BONES.items():
    if p: ad.edit_bones[n].parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------- mesh helpers (weights -> bone, rigid skin) ----------------
parts = []
def finish(obj, material, bone_name, smooth=True):
    obj.data.materials.append(material)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    parts.append(obj)
    return obj

def sphere(name, loc, scale, material, bone_name, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, material, bone_name)

def capsule(name, p0, p1, r, material, bone_name, r1=None):
    p0, p1 = Vector(p0), Vector(p1); v = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=v.length, location=(p0 + p1) / 2)
    c = bpy.context.object
    c.rotation_euler = Vector((0, 0, 1)).rotation_difference(v.normalized()).to_euler()
    bpy.ops.object.transform_apply(rotation=True)
    objs = [c]
    for p, rr in ((p0, r), (p1, r1 or r)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=rr, location=p)
        objs.append(bpy.context.object)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.join()
    c.name = name
    return finish(c, material, bone_name)

def tube(name, loc, rx, ry, depth, material, bone_name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=depth, location=loc)
    o = bpy.context.object; o.name = name; o.scale = (rx, ry, 1)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, material, bone_name)

skin, shirt = mat("skin", SKIN, .6), mat("shirt", SHIRT, .75)
hair, pants = mat("hair", HAIR, .45), mat("pants", PANTS, .8)

# body
tube("pants", (0, 0, .78), .20, .115, .46, pants, "hips")
sphere("torso", (0, 0, 1.22), (.20, .12, .33), shirt, "spine", seg=40)
sphere("shoulders", (0, 0, 1.43), (.235, .105, .10), shirt, "chest", seg=32)
sphere("collar", (0, 0, 1.53), (.085, .08, .035), shirt, "chest")
capsule("neck", (0, 0, 1.50), (0, 0, 1.60), .060, skin, "neck")

# head (cartoon proportions: big head)
HC = Vector((0, 0, 1.72))
sphere("head", HC, (.150, .138, .165), skin, "head", seg=40)
for sx in (1, -1):
    sphere(f"ear{sx}", HC + Vector((sx * .150, .0, -.01)), (.022, .020, .038), skin, "head")
    sphere(f"eye{sx}", HC + Vector((sx * .050, -.120, .02)), (.033, .018, .040), mat("white", WHITE, .3), "head")
    sphere(f"pupil{sx}", HC + Vector((sx * .050, -.135, .02)), (.019, .008, .027), mat("dark", DARK, .2), "head")
    sphere(f"brow{sx}", HC + Vector((sx * .052, -.125, .082)), (.038, .010, .009), hair, "head", seg=12)
    sphere(f"cheek{sx}", HC + Vector((sx * .095, -.105, -.040)), (.022, .008, .015), mat("blush", srgb(240, 140, 110), .8), "head", seg=12)
sphere("nose", HC + Vector((0, -.138, -.014)), (.018, .015, .015), skin, "head", seg=14)
sphere("mouth", HC + Vector((0, -.125, -.068)), (.036, .010, .014), mat("lip", LIP, .5), "jaw", seg=16)
# hair: cap + fringe + sides
sphere("hair_cap", HC + Vector((0, .020, .040)), (.158, .150, .150), hair, "head", seg=40)
for i, x in enumerate((-.07, -.025, .025, .07)):
    sphere(f"fringe{i}", HC + Vector((x, -.110, .120 - abs(x) * .25)), (.046, .030, .033), hair, "head", seg=14)
for sx in (1, -1):
    sphere(f"hairside{sx}", HC + Vector((sx * .140, .0, .03)), (.030, .068, .085), hair, "head", seg=16)

# arms, sleeves, hands
for side, suf in (("L", ".L"), ("R", ".R")):
    sh, el, wr, d, sx = ARM[side]
    capsule("arm_up" + suf, sh, el, .046, skin, "upper_arm" + suf)
    capsule("arm_lo" + suf, el, wr, .040, skin, "forearm" + suf)
    capsule("sleeve" + suf, sh - d * .02, sh + d * .15, .062, shirt, "upper_arm" + suf)
    # palm
    bpy.ops.mesh.primitive_cube_add(location=wr + d * .045)
    o = bpy.context.object; o.name = "palm" + suf; o.scale = (.022, .042, .050)
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(d).to_euler()
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    bpy.ops.object.modifier_add(type="SUBSURF"); o.modifiers[-1].levels = 2
    bpy.ops.object.modifier_apply(modifier="Subdivision")
    finish(o, skin, "hand" + suf)
    for fn, (off, segs, rad) in FING.items():
        for i in range(3):
            n = f"{fn}{i+1}{suf}"; h, t, _ = BONES[n]
            capsule("fing_" + n, h, t, rad * (1 - .08 * i), skin, n)

# join all parts into one skinned mesh, add Armature modifier
bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body = bpy.context.object; body.name = "Signer"
body.modifiers.new("Armature", "ARMATURE").object = arm
body.parent = arm

# ---------------- background (own design, soft studio gradient + faint diamond pattern) ----------------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.2, 1.2), rotation=(math.radians(90), 0, 0))
bg = bpy.context.object; bg.name = "Backdrop"; bg.scale = (9, 6, 1)
m = bpy.data.materials.new("bg"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(45)); mp.inputs["Scale"].default_value = (5, 5, 5)
br = nt.nodes.new("ShaderNodeTexBrick")
br.inputs["Color1"].default_value = (.30, .33, .39, 1); br.inputs["Color2"].default_value = (.38, .42, .50, 1)
br.inputs["Mortar"].default_value = (.20, .22, .27, 1); br.inputs["Mortar Size"].default_value = .03
br.inputs["Scale"].default_value = 1.0
gr = nt.nodes.new("ShaderNodeTexGradient"); cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (.55, .6, .68, 1); cr.color_ramp.elements[1].color = (.25, .28, .34, 1)
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = .6
em = nt.nodes.new("ShaderNodeBsdfDiffuse"); out = nt.nodes.new("ShaderNodeOutputMaterial")
mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Rotation"].default_value = (0, 0, math.radians(90))
L = nt.links.new
L(tc.outputs["UV"], mp.inputs["Vector"]); L(mp.outputs["Vector"], br.inputs["Vector"])
L(tc.outputs["UV"], mp2.inputs["Vector"]); L(mp2.outputs["Vector"], gr.inputs["Vector"])
L(gr.outputs["Fac"], cr.inputs["Fac"])
L(cr.outputs["Color"], mx.inputs["A"]); L(br.outputs["Color"], mx.inputs["B"])
L(mx.outputs["Result"], em.inputs["Color"]); L(em.outputs["BSDF"], out.inputs["Surface"])
bg.data.materials.append(m)

# ---------------- lights + camera ----------------
def light(name, kind, loc, energy, size):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy
    if kind == "AREA": ld.size = size
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.45)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("key", "AREA", (-1.6, -2.4, 2.6), 260, 1.6)
light("fill", "AREA", (2.2, -2.2, 1.6), 90, 2.2)
light("rim", "AREA", (0, 1.6, 2.8), 140, 1.2)
scene.world = bpy.data.worlds.new("w"); scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.25, .27, .32, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .6

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam)
cam.data.lens = 50
cam.location = (0, -4.6, 1.30); cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam

# ---------------- render ----------------
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("SAMPLES", 24)); scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = int(os.environ.get("RX", 960)), int(os.environ.get("RY", 540))
scene.render.filepath = os.path.join(OUT, "still.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "signer.blend"))
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
