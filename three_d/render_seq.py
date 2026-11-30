"""Render a 3D background sequence for a cartoon episode.
1) python3 cartoon/cartoon.py episodes/X_3d.py --export timeline.json
2) python3 three_d/render_seq.py timeline.json OUTDIR [fps=15] [width=720] [samples=12] [start] [end]
3) python3 cartoon/cartoon.py episodes/X_3d.py        (composites HUD/captions over OUTDIR frames)
Frames that already exist are skipped, so the render can be resumed.
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import leo3d

tl_path, out = sys.argv[1], sys.argv[2]
FPS3 = int(sys.argv[3]) if len(sys.argv) > 3 else 15
WID = int(sys.argv[4]) if len(sys.argv) > 4 else 720
SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 12
tl = json.load(open(tl_path)); FPS = tl["fps"]
N = int(tl["dur"] * FPS3)
START = int(sys.argv[6]) if len(sys.argv) > 6 else 0
END = int(sys.argv[7]) if len(sys.argv) > 7 else N
os.makedirs(out, exist_ok=True)

def at(lst, t, default=None):
    v = default
    for a, x in lst:
        if t >= a: v = x
    return v

def mouth_env(t):
    for l in tl["lines"]:
        if l["who"] == "leo" and l["t0"] <= t < l["t1"]:
            e = l["env"]; return e[min(int((t - l["t0"]) * FPS), len(e) - 1)]
    return 0.0

def jump_amt(t):
    for l in tl["lines"]:
        if l["who"] == "leo" and l["emo"] in ("shock", "joy") and 0 <= t - l["t0"] < 0.45:
            return math.sin((t - l["t0"]) / 0.45 * math.pi) * 0.35
    return 0.0

# ---------------------------------------------------------------- scene
leo3d.reset(); leo3d.setup_world((0.28, 0.6, 1.0), 2.6); leo3d.setup_render(WID, WID * 16 // 9, SAMPLES, FPS3)
leo3d.build_beach()
cloud_m = leo3d.mat("cloud", (1, 1, 1), rough=1.0)
for (x, y, z, s) in ((-14, 60, 14, 4), (10, 70, 18, 5), (24, 55, 11, 3.5), (-30, 75, 20, 6)):
    for k, (dx, dz, r) in enumerate(((0, 0, 1), (1.1, 0.3, 0.8), (-1.0, 0.2, 0.75), (0.4, 0.6, 0.7))):
        leo3d.sphere(f"cl{x}{k}", (x + dx * s, y, z + dz * s), (r * s, r * s * 0.6, r * s * 0.7), cloud_m, seg=24)
sun_m = leo3d.mat("sundisc", (1, 0.85, 0.35), emit=3.0)
leo3d.sphere("sundisc", (18, 90, 26), (4, 4, 4), sun_m, seg=32)

leo = leo3d.build_leo((0, 0, 0))
ob = bpy.data.objects
black = ob["eye1"].data.materials[0]
brows = {}
for s in (-1, 1):
    ob[f"eye{s}"].scale = (0.07, 0.03, 0.105)
    ob[f"glint{s}"].location.z = 0.37
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.018, depth=0.15, location=(s * 0.14, -0.37, 0.47), rotation=(0, math.pi / 2, 0))
    b = bpy.context.object; b.data.materials.append(black); b.parent = leo["head"]; brows[s] = b
coco = leo3d.sphere("coconut", (0, -0.16, -0.74), (0.12, 0.12, 0.12), leo3d.mat("coco", (0.35, 0.2, 0.08)), leo["arms"][1], seg=24)
straw = leo3d.cyl("straw", (0.04, -0.16, -0.58), 0.016, 0.22, leo3d.mat("straw", (1, 0.3, 0.5)), rot=(0.3, 0, 0), parent=leo["arms"][1], verts=12)
cam = leo3d.camera((0.5, -3.3, 1.3), (0, 0, 1.6), 26)
ob["mouth"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.03, 0.05, 1)
ob["mouth"].location = (0, -0.385, 0.12)
leo3d.sphere("nose", (0, -0.41, 0.24), (0.045, 0.035, 0.035), leo3d.mat("nose", (0.32, 0.16, 0.08)), leo["head"], seg=16)
head_marker = leo3d.empty("head_top", (0, 0, 0.95), leo["head"])

POSES = {   # (left side-raise, left forward-raise, right side-raise, right forward-raise) in degrees
    "normal": (12, 0, 12, 0), "down": (4, 0, 4, 0), "sad": (4, 5, 4, 5),
    "shock": (150, 0, 150, 0), "joy": (160, 0, 160, 0), "happy": (12, 0, 140, 0),
    "hold": (12, 0, 20, 70), "hold_shock": (60, 0, 20, 70),
}
BROW = {"normal": 0, "down": -20, "sad": -25, "shock": 0, "joy": 0, "happy": 0, "hold": 0}

def pose(t):
    emo = at(tl["emos"]["leo"], t, "normal")
    item = at(tl["props"]["leo"], t, None)
    m = mouth_env(t)
    lsr, lfr, rsr, rfr = POSES.get(emo, POSES["normal"])
    wave = math.sin(t * 9) * 18 if emo in ("joy", "happy") else 0
    if emo == "happy" and m < 0.05: rsr = 25
    leo["arms"][-1].rotation_euler = (math.radians(-lfr), math.radians(lsr + (wave if emo == "joy" else 0)), 0)
    leo["arms"][1].rotation_euler = (math.radians(-rfr), math.radians(-(rsr + wave)), 0)
    if item == "coconut": leo["arms"][1].rotation_euler = (math.radians(-70 - 8 * math.sin(t * 3)), math.radians(-20), 0)
    coco.hide_render = item != "coconut"; straw.hide_render = item != "coconut"
    breath = math.sin(t * 2.4) * 0.012
    leo["body"].location.z = 0.75 + breath + jump_amt(t)
    tilt = {"down": 14, "sad": 18}.get(emo, 0)
    leo["head"].rotation_euler = (math.radians(tilt + m * 6 * math.sin(t * 13)), math.radians(math.sin(t * 1.3) * 4), math.radians(math.sin(t * 0.9) * 6))
    leo["body"].rotation_euler = (0, 0, math.radians(math.sin(t * 0.7) * 5))
    blink = (t % 3.3) < 0.12
    for s in (-1, 1):
        ob[f"eye{s}"].scale.z = 0.012 if blink else (0.13 if emo in ("shock", "hold_shock") else 0.105)
        ob[f"glint{s}"].hide_render = blink
        brows[s].rotation_euler = (0, math.pi / 2, math.radians(BROW.get(emo, 0) * s))
        brows[s].location.z = 0.5 if emo in ("shock", "hold_shock") else 0.47
    mo = ob["mouth"]
    open_ = m if m > 0.06 else (0.5 if emo in ("shock", "hold_shock") else 0.0)
    mo.scale = (0.075 + 0.02 * open_, 0.025, 0.018 + 0.075 * open_)
    if emo in ("joy", "happy") and m < 0.06: mo.scale = (0.11, 0.025, 0.04)
    # camera: slow push-in + gentle drift, closer on emotional beats
    close = 0.6 if emo in ("shock", "hold_shock", "sad") else 0.0
    cam.location = Vector((0.5 + math.sin(t * 0.25) * 0.2, -3.4 + min(t, 38) * 0.008 + close * 0.7, 1.3 + math.sin(t * 0.4) * 0.05))
    d = Vector((0, 0, 1.62)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

sc = bpy.context.scene
anch_path = os.path.join(out, "anchors.json")
anchors = json.load(open(anch_path))["anchors"] if os.path.exists(anch_path) else {}
t_start = time.time()
for i in range(START, END):
    t = i / FPS3
    pose(t)
    bpy.context.view_layer.update()
    p = world_to_camera_view(sc, cam, head_marker.matrix_world.translation)
    anchors[str(i)] = [p.x, 1 - p.y]
    fn = os.path.join(out, f"f_{i:04d}.png")
    if not os.path.exists(fn):
        sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
        done = i - START + 1
        print(f"frame {i}/{N}  avg {(time.time() - t_start) / done:.1f}s", flush=True)
    if i % 10 == 0:
        json.dump({"fps": FPS3, "anchors": anchors}, open(anch_path, "w"))
json.dump({"fps": FPS3, "anchors": anchors}, open(anch_path, "w"))
print("done", out)
