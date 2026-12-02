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
def M(rgb, rough=0.7, emit=0.0):
    key = (tuple(round(v, 3) for v in rgb), rough, emit)
    if key not in _mats: _mats[key] = mat(f"m{len(_mats)}", rgb, rough=rough, emit=emit)
    return _mats[key]

def box(name, loc, size, rgb, parent=None, bevel=0.05, rough=0.7, emit=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "NONE"
    o.data.materials.append(M(rgb, rough, emit))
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
def build_char(who, spec):
    s = spec
    skin, shirt, pants, shoes = s["skin"], s["shirt"], s["pants"], s["shoes"]
    root = empty(f"{who}_root")
    hips = empty(f"{who}_hips", (0, 0, 1.0), root)
    parts = dict(root=root, hips=hips, legs={}, arms={})
    for side in (-1, 1):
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
    box(f"{who}_chest", (0, 0, 0.48), (1.0, 0.52, 0.96), shirt, torso)
    if s.get("stripe"): box(f"{who}_stripe", (0, -0.27, 0.55), (1.01, 0.02, 0.16), s["stripe"], torso, bevel=0)
    if s.get("pocket"): box(f"{who}_pocket", (0, -0.27, 0.25), (0.55, 0.03, 0.25), s["pocket"], torso, bevel=0.02)
    if s.get("whistle"):
        box(f"{who}_cord", (0, -0.265, 0.72), (0.04, 0.01, 0.4), (0.1, 0.1, 0.3), torso, bevel=0)
        box(f"{who}_whistle", (0, -0.29, 0.5), (0.12, 0.08, 0.1), (1, 0.85, 0.1), torso, bevel=0.02)
    for side in (-1, 1):
        sh = empty(f"{who}_sh{side}", (side * 0.69, 0, 0.88), torso)
        box(f"{who}_arm{side}", (0, 0, -0.38), (0.38, 0.44, 0.84), s.get("sleeve", shirt), sh)
        box(f"{who}_hand{side}", (0, 0, -0.86), (0.36, 0.4, 0.22), skin, sh)
        parts["arms"][side] = sh
    head = empty(f"{who}_head", (0, 0, 0.98), torso)
    box(f"{who}_skull", (0, 0, 0.44), (0.9, 0.84, 0.84), skin, head, bevel=0.2)
    blk = (0.04, 0.03, 0.04)
    eyes, glints, brows = {}, {}, {}
    for side in (-1, 1):
        eyes[side] = ball(f"{who}_eye{side}", (side * 0.18, -0.42, 0.5), (0.085, 0.03, 0.12), blk, head, rough=0.15)
        glints[side] = ball(f"{who}_gl{side}", (side * 0.18 - 0.03, -0.45, 0.55), (0.025, 0.01, 0.03), (1, 1, 1), head)
        brows[side] = box(f"{who}_brow{side}", (side * 0.18, -0.43, 0.7), (0.18, 0.03, 0.045), s.get("hair", blk), head, bevel=0)
    mouth = ball(f"{who}_mouth", (0, -0.425, 0.25), (0.09, 0.02, 0.025), (0.3, 0.05, 0.07), head)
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
    props["trophy"] = [box(f"{who}_tr_cup", (0, -0.85, 0.78), (0.56, 0.5, 0.48), gold, torso, bevel=0.12, rough=0.2, emit=0.15),
                       box(f"{who}_tr_rim", (0, -0.85, 1.03), (0.62, 0.56, 0.06), gold, torso, bevel=0.02, rough=0.2, emit=0.15),
                       box(f"{who}_tr_hl", (-0.36, -0.85, 0.8), (0.12, 0.1, 0.3), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_hr", (0.36, -0.85, 0.8), (0.12, 0.1, 0.3), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_stem", (0, -0.85, 0.46), (0.14, 0.14, 0.2), gold, torso, bevel=0.03, rough=0.2),
                       box(f"{who}_tr_base", (0, -0.85, 0.32), (0.44, 0.38, 0.12), (0.35, 0.2, 0.1), torso, bevel=0.02)]
    for objs in props.values():
        for o in objs: o.hide_render = True
    parts.update(head=head, eyes=eyes, glints=glints, brows=brows, mouth=mouth, top=top, props=props,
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
}

def pose_vals(emo): return POSE.get(emo, POSE["normal"])

# ---------------------------------------------------------------- build scene
leo3d.reset()
crowd = build_world()
leo3d.setup_render(WID, WID * 16 // 9, SAMPLES, FPS3)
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
    for who, p in chars.items():
        x, walking, speed = char_x(who, t)
        root = p["root"]
        if x <= -900:
            root.location = (0, 0, -60); continue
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
        rz = math.radians(90 * walking) if run else math.radians(28 * facing if emo not in ("fallen",) else 90 * facing)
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
        p["mouth"].scale = (0.09 + 0.03 * open_, 0.02, 0.022 + 0.1 * open_)
        if emo in ("joy", "happy", "laugh", "mean", "cheer") and m < 0.06: p["mouth"].scale = (0.13, 0.02, 0.05)
        item = at(tl["props"].get(who, []), t, None)
        for name, objs in p["props"].items():
            for o in objs: o.hide_render = name != item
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
