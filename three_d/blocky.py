"""Blocky 3D story renderer (own blocky characters, no third-party game assets).
1) python3 cartoon/cartoon.py episodes/X.py --export frames3d/X.json
2) python3 three_d/blocky.py frames3d/X.json frames3d/X [fps=15] [width=540] [samples=10] [start] [end]
3) python3 cartoon/cartoon.py episodes/X.py      (composites title/captions/bubbles over the frames)
"""
import json, math, os, random, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import leo3d
from leo3d import mat, empty

tl_path, out = sys.argv[1], sys.argv[2]
FPS3 = int(sys.argv[3]) if len(sys.argv) > 3 else 15
WID = int(sys.argv[4]) if len(sys.argv) > 4 else 540
SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 10
tl = json.load(open(tl_path)); FPS = tl["fps"]
N = int(tl["dur"] * FPS3)
START = int(sys.argv[6]) if len(sys.argv) > 6 else 0
END = int(sys.argv[7]) if len(sys.argv) > 7 else N
os.makedirs(out, exist_ok=True)
U = 200.0                                    # cartoon units per metre
def X3(x): return (x - 540) / U

# ---------------------------------------------------------------- helpers
_mats = {}
def M(rgb, rough=0.7, emit=0.0, metal=0.0):
    key = (tuple(round(v, 3) for v in rgb), rough, emit, metal)
    if key not in _mats:
        _mats[key] = mat(f"m{len(_mats)}", rgb, rough=rough, emit=emit)
        if metal: _mats[key].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
    return _mats[key]

def box(name, loc, size, rgb, parent=None, bevel=0.05, rough=0.7, emit=0.0, metal=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "NONE"
    o.data.materials.append(M(rgb, rough, emit, metal))
    for p in o.data.polygons: p.use_smooth = bevel > 0
    o.location = loc
    if parent: o.parent = parent
    return o

def ball(name, loc, scale, rgb, parent=None, rough=0.4):
    return leo3d.sphere(name, loc, scale, M(rgb, rough), parent, seg=20)

def text3d(body, loc, size, rgb, rot=(math.pi / 2, 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object; t.data.body = body; t.data.size = size; t.data.extrude = 0.03
    t.data.align_x = "CENTER"; t.data.align_y = "CENTER"; t.data.materials.append(M(rgb, 0.5))
    return t

# ---------------------------------------------------------------- character
def build_ball(who, spec):
    root = empty(f"{who}_root")
    o = ball(f"{who}_ball", (0, 0, 0), (0.28, 0.28, 0.28), spec.get("rgb", (1, 0.75, 0.1)), root, rough=0.25)
    o.data.materials[0] = M(spec.get("rgb", (1, 0.75, 0.1)), 0.25, 0.0, 1.0)
    top = empty(f"{who}_top", (0, 0, 0.4), root)
    return dict(root=root, top=top, ball=True, lane=spec.get("lane", 0.0), lane_to=spec.get("lane_to", 0.0), scale=1.0)

def build_char(who, spec):
    if spec.get("type") == "ball": return build_ball(who, spec)
    s = spec
    skin, shirt, pants, shoes = s["skin"], s["shirt"], s["pants"], s["shoes"]
    root = empty(f"{who}_root")
    hips = empty(f"{who}_hips", (0, 0, 1.0), root)
    parts = dict(root=root, hips=hips, legs={}, arms={})
    R6 = s.get("body") == "r6"                     # game-avatar proportions: flush blocks, small head, no separate hands
    for side in (-1, 1):
        if R6:
            hp = empty(f"{who}_hip{side}", (side * 0.25, 0, 1.0), root)
            box(f"{who}_leg{side}", (0, 0, -0.5), (0.5, 0.5, 1.0), pants, hp, bevel=0.03, rough=0.55)
            box(f"{who}_shoe{side}", (0, -0.01, -0.93), (0.51, 0.52, 0.15), shoes, hp, bevel=0.03, rough=0.5)
            parts["legs"][side] = hp; continue
        hp = empty(f"{who}_hip{side}", (side * 0.23, 0, 1.0), root)
        box(f"{who}_leg{side}", (0, 0, -0.47), (0.42, 0.44, 0.94), pants, hp)
        box(f"{who}_shoe{side}", (0, -0.06, -0.92), (0.46, 0.6, 0.2), shoes, hp, bevel=0.06)
        if s.get("old_shoes"):
            box(f"{who}_patch{side}", (0.1 * side, -0.37, -0.9), (0.16, 0.02, 0.1), (0.75, 0.72, 0.65), hp, bevel=0)
            box(f"{who}_sole{side}", (0, -0.06, -1.0), (0.47, 0.61, 0.05), (0.25, 0.18, 0.12), hp, bevel=0)
        else:
            box(f"{who}_sole{side}", (0, -0.06, -1.0), (0.47, 0.61, 0.05), (1, 1, 1), hp, bevel=0)
            box(f"{who}_swoosh{side}", (0.0, -0.37, -0.9), (0.28, 0.02, 0.06), s.get("shoe_stripe", (0.1, 0.1, 0.1)), hp, bevel=0)
        parts["legs"][side] = hp
    torso = empty(f"{who}_torso", (0, 0, 0), hips)
    box(f"{who}_chest", (0, 0, 0.5) if R6 else (0, 0, 0.48), (1.0, 0.5, 1.0) if R6 else (1.0, 0.52, 0.96), shirt, torso, bevel=0.03 if R6 else 0.05, rough=s.get("shirt_rough", 0.85), metal=s.get("shirt_metal", 0.0))
    if s.get("jacket_open"):
        box(f"{who}_tee", (0, -0.262, 0.48), (0.34, 0.02, 0.92), s["jacket_open"], torso, bevel=0, rough=0.9)
    if s.get("collar"): box(f"{who}_collar", (0, -0.262, 0.88), (0.36, 0.03, 0.14), s["collar"], torso, bevel=0, rough=0.6)
    if s.get("bowtie"):
        for sd in (-1, 1): box(f"{who}_bow{sd}", (sd * 0.08, -0.29, 0.84), (0.14, 0.04, 0.1), s["bowtie"], torso, bevel=0.02)
    if s.get("chain"):
        for k_ in range(9):
            a_ = -1.1 + k_ * 2.2 / 8
            box(f"{who}_ch{k_}", (math.sin(a_) * 0.26, -0.275, 0.92 - math.cos(a_) * 0.3 + 0.0), (0.06, 0.03, 0.06), (1, 0.78, 0.2), torso, bevel=0.01, rough=0.2, metal=1.0)
        box(f"{who}_medal", (0, -0.29, 0.58), (0.2, 0.04, 0.2), (1, 0.78, 0.2), torso, bevel=0.04, rough=0.15, metal=1.0)
    if s.get("stripe"): box(f"{who}_stripe", (0, -0.27, 0.55), (1.01, 0.02, 0.16), s["stripe"], torso, bevel=0)
    if s.get("pocket"): box(f"{who}_pocket", (0, -0.27, 0.25), (0.55, 0.03, 0.25), s["pocket"], torso, bevel=0.02)
    if s.get("whistle"):
        box(f"{who}_cord", (0, -0.265, 0.72), (0.04, 0.01, 0.4), (0.1, 0.1, 0.3), torso, bevel=0)
        box(f"{who}_whistle", (0, -0.29, 0.5), (0.12, 0.08, 0.1), (1, 0.85, 0.1), torso, bevel=0.02)
    for side in (-1, 1):
        if R6:
            sh = empty(f"{who}_sh{side}", (side * 0.75, 0, 0.95), torso)
            sl = s.get("sleeve", shirt); full = s.get("long_sleeves", False)
            box(f"{who}_arm{side}", (0, 0, -0.45), (0.5, 0.5, 1.0), sl if full else skin, sh, bevel=0.03, rough=0.55,
                metal=s.get("shirt_metal", 0.0) if (full and "sleeve" not in s) else 0.0)
            if not full: box(f"{who}_slv{side}", (0, 0, -0.12), (0.52, 0.52, 0.36), sl, sh, bevel=0.02, rough=s.get("shirt_rough", 0.6), metal=s.get("shirt_metal", 0.0) if "sleeve" not in s else 0.0)
            parts["arms"][side] = sh; continue
        sh = empty(f"{who}_sh{side}", (side * 0.69, 0, 0.88), torso)
        box(f"{who}_arm{side}", (0, 0, -0.38), (0.38, 0.44, 0.84), s.get("sleeve", shirt), sh, rough=s.get("shirt_rough", 0.85), metal=s.get("shirt_metal", 0.0) if "sleeve" not in s else 0.0)
        box(f"{who}_hand{side}", (0, 0, -0.86), (0.36, 0.4, 0.22), skin, sh)
        parts["arms"][side] = sh
    head = empty(f"{who}_head", (0, 0, 1.0 if R6 else 0.98), torso); head_rot = head
    if R6:
        head = empty(f"{who}_hs", (0, 0, 0.02), head_rot); head.scale = (0.68, 0.68, 0.68)
    box(f"{who}_skull", (0, 0, 0.44), (0.9, 0.84, 0.84), skin, head, bevel=0.2)
    blk = (0.04, 0.03, 0.04)
    eyes, glints, brows = {}, {}, {}
    for side in (-1, 1):
        eyes[side] = ball(f"{who}_eye{side}", (side * 0.18, -0.42, 0.5), (0.085, 0.03, 0.12), blk, head, rough=0.15)
        glints[side] = ball(f"{who}_gl{side}", (side * 0.18 - 0.03, -0.45, 0.55), (0.025, 0.01, 0.03), (1, 1, 1), head)
        brows[side] = box(f"{who}_brow{side}", (side * 0.18, -0.43, 0.7), (0.18, 0.03, 0.045), s.get("hair", blk), head, bevel=0)
    mouth = ball(f"{who}_mouth", (0, -0.425, 0.22), (0.09, 0.02, 0.025), (0.16, 0.03, 0.04), head)
    if s.get("shades"):
        for side in (-1, 1): box(f"{who}_lens{side}", (side * 0.19, -0.44, 0.52), (0.3, 0.04, 0.2), (0.02, 0.02, 0.03), head, bevel=0.03, rough=0.05)
        box(f"{who}_bridge", (0, -0.44, 0.56), (0.12, 0.03, 0.04), (1, 0.78, 0.2), head, bevel=0, rough=0.2, metal=1.0)
    style = s.get("style", "short")
    hc = s.get("hair", (0.1, 0.07, 0.05))
    if style == "cap":
        box(f"{who}_cap", (0, 0.02, 0.88), (0.96, 0.9, 0.26), s["cap"], head, bevel=0.08)
        box(f"{who}_brim", (0, -0.5, 0.79), (0.76, 0.36, 0.06), s["cap"], head, bevel=0.03)
        box(f"{who}_capback", (0, 0.4, 0.62), (0.92, 0.1, 0.25), hc, head, bevel=0.03)
    elif style == "spiky":
        box(f"{who}_hairbase", (0, 0.03, 0.85), (0.94, 0.9, 0.2), hc, head, bevel=0.05)
        for i, (dx, dy, rz) in enumerate(((-0.3, -0.2, 0.4), (0, -0.25, 0), (0.3, -0.2, -0.4), (-0.15, 0.15, 0.2), (0.2, 0.15, -0.2))):
            sp = box(f"{who}_spike{i}", (dx, dy, 1.0), (0.22, 0.22, 0.3), hc, head, bevel=0.03)
            sp.rotation_euler = (0.3 * (1 if dy < 0 else -1), rz, 0.6)
    elif style == "shaggy":                        # layered "mesh hair" look: chunky strands over the forehead and sides
        box(f"{who}_hairbase", (0, 0.04, 0.84), (1.0, 0.96, 0.3), hc, head, bevel=0.1, rough=0.55)
        rnd_ = random.Random(len(who) * 7)
        for i in range(9):
            ang = -1.25 + i * 2.5 / 8
            st = box(f"{who}_strand{i}", (math.sin(ang) * 0.42, -math.cos(ang) * 0.42 + 0.02, 0.72 - abs(math.sin(ang)) * 0.12),
                     (0.2, 0.12, 0.42 + rnd_.uniform(-0.06, 0.08)), hc, head, bevel=0.05, rough=0.55)
            st.rotation_euler = (math.radians(-18 * math.cos(ang)), math.radians(14 * math.sin(ang)), -ang)
        for side in (-1, 1):
            sd = box(f"{who}_side{side}", (side * 0.5, 0.08, 0.52), (0.14, 0.8, 0.55), hc, head, bevel=0.05, rough=0.55)
            sd.rotation_euler = (0, math.radians(-8 * side), 0)
        box(f"{who}_hairback", (0, 0.45, 0.5), (0.98, 0.14, 0.78), hc, head, bevel=0.05, rough=0.55)
        for i in range(3):
            tf = box(f"{who}_tuft{i}", (-0.25 + i * 0.25, 0.05, 1.02), (0.22, 0.5, 0.18), hc, head, bevel=0.05, rough=0.55)
            tf.rotation_euler = (math.radians(20), math.radians(-20 + i * 20), 0)
    elif style == "pigtails":
        box(f"{who}_hairtop", (0, 0.03, 0.84), (0.96, 0.92, 0.24), hc, head, bevel=0.08)
        box(f"{who}_bangs", (0, -0.42, 0.79), (0.9, 0.06, 0.16), hc, head, bevel=0.02)
        box(f"{who}_hairback", (0, 0.42, 0.5), (0.94, 0.1, 0.7), hc, head, bevel=0.03)
        for side in (-1, 1):
            box(f"{who}_tail{side}", (side * 0.6, 0.1, 0.6), (0.26, 0.26, 0.42), hc, head, bevel=0.08)
            box(f"{who}_bow{side}", (side * 0.52, 0.1, 0.84), (0.16, 0.16, 0.12), s.get("bow", (1, 0.4, 0.6)), head, bevel=0.03)
    else:
        box(f"{who}_hairtop", (0, 0.03, 0.85), (0.94, 0.9, 0.2), hc, head, bevel=0.08)
        box(f"{who}_hairback", (0, 0.42, 0.62), (0.92, 0.1, 0.35), hc, head, bevel=0.03)
    if s.get("mustache"): box(f"{who}_must", (0, -0.43, 0.36), (0.34, 0.04, 0.08), hc, head, bevel=0.02)
    top = empty(f"{who}_top", (0, 0, 1.05), head)
    # props
    props = {}
    gold = (1, 0.75, 0.1)
    props["ball"] = [ball(f"{who}_pball", (0, -0.05, -1.12), (0.28, 0.28, 0.28), gold, parts["arms"][1], rough=0.25)]
    props["ball"][0].data.materials[0] = M(gold, 0.25, 0.0, 1.0)
    props["trophy"] = [box(f"{who}_tr_cup", (0, -0.85, 0.78), (0.56, 0.5, 0.48), gold, torso, bevel=0.12, rough=0.2, emit=0.15),
                       box(f"{who}_tr_rim", (0, -0.85, 1.03), (0.62, 0.56, 0.06), gold, torso, bevel=0.02, rough=0.2, emit=0.15),
                       box(f"{who}_tr_hl", (-0.36, -0.85, 0.8), (0.12, 0.1, 0.3), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_hr", (0.36, -0.85, 0.8), (0.12, 0.1, 0.3), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_stem", (0, -0.85, 0.46), (0.14, 0.14, 0.2), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_base", (0, -0.85, 0.32), (0.44, 0.38, 0.12), (0.35, 0.2, 0.1), torso, bevel=0.02)]
    for objs in props.values():
        for o in objs: o.hide_render = True
    parts.update(head=head_rot, eyes=eyes, glints=glints, brows=brows, mouth=mouth, top=top, props=props,
                 scale=s.get("scale", 1.0), lane=s.get("lane", 0.0))
    root.scale = (parts["scale"],) * 3
    return parts

# ---------------------------------------------------------------- world: school sports field
def build_world():
    leo3d.setup_world((0.32, 0.62, 1.0), 3.0)
    box("grass", (0, 10, -0.05), (200, 120, 0.1), (0.25, 0.62, 0.2), bevel=0)
    box("track", (10, 1.0, 0.0), (90, 5.2, 0.04), (0.82, 0.36, 0.26), bevel=0)
    for y in (-1.55, -0.0 + 0.75, 2.25, 3.55):
        box(f"lane{y}", (10, y, 0.03), (90, 0.06, 0.02), (1, 1, 1), bevel=0)
    box("startline", (X3(330), 1.0, 0.03), (0.15, 5.2, 0.02), (1, 1, 1), bevel=0)
    fx = X3(tl.get("finish_x", 3450))
    for i in range(14):
        for j in range(2):
            box(f"chk{i}{j}", (fx + j * 0.3 - 0.15, -1.5 + i * 0.37 + 0.18, 0.035), (0.3, 0.37, 0.02),
                (0.05, 0.05, 0.05) if (i + j) % 2 else (1, 1, 1), bevel=0)
    for y in (-2.2, 4.2):
        box(f"pole{y}", (fx, y, 2.4), (0.3, 0.3, 4.8), (0.2, 0.35, 0.85), bevel=0.05)
    box("banner", (fx, 1.0, 4.6), (0.3, 6.8, 1.0), (0.2, 0.35, 0.85), bevel=0.05)
    t = text3d("FINISH", (fx - 0.17, 1.0, 4.6), 0.75, (1, 1, 1), rot=(math.pi / 2, 0, -math.pi / 2))
    # bleachers with crowd
    rnd = random.Random(7); crowd = []
    pal = [(0.95, 0.3, 0.3), (0.3, 0.55, 0.95), (1, 0.8, 0.2), (0.4, 0.8, 0.4), (0.8, 0.45, 0.9), (1, 0.55, 0.2), (0.2, 0.75, 0.75)]
    skins = [(1, 0.82, 0.68), (0.78, 0.55, 0.38), (0.45, 0.28, 0.16), (0.95, 0.72, 0.55)]
    for r in range(3):
        box(f"step{r}", (10, 6.5 + r * 1.2, 0.35 + r * 0.6), (60, 1.2, 0.7 + r * 1.2), (0.55, 0.6, 0.72), bevel=0.03)
        for k in range(26):
            x = -12 + k * 2.2 + rnd.uniform(-0.4, 0.4) + r * 0.7
            z = 0.7 + r * 1.2 + 0.0
            p = empty(f"fan{r}_{k}", (x, 6.5 + r * 1.2, z))
            box(f"fb{r}{k}", (0, 0, 0.45), (0.7, 0.4, 0.8), rnd.choice(pal), p)
            box(f"fh{r}{k}", (0, 0, 1.15), (0.55, 0.5, 0.5), rnd.choice(skins), p, bevel=0.1)
            arms = []
            for side in (-1, 1):
                a = empty(f"fa{r}{k}{side}", (side * 0.45, 0, 0.75), p)
                box(f"fab{r}{k}{side}", (0, 0, -0.3), (0.22, 0.25, 0.6), rnd.choice(pal), a, bevel=0.03); arms.append(a)
            crowd.append((p, arms, rnd.uniform(0, 6)))
    # school building
    box("school", (8, 30, 5), (44, 6, 10), (0.96, 0.88, 0.72), bevel=0.1)
    box("roof", (8, 30, 10.4), (46, 7, 0.8), (0.75, 0.25, 0.22), bevel=0.1)
    for i in range(10):
        for j in range(2):
            box(f"win{i}{j}", (-12 + i * 4.4, 26.95, 3 + j * 3.6), (2.2, 0.1, 1.8), (0.6, 0.85, 1.0), bevel=0, rough=0.2)
    box("door", (8, 26.95, 1.4), (3, 0.1, 2.8), (0.5, 0.3, 0.18), bevel=0)
    text3d("SUNNY HILLS SCHOOL", (8, 26.85, 8.6), 1.6, (0.2, 0.3, 0.7))
    for (x, y, h) in ((-22, 18, 3), (-16, 22, 4), (26, 19, 3.5), (34, 22, 4), (-30, 24, 4)):
        box(f"trunk{x}", (x, y, h / 2), (0.7, 0.7, h), (0.45, 0.28, 0.15), bevel=0.03)
        box(f"leaf{x}", (x, y, h + 1.2), (3, 3, 2.6), (0.15, 0.5, 0.2), bevel=0.2)
        box(f"leaf2{x}", (x + 0.3, y, h + 2.7), (2, 2, 1.6), (0.2, 0.58, 0.25), bevel=0.2)
    for (x, y, z, s) in ((-20, 70, 22, 1.2), (5, 80, 26, 1.6), (30, 70, 20, 1.0)):
        for k, (dx, dz, w, h) in enumerate(((0, 0, 6, 2.4), (3, 1.2, 4, 2), (-3.5, 0.6, 4, 1.8))):
            box(f"cloud{x}{k}", (x + dx * s, y, z + dz * s), (w * s, 2, h * s), (1, 1, 1), bevel=0, emit=1.2)
    return crowd

# ---------------------------------------------------------------- world: sunny suburban town street
def prism_roof(name, loc, w, d, h, rgb):
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1, radius2=0, depth=1, location=loc, rotation=(0, 0, math.pi / 4))
    o = bpy.context.object; o.name = name; o.scale = (w * 0.72, d * 0.72, h)
    o.data.materials.append(M(rgb, 0.8)); return o

def tree(name, x, y, h=3.2, s=1.0):
    leo3d.cyl(f"{name}_t", (x, y, h / 2), 0.16 * s, h, M((0.38, 0.25, 0.15), 0.9), verts=12)
    rnd = random.Random(hash(name) % 999)
    for k in range(6):
        ball(f"{name}_l{k}", (x + rnd.uniform(-0.7, 0.7) * s, y + rnd.uniform(-0.5, 0.5) * s, h + rnd.uniform(0.2, 1.3) * s),
             (rnd.uniform(0.8, 1.15) * s,) * 3, rnd.choice(((0.18, 0.42, 0.15), (0.22, 0.48, 0.18), (0.15, 0.36, 0.12))), rough=0.9)

def house(name, x, y, w, rgb, roof):
    box(f"{name}_b", (x, y, 1.9), (w, 5, 3.8), rgb, bevel=0.03, rough=0.85)
    prism_roof(f"{name}_r", (x, y, 4.6), w + 0.6, 5.6, 1.8, roof)
    for k in range(int(w // 2.2)):
        wx = x - w / 2 + 1.2 + k * 2.2
        box(f"{name}_w{k}", (wx, y - 2.52, 2.6), (1.1, 0.06, 1.0), (0.55, 0.7, 0.8), bevel=0, rough=0.3, emit=0.25)
        box(f"{name}_wf{k}", (wx, y - 2.53, 2.6), (1.25, 0.04, 1.15), (0.95, 0.95, 0.95), bevel=0, rough=0.6)
    box(f"{name}_d", (x + w / 2 - 1.0, y - 2.52, 1.05), (0.9, 0.06, 2.1), (0.45, 0.25, 0.15), bevel=0, rough=0.6)

def build_town():
    leo3d.setup_world((0.42, 0.62, 0.95), 2.3)
    w = bpy.context.scene.world; bg = w.node_tree.nodes["Background"]; bg.inputs["Strength"].default_value = 0.45
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.angle = math.radians(3); o.rotation_euler = (math.radians(48), math.radians(12), math.radians(-35))
    gx = X3(tl.get("gate_x", 1560))
    box("road", (5, -6.5, -0.04), (220, 7, 0.08), (0.22, 0.22, 0.24), bevel=0, rough=0.95)
    for k in range(-30, 40): box(f"dash{k}", (k * 3.0, -6.5, 0.005), (1.4, 0.15, 0.02), (0.95, 0.85, 0.3), bevel=0, rough=0.7)
    box("curb", (5, -2.85, 0.05), (220, 0.3, 0.2), (0.7, 0.7, 0.68), bevel=0.02, rough=0.8)
    box("walk", (5, -0.6, 0.02), (220, 4.2, 0.08), (0.6, 0.58, 0.55), bevel=0, rough=0.9)
    for k in range(-60, 80): box(f"crack{k}", (k * 1.5, -0.6, 0.065), (0.03, 4.2, 0.01), (0.45, 0.44, 0.42), bevel=0)
    box("grass", (5, 30, -0.03), (220, 56, 0.06), (0.3, 0.55, 0.22), bevel=0, rough=1.0)
    box("grass_f", (5, -30, -0.06), (220, 40, 0.06), (0.3, 0.55, 0.22), bevel=0, rough=1.0)
    # the big house behind a gold gate
    box("mansion", (gx, 13, 3.4), (14, 8, 6.8), (0.9, 0.87, 0.8), bevel=0.05, rough=0.7)
    box("m_roof", (gx, 13, 7.0), (15, 9, 0.5), (0.3, 0.3, 0.34), bevel=0.05)
    box("m_top", (gx, 13, 8.2), (8, 6, 2.0), (0.96, 0.95, 0.92), bevel=0.05)
    prism_roof("m_top_r", (gx, 13, 9.8), 8.6, 6.6, 1.4, (0.3, 0.3, 0.34))
    for k in range(6): leo3d.cyl(f"col{k}", (gx - 5 + k * 2, 8.6, 3.0), 0.28, 6.0, M((1, 1, 1), 0.5), verts=20)
    box("porch", (gx, 8.4, 6.2), (12, 1.6, 0.4), (0.96, 0.95, 0.92), bevel=0.03)
    for i in range(6):
        for j in range(2):
            box(f"mw{i}{j}", (gx - 6.3 + i * 2.5, 8.97, 1.8 + j * 3.0), (1.2, 0.06, 1.8), (0.4, 0.55, 0.65), bevel=0, rough=0.05)
    box("m_door", (gx, 8.97, 1.5), (1.8, 0.08, 3.0), (0.35, 0.18, 0.08), bevel=0.02)
    box("path", (gx, 5.5, 0.01), (2.6, 7, 0.04), (0.85, 0.82, 0.75), bevel=0)
    leo3d.cyl("fountain", (gx + 4.5, 6.0, 0.35), 1.4, 0.7, M((0.85, 0.85, 0.85), 0.6), verts=32)
    leo3d.cyl("water", (gx + 4.5, 6.0, 0.66), 1.25, 0.05, M((0.35, 0.6, 0.8), 0.05), verts=32)
    for sd in (-1, 1):
        for k in range(5): ball(f"hedge{sd}{k}", (gx + sd * (3 + k * 1.6), 2.4, 0.7), (0.9, 0.7, 0.8), (0.18, 0.4, 0.15), rough=0.95)
    # fence + gold gate
    for k in range(-40, 60):
        fxk = k * 0.5
        if abs(fxk - gx) < 1.6: continue
        box(f"bar{k}", (fxk, 1.6, 0.8), (0.07, 0.07, 1.6), (0.12, 0.12, 0.13), bevel=0, rough=0.3, metal=0.8)
    box("rail", (5, 1.6, 1.55), (220, 0.08, 0.08), (0.12, 0.12, 0.13), bevel=0, rough=0.3, metal=0.8)
    for sd in (-1, 1): box(f"gp{sd}", (gx + sd * 1.65, 1.6, 1.3), (0.4, 0.4, 2.6), (0.9, 0.88, 0.84), bevel=0.04)
    gates = []
    for sd in (-1, 1):
        hinge = empty(f"hinge{sd}", (gx + sd * 1.45, 1.6, 0))
        for k in range(6):
            box(f"gb{sd}{k}", (-sd * (0.12 + k * 0.25), 0, 1.0), (0.06, 0.06, 2.0), (1, 0.76, 0.2), hinge, bevel=0, rough=0.2, metal=1.0)
        box(f"gr{sd}", (-sd * 0.72, 0, 1.95), (1.45, 0.08, 0.1), (1, 0.76, 0.2), hinge, bevel=0, rough=0.2, metal=1.0)
        box(f"gr2{sd}", (-sd * 0.72, 0, 0.3), (1.45, 0.08, 0.1), (1, 0.76, 0.2), hinge, bevel=0, rough=0.2, metal=1.0)
        gates.append((hinge, sd))
    # neighbour houses, trees, lamps, a parked car
    rnd = random.Random(5)
    hx = gx - 9
    while hx > -40:
        wd = rnd.choice((7, 8, 9)); house(f"h{int(hx)}", hx - wd / 2, 7.5, wd, rnd.choice(((0.9, 0.85, 0.72), (0.72, 0.82, 0.9), (0.95, 0.78, 0.7), (0.85, 0.9, 0.78))),
                                          rnd.choice(((0.55, 0.25, 0.2), (0.3, 0.32, 0.38), (0.4, 0.3, 0.25))))
        tree(f"tr{int(hx)}", hx - wd - 1.2, 4.0, 3.0, 0.9); hx -= wd + 3.5
    hx = gx + 9
    while hx < 50:
        wd = rnd.choice((7, 8, 9)); house(f"h{int(hx)}", hx + wd / 2, 7.5, wd, rnd.choice(((0.9, 0.85, 0.72), (0.72, 0.82, 0.9), (0.95, 0.78, 0.7))), (0.55, 0.25, 0.2))
        tree(f"tr{int(hx)}", hx + wd + 1.2, 4.0, 3.0, 0.9); hx += wd + 3.5
    for k in range(-6, 9):
        lx = k * 7.0 + 1.5
        if -2.5 < lx < X3(tl.get("gate_x", 1560)) + 3: continue
        leo3d.cyl(f"lamp{k}", (lx, -2.3, 2.0), 0.07, 4.0, M((0.15, 0.15, 0.16), 0.4), verts=10)
        box(f"lh{k}", (lx, -2.0, 4.0), (0.3, 0.7, 0.18), (0.15, 0.15, 0.16), bevel=0.02)
    car = empty("car", (X3(-200), -4.6, 0))
    box("car_b", (0, 0, 0.6), (4.2, 1.8, 0.8), (0.75, 0.12, 0.12), car, bevel=0.12, rough=0.25, metal=0.4)
    box("car_t", (-0.2, 0, 1.25), (2.3, 1.6, 0.6), (0.75, 0.12, 0.12), car, bevel=0.15, rough=0.25, metal=0.4)
    box("car_w", (-0.2, -0.81, 1.25), (2.0, 0.02, 0.45), (0.2, 0.25, 0.3), car, bevel=0, rough=0.05)
    for (dx, dy) in ((-1.3, -0.9), (1.3, -0.9), (-1.3, 0.9), (1.3, 0.9)):
        leo3d.cyl(f"wh{dx}{dy}", (dx, dy, 0.35), 0.35, 0.3, M((0.06, 0.06, 0.06), 0.8), rot=(math.pi / 2, 0, 0), parent=car, verts=20)
    for (x, y, z, s_) in ((-30, 90, 30, 1.6), (0, 100, 36, 2.0), (30, 90, 28, 1.4)):
        for k, (dx, dz, r_) in enumerate(((0, 0, 4), (4, 1, 3), (-4, 0.5, 3.2))):
            ball(f"cl{x}{k}", (x + dx * s_, y, z + dz * s_), (r_ * s_, 2, r_ * s_ * 0.6), (1, 1, 1), rough=1.0)
    return gates

# ---------------------------------------------------------------- timeline helpers
def at(lst, t, default=None):
    v = default
    for a, x in lst:
        if t >= a: v = x
    return v

def since(lst, t):
    cur, prev, t0 = None, None, -99
    for a, x in lst:
        if t >= a: prev, cur, t0 = cur, x, a
    return cur, prev, t0

def char_x(who, t):
    base = tl["cast"][who]["x"]; walking = 0; speed = 0
    for (a, b, x0, x1) in tl["moves"][who]:
        if t >= b: base = x1
        elif t >= a:
            base = x0 + (x1 - x0) * (t - a) / max(1e-6, b - a); walking = 1 if x1 > x0 else -1; speed = abs(x1 - x0) / max(1e-6, b - a)
    return base, walking, speed

def mouth_env(who, t):
    for l in tl["lines"]:
        if l["who"] == who and l["t0"] <= t < l["t1"]:
            e = l["env"]; return e[min(int((t - l["t0"]) * FPS), len(e) - 1)]
    return 0.0

def jump_amt(who, t):
    for l in tl["lines"]:
        if l["who"] == who and l["emo"] in ("shock", "joy") and 0 <= t - l["t0"] < 0.45:
            return math.sin((t - l["t0"]) / 0.45 * math.pi) * 0.45
    return 0.0

def cheering(t):
    return any(n == "applause" and st <= t < st + 3.2 for st, n in tl["sfx"])

# poses: (left side, left fwd, right side, right fwd, head tilt, brow angle, body lean)
POSE = {
    "normal": (6, 0, 6, 0, 0, 0, 0), "happy": (6, 0, 6, 0, -4, 0, 0), "down": (2, 5, 2, 5, 16, -18, 6),
    "sad": (2, 5, 2, 5, 18, -22, 6), "shock": (150, 0, 150, 0, -8, 0, -4), "joy": (155, 0, 155, 0, -10, 0, -4),
    "mean": (25, 40, 6, 85, -14, 22, -6), "laugh": (25, 50, 25, 50, -18, 10, -8), "sorry": (6, 0, 15, 120, 10, -18, 4),
    "hold": (6, 0, 10, 75, 0, 0, 0), "determined": (10, 20, 10, 20, -2, 20, 2), "point": (6, 0, 6, 90, 0, 0, 0),
    "fallen": (60, 0, 60, 0, -20, -25, 0), "hurt": (8, 30, 8, 30, 14, -25, 10), "cheer": (150, 0, 150, 0, -8, 0, 0),
    "smug": (6, 0, 6, 0, -12, 15, -3), "wave": (6, 0, 6, 0, -4, 0, 0), "throw": (6, 0, 20, 160, -6, 15, -6),
    "bow": (6, 10, 6, 10, 20, 0, 32), "scared": (10, 40, 10, 40, 6, -25, 4),
}

def pose_vals(emo): return POSE.get(emo, POSE["normal"])

# ---------------------------------------------------------------- build scene
leo3d.reset()
WORLD = tl.get("world", "field")
crowd = build_world() if WORLD == "field" else []
gates = build_town() if WORLD == "town" else []
leo3d.setup_render(WID, WID * 16 // 9, SAMPLES, FPS3)
if WORLD == "town":
    vs = bpy.context.scene.view_settings
    for vt, lk in (("Standard", "Medium High Contrast"), ("Standard", "None")):
        try:
            vs.view_transform = vt; vs.look = lk; print("view", vt, lk); break
        except Exception: pass
sc = bpy.context.scene; sc.render.use_freestyle = False
chars = {who: build_char(who, spec) for who, spec in tl["cast3d"].items()}
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 34

# precompute smoothed camera path for all frames (deterministic across parallel chunks)
def zoom_at(t):
    z = tl["zooms"]; cur = z[0][1:]
    for e in z[1:]:
        if t >= e[0]:
            k = max(0, min(1, (t - e[0]) / 0.8)); k = k * k * (3 - 2 * k)
            cur = [c + (n - c) * k for c, n in zip(cur, e[1:])]
    return cur
cam_path = []; fx_s = None
for i in range(N + 1):
    t = i / FPS3
    s_, zx, zy = zoom_at(t)
    group = at(tl["focus"], t, None)
    if group:
        xs = [X3(char_x(w, t)[0]) for w in group if char_x(w, t)[0] > -900]
        fx = sum(xs) / len(xs) if xs else X3(zx)
    else:
        fx = X3(zx)
    fx_s = fx if fx_s is None else fx_s + (fx - fx_s) * 0.18
    cam_path.append((fx_s, s_, zy))

def set_frame(t, i):
    gemo = since(tl["emos"].get("gate", []), t)
    for (hinge, sd) in gates:
        k_ = min(1, max(0, (t - gemo[2]) / 1.2)) if gemo[0] == "open" else 0
        k_ = k_ * k_ * (3 - 2 * k_); hinge.rotation_euler = (0, 0, -sd * math.radians(100) * k_)
    for who, p in chars.items():
        x, walking, speed = char_x(who, t)
        root = p["root"]
        if x <= -900:
            root.location = (0, 0, -60); continue
        if p.get("ball"):
            kk = 0.0; z = 1.3
            for (a, b, x0, x1) in tl["moves"][who]:
                if a <= t < b and b > a: kk = (t - a) / (b - a); z = 1.3 + math.sin(kk * math.pi) * 3.2 - kk * 1.0
                elif t >= b and b > a: kk = 1.0; z = 0.28
            root.location = (X3(x), p["lane"] + (p["lane_to"] - p["lane"]) * kk, z); root.rotation_euler = (t * 9, t * 4, 0)
            continue
        emo, prev, t_emo = since(tl["emos"][who], t)
        emo = emo or "normal"; prev = prev or emo
        k = min(1, (t - t_emo) / 0.25)
        a = pose_vals(emo); b = pose_vals(prev)
        v = [bb + (aa - bb) * k for aa, bb in zip(a, b)]
        lsd, lfw, rsd, rfw, tilt, brow, lean = v
        m = mouth_env(who, t)
        facing = tl["cast"][who]["facing"]
        run = walking != 0
        phase = t * (11 if speed > 250 else 6)
        swing = (45 if speed > 250 else 25) if run else 0
        facing = at(tl.get("faces", {}).get(who, []), t, facing)
        rz = math.radians(90 * walking) if run else math.radians((tl["cast3d"][who].get("turn", 28)) * facing if emo not in ("fallen",) else 90 * facing)
        root.rotation_euler = (math.radians(90) if emo == "fallen" else 0, 0, rz)
        bob = abs(math.sin(phase)) * (0.12 if speed > 250 else 0.05) if run else math.sin(t * 2.3 + len(who)) * 0.015
        root.location = (X3(x), p["lane"], (0.28 if emo == "fallen" else 0) + bob + jump_amt(who, t))
        for side in (-1, 1):
            p["legs"][side].rotation_euler = (math.radians(swing * math.sin(phase) * side), 0, 0)
        wave = math.sin(t * 10) * 15 if emo in ("joy", "cheer") or (emo == "happy" and m > 0.1) else 0
        laugh = math.sin(t * 18) * 4 if emo in ("laugh", "mean") else 0
        if run:
            p["arms"][-1].rotation_euler = (math.radians(-swing * math.sin(phase)), math.radians(8), 0)
            p["arms"][1].rotation_euler = (math.radians(swing * math.sin(phase)), math.radians(-8), 0)
        else:
            p["arms"][-1].rotation_euler = (math.radians(-lfw), math.radians(lsd + wave), 0)
            p["arms"][1].rotation_euler = (math.radians(-rfw), math.radians(-(rsd + wave) if rfw < 60 else -rsd), 0)
            if emo == "happy" and m > 0.1: p["arms"][1].rotation_euler = (0, math.radians(-150 - wave), 0)
            if emo == "wave": p["arms"][1].rotation_euler = (0, math.radians(-150 - math.sin(t * 12) * 20), 0)
        p["hips"].location.z = 1.0
        p["hips"].rotation_euler = (math.radians(lean + (8 if run and speed > 250 else 0) + laugh), 0, 0)
        p["head"].rotation_euler = (math.radians(tilt + m * 5 * math.sin(t * 13)), 0, math.radians(math.sin(t * 0.8 + len(who)) * 5))
        blink = ((t + len(who) * 0.7) % 3.4) < 0.12
        big = emo in ("shock", "joy")
        for side in (-1, 1):
            p["eyes"][side].scale = (0.085, 0.03, 0.012 if blink else (0.15 if big else 0.12))
            p["glints"][side].hide_render = blink
            p["brows"][side].rotation_euler = (0, math.radians(brow * side), 0)
            p["brows"][side].location.z = 0.76 if big else 0.7
        open_ = m if m > 0.06 else (0.6 if emo == "shock" else 0.0)
        p["mouth"].scale = (0.1 + 0.03 * open_, 0.02, 0.02 + 0.06 * open_)
        if emo in ("joy", "happy", "laugh", "mean", "cheer") and m < 0.06: p["mouth"].scale = (0.13, 0.02, 0.05)
        item = at(tl["props"].get(who, []), t, None)
        for name, objs in p["props"].items():
            for o in objs: o.hide_render = name != item
        if item == "ball":
            p["arms"][1].rotation_euler = (math.radians(-70), math.radians(-10), 0)
        if item == "trophy":
            p["arms"][1].rotation_euler = (math.radians(-62), math.radians(22), 0)
            p["arms"][-1].rotation_euler = (math.radians(-62), math.radians(-22), 0)
    cheer = cheering(t)
    for (pp, arms, ph) in crowd:
        up = math.radians(150 + math.sin(t * 9 + ph) * 20) if cheer else math.radians(5)
        arms[0].rotation_euler = (0, up, 0); arms[1].rotation_euler = (0, -up, 0)
        pp.location.z = pp.location.z if not cheer else pp.location.z
    fx, s_, zy = cam_path[i]
    D = 8.2 / s_
    tz = max(0.25, (1560 - zy) / U)
    cam.location = Vector((fx + math.sin(t * 0.3) * 0.25, -D, tz + 0.35 + 0.55 * min(1, 1.4 / s_) + D * 0.05))
    d = Vector((fx, 0.6 * min(1, 1.4 / s_), tz)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

anch_path = os.path.join(out, "anchors.json")
anchors = json.load(open(anch_path))["anchors"] if os.path.exists(anch_path) else {}
t_start = time.time(); rendered = 0
for i in range(START, END):
    t = i / FPS3
    set_frame(t, i)
    bpy.context.view_layer.update()
    fr = {}
    for who, p in chars.items():
        if p["root"].location.z < -10: continue
        q = world_to_camera_view(sc, cam, p["top"].matrix_world.translation)
        if 0 < q.x < 1 and 0 < q.y < 1 and q.z > 0: fr[who] = [q.x, 1 - q.y]
    anchors[str(i)] = fr
    fn = os.path.join(out, f"f_{i:04d}.png")
    if not os.path.exists(fn):
        sc.render.filepath = fn; bpy.ops.render.render(write_still=True); rendered += 1
        print(f"frame {i}/{N}  avg {(time.time() - t_start) / rendered:.1f}s", flush=True)
    if i % 10 == 0: json.dump({"fps": FPS3, "anchors": anchors}, open(anch_path, "w"))
json.dump({"fps": FPS3, "anchors": anchors}, open(anch_path, "w"))
print("done", out)
