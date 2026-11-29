"""
Stick-figure story Shorts generator (English voices, Kokoro TTS).
Each episode is a file in episodes/.  Usage:  python3 story.py episodes/dog_part2.py
"""
import math, os, random, subprocess, textwrap, wave
import numpy as np
import cairo
import soundfile as sf

import importlib.util, sys
_spec = importlib.util.spec_from_file_location("ep", sys.argv[1]); ep = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ep)
OUT, TITLE, PART, SCRIPT, CAST, BG = ep.OUT, ep.TITLE, ep.PART, ep.SCRIPT, ep.CAST, ep.BG
NEXT = getattr(ep, "NEXT", "FOLLOW FOR PART 2")
END_TITLE = getattr(ep, "END_TITLE", "TO BE CONTINUED...")
ZOOM0 = getattr(ep, "ZOOM0", (1.3, 560, 1250))
W, H, FPS = 1080, 1920, 60
SR = 24000
GROUND = 1560
VOICES = {"narr": ("am_michael", 1.05), **{k: (v["voice"], v.get("speed", 1.05)) for k, v in CAST.items()}}

# ---------------------------------------------------------------- TTS
os.makedirs("cache", exist_ok=True)
from kokoro_onnx import Kokoro
kok = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")

def tts(who, text):
    voice, speed = VOICES[who]
    fn = f"cache/{abs(hash((voice, speed, text))) % 10**12}.wav"
    if not os.path.exists(fn):
        s, sr = kok.create(text, voice=voice, speed=speed, lang="en-us")
        # trim silence
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - 600): idx[-1] + 1200]
        sf.write(fn, s, sr)
    s, _ = sf.read(fn)
    return s

# ---------------------------------------------------------------- timeline
t = 0.6
lines, moves = [], {k: [] for k in CAST}
zooms = [(0, *ZOOM0)]
emos = {k: [(0, v.get("emo", "normal"))] for k, v in CAST.items()}
music_off = None; sting_t = None; end_t = None
scenes = [(0, BG)]; fades = []
for kind, who, text, ex in SCRIPT:
    if "zoom" in ex:
        s_, zx, zy = ex["zoom"]; zooms.append((t, s_, zx, zy))
    if kind in ("say", "narr"):
        text = text.replace("*", "")
        clip = tts(who, ex.get("tts", text).replace("*", ""))
        dur = len(clip) / SR
        if "emo" in ex: emos[who].append((t - 0.15, ex["emo"]))
        lines.append(dict(t0=t, t1=t + dur, who=who, text=text, clip=clip, kind=kind,
                          emo=ex.get("emo", "normal"), sting=bool(ex.get("sting"))))
        if ex.get("sting"): sting_t = t + dur + 0.05
        t += dur + (0.35 if kind == "say" else 0.45)
    elif kind in ("enter", "exit"):
        moves[who].append((t, t + ex["dur"], ex["from"], ex["to"]))
        t += ex["dur"] + 0.15
    elif kind == "scene":
        fades.append(t); scenes.append((t + 0.45, ex["bg"])); t += 0.9
    elif kind == "place":
        pt = fades[-1] + 0.45 if fades and abs(fades[-1] + 0.9 - t) < 1e-6 else t
        moves[who].append((pt, pt, ex["x"], ex["x"]))
        if "emo" in ex: emos[who].append((pt, ex["emo"]))
    elif kind == "emo":
        emos[who].append((t, ex["emo"])); t += ex.get("dur", 0)
    elif kind == "pause":
        if ex.get("music") is False: music_off = t
        t += ex["dur"]
    elif kind == "end":
        end_t = t + 0.5; t = end_t + ex["dur"]
DUR = t
print(f"duration {DUR:.1f}s, {len(lines)} lines")

def lerp(a, b, k): return a + (b - a) * k
def scene_at(tt):
    sc = scenes[0][1]
    for (a, b) in scenes:
        if tt >= a: sc = b
    return sc
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)

def char_x(who, tt):
    base = CAST[who]["x"]
    walking = 0
    for (a, b, x0, x1) in moves[who]:
        if tt >= b: base = x1
        elif tt >= a:
            base = lerp(x0, x1, (tt - a) / (b - a)); walking = 1 if x1 > x0 else -1
    return base, walking

def emo_at(who, tt):
    e = "normal"
    for (a, v) in emos[who]:
        if tt >= a: e = v
    return e

def zoom_at(tt):
    cur = zooms[0][1:]
    for i in range(1, len(zooms)):
        a = zooms[i][0]
        if tt >= a:
            k = ease((tt - a) / 0.8)
            prev = cur
            cur = tuple(lerp(p, q, k) for p, q in zip(prev, zooms[i][1:]))
    return cur

# lip-sync envelopes
for ln in lines:
    hop = SR // FPS
    c = ln["clip"]; n = len(c) // hop + 1
    env = np.array([np.sqrt(np.mean(c[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    ln["env"] = np.clip(env / (env.max() + 1e-9) * 1.3, 0, 1)

def speaking(who, tt):
    for ln in lines:
        if ln["who"] == who and ln["t0"] <= tt < ln["t1"]:
            i = int((tt - ln["t0"]) * FPS)
            return ln["env"][min(i, len(ln["env"]) - 1)]
    return 0.0

# ---------------------------------------------------------------- audio
N = int((DUR + 0.5) * SR)
audio = np.zeros(N)
def add(sig, at, vol=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i < N: audio[i:j] += sig[:j - i] * vol

for ln in lines: add(ln["clip"], ln["t0"], 1.0)

def pluck(f, length=0.6, decay=0.18, vol=0.05):
    tt = np.arange(int(length * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / decay) * vol

# light background music: I-V-vi-IV arpeggio
chords = [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]]
beat = 0.32; k = 0; tm = 0.0
stop = music_off or end_t or DUR
while tm < stop:
    ch = chords[(k // 8) % 4]
    add(pluck(ch[k % 3] * (2 if k % 4 == 3 else 1)), tm, 0.55)
    if k % 8 == 0: add(pluck(ch[0] / 2, 1.2, 0.5, 0.06), tm)
    k += 1; tm += beat

# sound effects
def whoosh(length=0.35):
    nn = int(length * SR); x = np.random.default_rng(1).normal(0, 1, nn)
    x = np.convolve(x, np.ones(30) / 30, "same")
    return x * np.sin(np.linspace(0, np.pi, nn)) * 0.25
for (a, b, *_ ) in [m for mv in moves.values() for m in mv]:
    for st in np.arange(a, b, 0.28):
        add(pluck(90, 0.12, 0.03, 0.25), st)          # footsteps
for z in zooms[1:]: add(whoosh(), z[0])
if sting_t:
    tt_ = np.arange(int(2.5 * SR)) / SR
    for f in (55, 65.4, 77.8):
        add(np.sin(2 * np.pi * f * tt_) * np.exp(-tt_ / 1.0) * 0.18, sting_t)
    add(np.sin(2 * np.pi * 880 * tt_ * (1 + tt_ * 0.02)) * np.exp(-tt_ / 0.8) * 0.03, sting_t)
for ln in lines:
    if ln["kind"] == "say": add(pluck(1200, 0.06, 0.015, 0.12), ln["t0"] - 0.05)  # bubble pop
audio = np.tanh(audio * 1.1) * 0.9
with wave.open(OUT + ".wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((audio * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
INK = (0.08, 0.08, 0.1)
FONT = "Inter Display"

def circle(x, y, r, fill=None, stroke=None, lw=6):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill: ctx.set_source_rgb(*fill); ctx.fill_preserve() if stroke else ctx.fill()
    if stroke: ctx.set_source_rgb(*stroke); ctx.set_line_width(lw); ctx.stroke()

def line(pts, lw=10, col=INK):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_source_rgb(*col); ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def rrect(x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def draw_kitchen(night=False, party=False):
    wall = (0.98, 0.89, 0.66); stripe = (0.95, 0.83, 0.58)
    ctx.set_source_rgb(*wall); ctx.paint()
    ctx.set_source_rgb(*stripe)
    for i in range(0, W + 200, 120): ctx.rectangle(i, 0, 55, GROUND - 40); ctx.fill()
    rrect(600, 520, 360, 330, 16)
    ctx.set_source_rgb(*((0.08, 0.1, 0.3) if night else (0.62, 0.85, 1.0))); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(10); ctx.stroke()
    line([(780, 520), (780, 850)], 8); line([(600, 685), (960, 685)], 8)
    if night:
        circle(880, 600, 38, (0.95, 0.95, 0.85))
        circle(895, 590, 34, (0.08, 0.1, 0.3))
        for sx, sy in ((650, 560), (720, 640), (850, 760), (680, 790), (920, 700)): circle(sx, sy, 4, (1, 1, 0.8))
    else:
        circle(880, 600, 38, (1, 0.93, 0.5))
    circle(250, 560, 70, (1, 1, 1), INK, 8); line([(250, 560), (250, 515)], 7); line([(250, 560), (285, 575)], 7)
    ctx.rectangle(0, GROUND - 40, W, H); ctx.set_source_rgb(0.72, 0.48, 0.3); ctx.fill()
    for i in range(0, W, 180): line([(i, GROUND - 40), (i - 120, H)], 4, (0.6, 0.38, 0.22))
    line([(0, GROUND - 40), (W, GROUND - 40)], 8)
    rrect(80, 1290, 300, 34, 8); ctx.set_source_rgb(0.55, 0.33, 0.2); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(7); ctx.stroke()
    line([(110, 1324), (110, GROUND - 20)], 12); line([(350, 1324), (350, GROUND - 20)], 12)
    ctx.new_path(); ctx.arc(180, 1262, 46, 0, math.pi); ctx.close_path()
    ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
    if not night and not party:
        for dx in (-25, -5, 15): circle(180 + dx, 1255, 9, (0.95, 0.7, 0.2))
    if party:
        # cake on the table
        rrect(130, 1180, 120, 70, 12); ctx.set_source_rgb(1, 0.75, 0.82); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
        for cx_ in (160, 190, 220):
            line([(cx_, 1180), (cx_, 1150)], 6, (0.3, 0.6, 1)); circle(cx_, 1140, 7, (1, 0.75, 0.2))
        # pennant banner
        cols = [(0.95, 0.25, 0.3), (1, 0.8, 0.2), (0.3, 0.7, 0.4), (0.3, 0.55, 0.95)]
        word = "HAPPY BIRTHDAY SAM"
        n = len(word); x0, x1 = 60, 1020
        line([(x0, 890), (x1, 890)], 4)
        for i, ch in enumerate(word):
            if ch == " ": continue
            px = x0 + (i + 0.5) * (x1 - x0) / n
            ctx.new_path(); ctx.move_to(px - 24, 890); ctx.line_to(px + 24, 890); ctx.line_to(px, 960); ctx.close_path()
            ctx.set_source_rgb(*cols[i % 4]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(4); ctx.stroke()
            txt(ch, px, 912, 30, (1, 1, 1), 0)
        for (bx, by, c) in ((90, 720, cols[0]), (160, 770, cols[3]), (980, 730, cols[1]), (1040, 790, cols[2])):
            line([(bx, by + 60), (bx + 10, by + 220)], 3)
            ctx.save(); ctx.translate(bx, by); ctx.scale(0.85, 1); circle(0, 0, 60, c, INK, 6); ctx.restore()

def draw_classroom():
    ctx.set_source_rgb(0.78, 0.9, 0.84); ctx.paint()
    # chalkboard
    rrect(120, 690, 840, 380, 14); ctx.set_source_rgb(0.18, 0.36, 0.28); ctx.fill_preserve()
    ctx.set_source_rgb(0.55, 0.35, 0.2); ctx.set_line_width(22); ctx.stroke()
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(90); ctx.set_source_rgb(0.95, 0.95, 0.9)
    ctx.move_to(200, 810); ctx.show_text("2 + 2 = ?")
    ctx.set_font_size(52); ctx.move_to(200, 900); ctx.show_text("MR. BOLT")
    line([(620, 790), (900, 790)], 5, (0.95, 0.95, 0.9)); line([(620, 850), (850, 850)], 5, (0.95, 0.95, 0.9))
    # clock
    circle(1000, 600, 50, (1, 1, 1), INK, 7); line([(1000, 600), (1000, 568)], 6); line([(1000, 600), (1022, 612)], 6)
    # floor
    ctx.rectangle(0, GROUND - 40, W, H); ctx.set_source_rgb(0.62, 0.66, 0.72); ctx.fill()
    for i in range(-200, W + 200, 140): line([(i, GROUND - 40), (i - 160, H)], 4, (0.52, 0.56, 0.62))
    line([(0, GROUND - 40), (W, GROUND - 40)], 8)
    # desks (students stand behind them)
    for dx in (150, 470):
        rrect(dx, 1330, 220, 30, 8); ctx.set_source_rgb(0.85, 0.6, 0.3); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
        line([(dx + 25, 1360), (dx + 25, GROUND - 20)], 10); line([(dx + 195, 1360), (dx + 195, GROUND - 20)], 10)

def draw_bg(sc):
    if sc == "classroom": draw_classroom()
    else: draw_kitchen(night=sc.endswith("night"), party=sc == "kitchen_party")

def face(x, y, r, facing, emo, mouth, tt, seed, dog=False):
    blink = ((tt + seed * 1.37) % 3.4) < 0.12 and emo != "robot"
    ex = 0.38 * r; fx = facing * 0.18 * r
    for s in (-1, 1):
        cx_, cy_ = x + s * ex + fx, y - 0.08 * r
        if dog and s == 1: continue
        if emo == "robot":
            glow = 0.6 + 0.4 * math.sin(tt * 20)
            ctx.rectangle(cx_ - 16, cy_ - 12, 32, 24); ctx.set_source_rgb(0.2 * glow, 0.9 * glow + 0.1, 1.0); ctx.fill()
            ctx.rectangle(cx_ - 16, cy_ - 12, 32, 24); ctx.set_source_rgb(*INK); ctx.set_line_width(4); ctx.stroke()
        elif blink:
            line([(cx_ - 10, cy_), (cx_ + 10, cy_)], 5)
        elif emo in ("shock", "scared"):
            circle(cx_, cy_, 0.24 * r, (1, 1, 1), INK, 4); circle(cx_ + facing * 3, cy_, 0.09 * r, INK)
            if emo == "scared": line([(cx_ - 16, cy_ - 34 - s * 6 * facing), (cx_ + 16, cy_ - 34 + s * 6 * facing)], 5)
        elif emo in ("serious", "evil"):
            circle(cx_, cy_, 0.11 * r, INK)
            if emo == "evil": circle(cx_, cy_, 0.05 * r, (0.85, 0.1, 0.1))
            line([(cx_ - 18, cy_ - 30 + s * -8 * facing), (cx_ + 18, cy_ - 30 + s * 8 * facing)], 6)
        else:
            circle(cx_, cy_, 0.1 * r, INK)
            if emo == "annoyed": line([(cx_ - 16, cy_ - 22), (cx_ + 16, cy_ - 22)], 6)
            if emo == "confused" and s == 1: line([(cx_ - 14, cy_ - 30), (cx_ + 14, cy_ - 38)], 5)
            if emo in ("sly", "whisper"): line([(cx_ - 16, cy_ - 26), (cx_ + 16, cy_ - 20)], 5)
    if dog: return
    mx, my = x + fx * 1.2, y + 0.38 * r
    if mouth > 0.08:
        if emo == "robot":
            h_ = 6 + mouth * 22
            ctx.rectangle(mx - 26, my - h_ / 2, 52, h_); ctx.set_source_rgb(*INK); ctx.fill()
            return
        ctx.save(); ctx.translate(mx, my); ctx.scale(1, max(0.15, mouth))
        circle(0, 0, 0.26 * r, (0.6, 0.1, 0.15), INK, 4); ctx.restore()
    elif emo in ("shock", "scared"):
        circle(mx, my, 0.12 * r, (0.6, 0.1, 0.15), INK, 4)
    elif emo in ("annoyed", "serious", "confused", "robot", "whisper"):
        line([(mx - 0.2 * r, my), (mx + 0.2 * r, my)], 5)
    else:
        ctx.new_path(); ctx.arc(mx, my - 0.1 * r, 0.22 * r, 0.2 * math.pi, 0.8 * math.pi)
        ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()

def stickman(who, tt):
    cfg = CAST[who]; look = cfg.get("look", {})
    x, walking = char_x(who, tt)
    if x > W + 150 or x < -150: return None
    emo = emo_at(who, tt); mouth = speaking(who, tt)
    facing = walking if walking else cfg.get("facing", 1)
    if emo == "turn_away": facing = -cfg.get("facing", 1); emo = "phone"
    bob = math.sin(tt * 3 + len(who)) * 4
    jump = 0
    for ln in lines:
        if ln["who"] == who and ln["emo"] == "shock" and 0 <= tt - ln["t0"] < 0.35:
            jump = -math.sin((tt - ln["t0"]) / 0.35 * math.pi) * 60
    tall = look.get("tall", 1.0)
    hip_y = GROUND - 180 * tall + jump; neck_y = hip_y - 210 * tall + bob; hr = 72
    head_y = neck_y - hr + 6
    sw = math.sin(tt * 9) * 0.5 if walking else 0
    for s in (-1, 1):
        a = s * 0.18 + sw * s
        line([(x, hip_y), (x + math.sin(a) * 180 * tall, hip_y + math.cos(a) * 180 * tall)], 11)
    if "dress" in look:
        ctx.new_path(); ctx.move_to(x, neck_y + 20); ctx.line_to(x - 75, hip_y + 40); ctx.line_to(x + 75, hip_y + 40); ctx.close_path()
        ctx.set_source_rgb(*look["dress"]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(8); ctx.stroke()
    elif "shirt" in look:
        rrect(x - 50, neck_y + 10, 100, hip_y - neck_y, 18)
        ctx.set_source_rgb(*look["shirt"]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(7); ctx.stroke()
        if "tie" in look:
            ctx.new_path(); ctx.move_to(x - 12, neck_y + 14); ctx.line_to(x + 12, neck_y + 14); ctx.line_to(x + 16, neck_y + 120)
            ctx.line_to(x, neck_y + 140); ctx.line_to(x - 16, neck_y + 120); ctx.close_path()
            ctx.set_source_rgb(*look["tie"]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(4); ctx.stroke()
    else:
        line([(x, neck_y), (x, hip_y)], 11)
    sh_y = neck_y + 35
    if emo == "shock": arms = [(-2.4, 0.3), (2.4, -0.3)]
    elif emo == "joy": arms = [(-2.5 + math.sin(tt * 10) * 0.3, 0), (2.5 - math.sin(tt * 10) * 0.3, 0)]
    elif emo == "scared": arms = [(-1.2, 1.9), (1.2, -1.9)]
    elif emo == "point": arms = [(-0.35, 0), (facing * 1.5, 0)]
    elif emo == "annoyed": arms = [(-0.9, 1.6), (0.9, -1.6)]
    elif emo == "phone": arms = [(-0.35, 0), (facing * 0.6, facing * 2.4)] if True else None
    elif emo == "whisper": arms = [(-0.35, 0), (facing * 0.9, facing * 2.0)]
    elif emo == "robot": arms = [(-1.57, 0), (1.57, 0)] if mouth > 0.08 and (int(tt * 4) % 2) else [(-0.35, 0), (0.35, 0)]
    elif walking: arms = [(-0.3 - sw * 0.6, 0), (0.3 + sw * 0.6, 0)]
    else: arms = [(-0.35, 0), (0.35, 0)]
    hand = None
    for (a, bend) in arms:
        ex_, ey_ = x + math.sin(a) * 95, sh_y + math.cos(a) * 95
        a2 = a + bend; hand = (ex_ + math.sin(a2) * 85, ey_ + math.cos(a2) * 85)
        line([(x, sh_y), (ex_, ey_), hand], 10)
    if emo == "phone":
        ctx.save(); ctx.translate(*hand); ctx.rotate(0.3 * facing)
        rrect(-14, -30, 28, 56, 6); ctx.set_source_rgb(0.15, 0.15, 0.2); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
    hair = look.get("hair")
    if hair and look.get("hair_style") == "long":
        ctx.new_path(); ctx.arc(x, head_y, hr + 16, math.pi * 0.95, math.pi * 2.05)
        ctx.line_to(x + hr + 22, head_y + 95); ctx.line_to(x - hr - 22, head_y + 95); ctx.close_path()
        ctx.set_source_rgb(*hair); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
    if hair and look.get("hair_style") == "ponytail":
        ctx.save(); ctx.translate(x - facing * (hr + 18), head_y - 10 + math.sin(tt * 5) * 4); ctx.rotate(-0.4 * facing)
        ctx.scale(0.55, 1); circle(0, 30, 45, hair, INK, 6); ctx.restore()
    circle(x, head_y, hr, (1, 1, 1), INK, 7)
    if "cap" in look:
        ctx.new_path(); ctx.arc(x, head_y - 10, hr + 2, math.pi, 2 * math.pi); ctx.close_path()
        ctx.set_source_rgb(*look["cap"]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
        rrect(x + (0 if facing > 0 else -110), head_y - 22, 110, 22, 10)
        ctx.set_source_rgb(*look["cap"]); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
    elif hair and look.get("hair_style") in ("long", "ponytail", "short"):
        ctx.new_path(); ctx.arc(x, head_y - 6, hr + 4, math.pi * 1.05, math.pi * 1.95)
        ctx.set_source_rgb(*hair); ctx.set_line_width(26); ctx.stroke()
    elif hair and look.get("hair_style") == "flat":
        rrect(x - hr + 4, head_y - hr - 8, 2 * hr - 8, 34, 10)
        ctx.set_source_rgb(*hair); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    fy = head_y + (8 if "cap" in look else 0)
    face(x, fy, hr, facing, emo, mouth, tt, len(who))
    if look.get("glasses"):
        for s in (-1, 1):
            cx_ = x + s * 0.38 * hr + facing * 0.18 * hr
            ctx.rectangle(cx_ - 22, fy - 0.08 * hr - 17, 44, 34); ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
        line([(x + facing * 0.18 * hr - 0.38 * hr + 22, fy - 0.08 * hr), (x + facing * 0.18 * hr + 0.38 * hr - 22, fy - 0.08 * hr)], 4)
    if look.get("antenna") and emo == "robot":
        line([(x, head_y - hr), (x, head_y - hr - 50)], 6); circle(x, head_y - hr - 58, 12, (1, 0.2, 0.2) if int(tt * 6) % 2 else (0.3, 0.9, 1), INK, 4)
    if emo == "confused" and not mouth:
        txt("?", x + 110, head_y - 90, 90, (0.2, 0.45, 0.95), 6)
    if emo == "whisper" and mouth > 0.08 and int(tt * 3) % 2:
        txt("psst", x + facing * 150, head_y - 100, 40, (0.6, 0.6, 0.65), 0)
    return (x, head_y - hr - (60 if look.get("antenna") else 0))

def dog(who, tt):
    x = char_x(who, tt)[0]; emo = emo_at(who, tt); mouth = speaking(who, tt)
    col = (0.85, 0.6, 0.33); dark = (0.55, 0.35, 0.18)
    by = GROUND - 120
    wag = math.sin(tt * (14 if emo in ("innocent", "normal", "sly") else 3)) * 0.5
    line([(x + 100, by - 10), (x + 100 + math.cos(-0.9 + wag) * 90, by - 10 + math.sin(-0.9 + wag) * 90)], 14, INK)
    line([(x + 100, by - 10), (x + 100 + math.cos(-0.9 + wag) * 90, by - 10 + math.sin(-0.9 + wag) * 90)], 6, col)
    for lx in (-70, -35, 50, 85): line([(x + lx, by), (x + lx, GROUND - 25)], 14)
    ctx.save(); ctx.translate(x, by); ctx.scale(1.25, 0.6); circle(0, 0, 100, col, INK, 9); ctx.restore()
    hx, hy = x - 115, by - 95 + math.sin(tt * 3) * 3
    circle(hx, hy, 66, col, INK, 7)
    ctx.save(); ctx.translate(hx - 62, hy + 22); ctx.scale(1.2, 0.75); circle(0, 0, 36, col, INK, 6); ctx.restore()
    circle(hx - 98, hy + 12, 12, INK)
    jaw = mouth * 26 if mouth > 0.08 else 0
    if jaw:
        ctx.new_path(); ctx.move_to(hx - 95, hy + 38); ctx.line_to(hx - 40, hy + 40 + jaw); ctx.line_to(hx - 25, hy + 40)
        ctx.set_source_rgb(0.6, 0.1, 0.15); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.move_to(hx + 15, hy - 55); ctx.curve_to(hx + 70, hy - 50, hx + 70, hy + 30, hx + 40, hy + 45)
    ctx.curve_to(hx + 20, hy + 10, hx + 5, hy - 20, hx + 15, hy - 55)
    ctx.set_source_rgb(*dark); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
    line([(hx + 30, hy + 55), (hx + 70, hy + 25)], 16, (0.9, 0.15, 0.2)); circle(hx + 45, hy + 60, 10, (1, 0.85, 0.2), INK, 3)
    face(hx - 10, hy - 4, 66, -1, {"innocent": "normal", "whisper": "sly"}.get(emo, emo), 0, tt, 3, dog=True)
    if emo == "innocent" and not mouth:
        txt("♥", hx - 20, hy - 120, 60, (0.95, 0.3, 0.4), 5)
    return (hx - 30, hy - 66)

def txt(s, cx_, cy_, size, rgb=(1, 1, 1), stroke=8, alpha=1.0, anchor="c"):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    x0 = cx_ - tw / 2 - xb if anchor == "c" else cx_ - xb
    ctx.new_path(); ctx.move_to(x0, cy_ - th / 2 - yb); ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(*INK, alpha); ctx.set_line_width(stroke); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*rgb, alpha); ctx.fill()

def wrap_words(words, size, maxw):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    rows, cur = [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if ctx.text_extents(test)[4] > maxw and cur: rows.append(cur); cur = w_
        else: cur = test
    if cur: rows.append(cur)
    return rows

def bubble(ln, tt, anchor):
    words = ln["text"].split()
    k = (tt - ln["t0"]) / max(0.3, (ln["t1"] - ln["t0"]) * 0.85)
    shown = words[:max(1, min(len(words), int(math.ceil(k * len(words)))))]
    size = 62 if len(ln["text"]) < 30 else 56
    full = wrap_words(words, size, 760)
    rows = wrap_words(shown, size, 760)
    ctx.set_font_size(size)
    bw = max(ctx.text_extents(r)[4] for r in full) + 90
    bh = len(full) * size * 1.25 + 60
    pop = ease((tt - ln["t0"] + 0.06) / 0.15)
    shake = 6 if ln["emo"] == "shock" else 0
    ax, ay = anchor
    bx = min(max(ax - bw / 2, 40), W - bw - 40) + random.uniform(-shake, shake)
    by = ay - bh - 110 + random.uniform(-shake, shake)
    by = max(by, 440)
    ctx.save()
    ctx.translate(ax, ay - 60); ctx.scale(pop, pop); ctx.translate(-ax, -(ay - 60))
    evil = ln["emo"] == "evil" or ln["sting"]
    fillc = (0.1, 0.02, 0.04) if evil else (1, 1, 1)
    rrect(bx, by, bw, bh, 40)
    ctx.move_to(min(max(ax - 30, bx + 40), bx + bw - 90), by + bh - 2)
    ctx.line_to(ax, ay - 25); ctx.line_to(min(max(ax + 30, bx + 90), bx + bw - 40), by + bh - 2)
    ctx.set_source_rgb(*fillc); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(8); ctx.stroke()
    rrect(bx + 4, by + 4, bw - 8, bh - 8, 36); ctx.set_source_rgb(*fillc); ctx.fill()
    for i, r in enumerate(rows):
        txt(r, bx + 45, by + 30 + size * 0.62 + i * size * 1.25, size,
            (1, 0.2, 0.2) if evil else INK, 0, anchor="l")
    ctx.restore()

def narr_box(ln, tt):
    a = min(1, (tt - ln["t0"]) / 0.2, (ln["t1"] + 0.4 - tt) / 0.2)
    if a <= 0: return
    rows = wrap_words(ln["text"].split(), 52, 880)
    bh = len(rows) * 66 + 44
    rrect(60, 440, W - 120, bh, 20); ctx.set_source_rgba(1, 0.86, 0.25, a); ctx.fill_preserve()
    ctx.set_source_rgba(*INK, a); ctx.set_line_width(7); ctx.stroke()
    for i, r in enumerate(rows): txt(r, W / 2, 440 + 22 + 40 + i * 66, 52, INK, 0, a)

# ---------------------------------------------------------------- render
ff = subprocess.Popen([
    "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
    "-r", str(FPS), "-i", "-", "-i", OUT + ".wav",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

nframes = int(DUR * FPS)
for fi in range(nframes):
    tt = fi / FPS
    random.seed(fi)
    zs, zx, zy = zoom_at(tt)
    ctx.save()
    ctx.translate(W / 2, 1150); ctx.scale(zs, zs); ctx.translate(-zx, -zy)
    sc = scene_at(tt)
    draw_bg(sc)
    anchors = {}
    for who in sorted(CAST, key=lambda k: CAST[k]["kind"] != "dog"):
        anchors[who] = dog(who, tt) if CAST[who]["kind"] == "dog" else stickman(who, tt)
    if sc.endswith("night"):
        ctx.set_source_rgba(0.05, 0.05, 0.25, 0.35); ctx.paint()
    ctx.restore()
    # vignette for creepy ending
    if sting_t and tt > sting_t - 3.5:
        v = min(1, (tt - (sting_t - 3.5)) / 1.5) * 0.75
        g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1100)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0, 0, v)
        ctx.set_source(g); ctx.paint()
    # speech
    for ln in lines:
        if ln["t0"] - 0.06 <= tt < ln["t1"] + 0.3:
            if ln["kind"] == "narr": narr_box(ln, tt)
            elif anchors.get(ln["who"]):
                ax, ay = anchors[ln["who"]]
                sx = (ax - zx) * zs + W / 2; sy = (ay - zy) * zs + 1150
                bubble(ln, tt, (sx, sy))
    # title header
    g = cairo.LinearGradient(0, 0, 0, 420)
    g.add_color_stop_rgba(0, 0.07, 0.06, 0.12, 0.95); g.add_color_stop_rgba(0.8, 0.07, 0.06, 0.12, 0.9)
    g.add_color_stop_rgba(1, 0.07, 0.06, 0.12, 0)
    ctx.rectangle(0, 0, W, 420); ctx.set_source(g); ctx.fill()
    if PART:
        rrect(W / 2 - 110, 70, 220, 70, 35); ctx.set_source_rgb(0.95, 0.2, 0.25); ctx.fill()
        txt(PART, W / 2, 105, 44, (1, 1, 1), 0)
    for i_, (tl, col_) in enumerate(((TITLE[0], (1, 1, 1)), (TITLE[1], (1, 0.85, 0.2)))):
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(82)
        fs_ = min(82, 82 * 980 / ctx.text_extents(tl)[4])
        txt(tl, W / 2, 220 + i_ * 100, fs_, col_, 12)
    for f0 in fades:
        if f0 <= tt < f0 + 0.9:
            ctx.set_source_rgba(0, 0, 0, math.sin((tt - f0) / 0.9 * math.pi)); ctx.paint()
    # end card
    if end_t and tt > end_t:
        a = ease((tt - end_t) / 0.6)
        ctx.set_source_rgba(0, 0, 0, a * 0.85); ctx.paint()
        txt(END_TITLE, W / 2, 880, 92, (1, 1, 1), 10, a)
        pulse = 1 + 0.05 * math.sin(tt * 6)
        rrect(W / 2 - 330 * pulse, 1000, 660 * pulse, 130, 65); ctx.set_source_rgba(0.95, 0.2, 0.25, a); ctx.fill()
        txt(NEXT, W / 2, 1065, 62 * pulse, (1, 1, 1), 0, a)
    ff.stdin.write(surf.get_data())
    if fi % 600 == 0: print(f"  frame {fi}/{nframes}", flush=True)

ff.stdin.close(); ff.wait()
print("done:", OUT)
