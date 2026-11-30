"""3D cartoon toolkit (Blender bpy, headless, Cycles CPU).
Builds a stylised Leo and a beach scene. Test:  python3 three_d/leo3d.py test.png
"""
import math, sys
import bpy
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, rgb, rough=0.6, emit=0.0, spec=0.2):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def shade_smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def sphere(name, loc, scale, m, parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m); shade_smooth(o)
    if parent: o.parent = parent
    return o

def cyl(name, loc, r, depth, m, rot=(0, 0, 0), parent=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); shade_smooth(o)
    if parent: o.parent = parent
    return o

def torus(name, loc, R, r, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=24)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); shade_smooth(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def build_leo(loc=(0, 0, 0)):
    """Returns dict of controllable parts (empties) for animation."""
    skin = mat("skin", (0.42, 0.22, 0.12)); shirt = mat("shirt", (0.08, 0.55, 0.25))
    shorts = mat("shorts", (0.08, 0.18, 0.55)); shoe = mat("shoe", (0.9, 0.18, 0.1)); white = mat("white", (0.95, 0.95, 0.95))
    cap = mat("cap", (0.9, 0.55, 0.05)); black = mat("eye", (0.01, 0.01, 0.01), rough=0.2, spec=0.6)
    hair = mat("hair", (0.03, 0.02, 0.015))
    root = empty("leo", loc)
    body = empty("body", (0, 0, 0.75), root)
    sphere("torso", (0, 0, 0.32), (0.36, 0.3, 0.42), shirt, body)
    torus("collar", (0, 0, 0.66), 0.2, 0.05, white, parent=body)
    sphere("hips", (0, 0, 0.0), (0.34, 0.28, 0.2), shorts, body)
    for s in (-1, 1):
        cyl(f"leg{s}", (s * 0.15, 0, -0.33), 0.1, 0.5, skin, parent=body)
        sphere(f"shoe{s}", (s * 0.16, -0.06, -0.62), (0.14, 0.22, 0.09), shoe, body)
    arms = {}
    for s in (-1, 1):
        sh = empty(f"shoulder{s}", (s * 0.36, 0, 0.55), body)
        cyl(f"upper{s}", (0, 0, -0.2), 0.085, 0.4, shirt, parent=sh)
        cyl(f"fore{s}", (0, 0, -0.45), 0.075, 0.3, skin, parent=sh)
        sphere(f"hand{s}", (0, 0, -0.62), (0.11, 0.1, 0.12), skin, sh)
        arms[s] = sh
    head = empty("head", (0, 0, 0.82), body)
    sphere("skull", (0, 0, 0.3), (0.42, 0.4, 0.42), skin, head)
    sphere("hair", (0, 0.04, 0.38), (0.425, 0.41, 0.38), hair, head)
    sphere("cap", (0, 0.03, 0.46), (0.445, 0.435, 0.34), cap, head)
    sphere("brim", (0, -0.36, 0.5), (0.34, 0.3, 0.045), cap, head)
    sphere("ear_l", (-0.42, 0, 0.3), (0.07, 0.05, 0.1), skin, head); sphere("ear_r", (0.42, 0, 0.3), (0.07, 0.05, 0.1), skin, head)
    eyes = []
    for s in (-1, 1):
        e = sphere(f"eye{s}", (s * 0.14, -0.36, 0.32), (0.055, 0.03, 0.085), black, head, seg=24)
        sphere(f"glint{s}", (s * 0.14 - 0.02, -0.39, 0.36), (0.018, 0.01, 0.022), white, head, seg=16)
        eyes.append(e)
    mouth = sphere("mouth", (0, -0.38, 0.14), (0.09, 0.03, 0.03), mat("mouth", (0.35, 0.05, 0.05)), head, seg=24)
    return dict(root=root, body=body, head=head, arms=arms, eyes=eyes, mouth=mouth)

def palm(loc, h=4.0, lean=0.4):
    trunk = mat("trunk", (0.45, 0.28, 0.12)); leaf = mat("leaf", (0.06, 0.45, 0.12))
    root = empty("palm", loc)
    n = 10
    for i in range(n):
        k = i / n
        cyl(f"tr{i}", (math.sin(k * 1.2) * lean * h * 0.3, 0, k * h), 0.16 - k * 0.05, h / n * 1.05, trunk, parent=root, verts=16)
    top = (math.sin(1.2) * lean * h * 0.3, 0, h)
    for j in range(7):
        a = j / 7 * 2 * math.pi
        bpy.ops.mesh.primitive_cube_add(location=(top[0] + math.cos(a) * 0.9, top[1] + math.sin(a) * 0.9, top[2] - 0.25))
        o = bpy.context.object; o.scale = (1.0, 0.28, 0.03); o.rotation_euler = (0, 0.35, a); o.data.materials.append(leaf); o.parent = root
    for c in range(3):
        sphere(f"coco{c}", (top[0] + 0.15 * math.cos(c * 2.1), 0.15 * math.sin(c * 2.1), top[2] - 0.2), (0.14, 0.14, 0.14), trunk, root, seg=16)
    return root

def build_beach():
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    sand = bpy.context.object; sand.data.materials.append(mat("sand", (0.85, 0.6, 0.3), rough=0.9))
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 61, 0.01))
    sea = bpy.context.object; sea.data.materials.append(mat("sea", (0.02, 0.45, 0.8), rough=0.15, spec=0.8))
    palm((-2.6, 2.5, 0), 4.5, 0.5); palm((3.2, 4.5, 0), 3.8, -0.6)
    # wrecked boat
    wood = mat("wood", (0.5, 0.28, 0.12))
    bpy.ops.mesh.primitive_cube_add(location=(2.4, 1.2, 0.25), rotation=(0.15, 0.1, 0.5)); b = bpy.context.object
    b.scale = (1.2, 0.45, 0.25); b.data.materials.append(wood)
    bv = b.modifiers.new("bevel", "BEVEL"); bv.width = 0.15; bv.segments = 4

def setup_world(sky=(0.25, 0.55, 0.95), sun_energy=2.6):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*sky, 1); bg.inputs["Strength"].default_value = 0.7
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10), rotation=(math.radians(50), math.radians(10), math.radians(-30)))
    sun = bpy.context.object; sun.data.energy = sun_energy; sun.data.angle = math.radians(8)

def setup_render(w=1080, h=1920, samples=24, fps=30):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.render.resolution_x = w; sc.render.resolution_y = h
    sc.render.fps = fps; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = "ABSOLUTE"; sc.render.line_thickness = 2.2
    fs = sc.view_layers[0].freestyle_settings
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("L")
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("LS")
    ls.linestyle.color = (0.08, 0.05, 0.05)
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1

def camera(loc, target, lens=28):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object
    d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; bpy.context.scene.camera = cam
    return cam

if __name__ == "__main__":
    out = sys.argv[-1] if sys.argv[-1].endswith(".png") else "test3d.png"
    reset(); setup_world(); setup_render(540, 960, 16)
    build_beach(); leo = build_leo((0, 0, 0))
    leo["arms"][1].rotation_euler = (0, math.radians(-150), 0)       # wave
    leo["head"].rotation_euler = (math.radians(-5), 0, math.radians(8))
    camera((0.6, -4.2, 1.2), (0, 0, 1.6), 26)
    bpy.context.scene.render.filepath = out
    import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print("render s", round(time.time() - t0, 1))
