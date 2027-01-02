"""
Cute cartoon story Shorts generator (kids style, English voices via Kokoro TTS).
Usage:  python3 cartoon.py episodes/snowman_part1.py
Episode file defines: OUT, TITLE, PART, NEXT, CAST, SCRIPT, BG (starting scene), ZOOM0 (optional).
Script steps:
  ("narr", "narr", "text with *highlight* words", {})
  ("say", who, "text", {"emo": ..., "tts": "spoken text", "zoom": (s, x, y), "sfx": "magic", "end_sting": True})
  ("scene", None, None, {"bg": "night"})        fade to a new scene
  ("place", who, None, {"x": 300})              teleport a character (x=-999 hides)
  ("enter"/"exit", who, None, {"from": x0, "to": x1, "dur": s})
  ("pause", None, None, {"dur": s, "zoom": (...)})
  ("end", None, None, {"dur": s})
"""
import importlib.util, math, os, random, subprocess, sys, wave
import numpy as np
import cairo
import soundfile as sf

_spec = importlib.util.spec_from_file_location("ep", sys.argv[1])
ep = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ep)
OUT, TITLE, PART, SCRIPT, CAST = ep.OUT, ep.TITLE, ep.PART, ep.SCRIPT, ep.CAST
NEXT = getattr(ep, "NEXT", "FOLLOW FOR PART 2")
END_TITLE = getattr(ep, "END_TITLE", "TO BE CONTINUED...")
ZOOM0 = getattr(ep, "ZOOM0", (1.2, 560, 1250))
LANDSCAPE = getattr(ep, "LANDSCAPE", False)
HUD = getattr(ep, "HUD", False)
LOOKCAM = getattr(ep, "LOOKCAM", False)   # characters look straight at the viewer (POV episodes)
BIGCAP = getattr(ep, "BIGCAP", HUD)   # big centered captions for narration
BG3D = getattr(ep, "BG3D", None)   # dir with 3D frames f_0000.png.. + anchors.json (rendered by three_d/render_seq.py)
W, H = (1920, 1080) if LANDSCAPE else (1080, 1920)
FPS = getattr(ep, "FPS", 60); SR = 24000
CX, CY = (960, 640) if LANDSCAPE else (540, 1150)   # screen point the zoom target maps to
SEG = None
if "--seg" in sys.argv:
    i_ = sys.argv.index("--seg"); SEG = (int(sys.argv[i_ + 1]), int(sys.argv[i_ + 2]))
PNG_TIMES = None
if "--png" in sys.argv:
    PNG_TIMES = [float(v) for v in sys.argv[sys.argv.index("--png") + 1].split(",")]
GROUND = 1560
FONT = "Fredoka Light"
OUTL = (0.2, 0.13, 0.12)
NAVY = (0.12, 0.14, 0.32)
VOICES = {"narr": ("af_heart", 1.0), "rules": ("bm_george", 0.95), **{k: (v["voice"], v.get("speed", 1.05)) for k, v in CAST.items()}}
VOICES.update(getattr(ep, "VOICES", {}))

# ------------------------------------------------------------------ TTS
os.makedirs("cache", exist_ok=True)
from kokoro_onnx import Kokoro
kok = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")

def tts(who, text, lang=None):
    voice, speed = VOICES[who]
    fn = f"cache/{abs(hash((voice, speed, text, lang))) % 10**12}.wav"
    if not os.path.exists(fn):
        lang = lang or ("en-gb" if voice[0] == "b" else "es" if voice[0] == "e" else "en-us")
        vs = voice
        if "+" in voice or ":" in voice:
            vs = sum(float(w_ or 1) * kok.get_voice_style(n_) for n_, _, w_ in (p_.partition(":") for p_ in voice.split("+")))
        s, sr = kok.create(text.replace("*", ""), voice=vs, speed=speed, lang=lang)
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - 600): idx[-1] + 1200]
        sf.write(fn, s, sr)
    return sf.read(fn)[0]

# ------------------------------------------------------------------ timeline
t = getattr(ep, "START_T", 0.5)
lines, moves = [], {k: [] for k in CAST}
props = {k: [] for k in CAST}
emos = {k: [(0, v.get("emo", "normal"))] for k, v in CAST.items()}
zooms = [(0, *ZOOM0)]
scenes = [(0, ep.BG)]; fades = []
sfx = []; end_t = None; hope_t = None; CUTS = set()
timers = []; clocks = []; stamps = []; focus = []; years = []; stats = []; tracks = {}; spins = {}; flashes = []
impacts = []; hp_ev = {}; banners = []; fight_on = [(0, False)]; dusts = []; vign_on = []; povs = [(0, None)]; darks = [(0, False)]; inserts = []
SLOT_ROWS = getattr(ep, "SLOT_ROWS", [])
faces = {}; torches = []; dashes = {}; tags = []; badges = {}; outfits = {}; BADGEPTS = {}   # realistic creatures: facing changes; POV flashlight keyframes
SLOT_N = {r["name"]: len(r["cards"]) for r in SLOT_ROWS}
def spin_params(row):
    t0_, d_, to_, p0_ = spins[row]; n_ = SLOT_N[row]
    pend = to_ + n_ * math.ceil((p0_ + 3 * n_ - to_) / n_)
    return t0_, d_, p0_, pend
def spin_pos(row, tt):
    if row not in spins: return 0.0
    t0_, d_, p0_, pend = spin_params(row)
    if tt <= t0_: return p0_
    if tt >= t0_ + d_: return pend
    k_ = (tt - t0_) / d_
    return p0_ + (pend - p0_) * (1 - (1 - k_) ** 3)
chapters = []; weathers = [(0, getattr(ep, "WEATHER", "normal"))]; musics = [(0, getattr(ep, "MUSIC0", "normal"))]
for kind, who, text, ex in SCRIPT:
    if "zoom" in ex:
        zooms.append((t, *ex["zoom"]))
        if ex.get("cut"): CUTS.add(t)
    if kind in ("say", "narr"):
        clip = tts(who, ex.get("tts", text), ex.get("lang"))
        dur = len(clip) / SR
        if "emo" in ex: emos[who].append((t - 0.15, ex["emo"]))
        if "sfx" in ex: sfx.append((t - 0.4, ex["sfx"]))
        lines.append(dict(t0=t, t1=t + dur, who=who, text=text, clip=clip, kind=kind, emo=ex.get("emo", "normal")))
        if ex.get("end_sting"): hope_t = t + dur + 0.1
        t += dur + (getattr(ep, "GAP_SAY", 0.35) if kind == "say" else getattr(ep, "GAP_NARR", 0.4))
    elif kind == "rule":
        clip = tts("rules", f"Rule number {ex['n']}. " + text.replace("*", ""))
        dur = len(clip) / SR
        sfx.append((t - 0.3, "magic"))
        lines.append(dict(t0=t, t1=t + dur, who="rules", text=text, clip=clip, kind="rule", emo="normal", n=ex["n"]))
        t += dur + 1.6
    elif kind == "spin":
        spins[ex["row"]] = (t + ex.get("delay", 0.0), ex["dur"], ex["to"], ex.get("start", 0.0))
    elif kind == "vignette":
        vign_on.append(t)
    elif kind == "dark":
        darks.append((t, ex.get("a", 0.8) if ex.get("on", True) else False))
    elif kind == "insert":
        inserts.append((t, ex.get("dur", 3.0), text, ex.get("scale", 3.0), ex.get("dy", 0)))
    elif kind == "pov":
        povs.append((t + ex.get("delay", 0.0), text))
    elif kind == "dust":
        dusts.append((t, ex["who"])); sfx.append((t, "punch_big"))
    elif kind == "face":
        faces.setdefault(who, []).append((t, ex["f"]))
    elif kind == "tag":
        tags.append((t, who, text, ex.get("dur", 2.5)))
    elif kind == "outfit":                                 # blocky avatars: swap outfit with a glitch
        outfits.setdefault(who, []).append((t, text))
    elif kind == "badge":                                  # persistent heart counter over a head ("badge", who, "312" or None, {})
        badges.setdefault(who, []).append((t, text))
    elif kind == "torch":
        torches.append((t, ex.get("dur", 0.0), ex.get("x", 540), ex.get("y", 1200), ex.get("r", 320), not ex.get("off", False)))
    elif kind == "impact":
        impacts.append((t, ex["who"], ex.get("text", "POW!"), ex.get("big", False)))
        sfx.append((t, "punch_big" if ex.get("big") else "punch")); t += ex.get("dur", 0.0)
        if ex.get("text") == "spark": sfx.append((t, "clang"))
        if CAST.get(ex["who"], {}).get("look", {}).get("armor"): sfx.append((t, "clang"))
    elif kind == "hp":
        hp_ev.setdefault(ex["who"], []).append((t, ex["to"]))
    elif kind == "banner":
        banners.append((t, text, ex.get("dur", 1.0), ex.get("color", (1, 0.85, 0.2))))
        sfx.append((t, "boom")); t += ex.get("dur", 1.0) if ex.get("wait", True) else 0.0
    elif kind == "fighthud":
        fight_on.append((t, ex.get("on", True)))
    elif kind == "flash":
        flashes.append(t); sfx.append((t, "thunder"))
    elif kind == "spinwait":
        t0_, d_, _, _ = spins[ex["row"]]; t = max(t, t0_ + d_ + ex.get("after", 0.15))
    elif kind == "focus":
        focus.append((t + ex.get("delay", 0.0), ex["who"]))
    elif kind == "sfx":
        sfx.append((t + ex.get("offset", 0), ex["name"])); t += ex.get("dur", 0)
    elif kind == "timer":
        timers.append((t, ex["left"], ex.get("rate", 1.0), ex.get("done", False)))
        if ex.get("jump"): sfx.append((t, "whoosh"))
    elif kind == "clock":
        clocks.append((t, text, ex.get("sub", "")))
    elif kind == "stamp":
        stamps.append((t, text, ex.get("ok")))
        if ex.get("ok") is True: sfx.append((t + 0.1, "magic"))
        if ex.get("ok") is False: sfx.append((t + 0.1, "buzz"))
    elif kind == "choice":
        clip = tts("narr", ex.get("tts", "What would you do? A: " + ex["a"].replace("*", "") + ". Or B: " + ex["b"].replace("*", "") + "?"))
        dur = len(clip) / SR
        lines.append(dict(t0=t, t1=t + dur + ex.get("hold", 2.0), who="narr", text="", clip=clip, kind="choice",
                          emo="normal", a=ex["a"], b=ex["b"]))
        t += dur + ex.get("hold", 2.0) + 0.3
    elif kind == "track":
        tracks.setdefault(ex["name"], []).append((t + ex.get("delay", 0.0), ex.get("dur", 1.0), ex["to"]))
        if ex.get("wait"): t += ex.get("dur", 1.0)
    elif kind == "year":
        years.append((t, text))
    elif kind == "stat":
        stats.append((t, ex.get("dur", 3.0), ex["value"], ex.get("label", ""), ex.get("suffix", "")))
    elif kind == "chapter":
        chapters.append((t, text))
    elif kind == "weather":
        weathers.append((t, ex["mode"]))
    elif kind == "music":
        musics.append((t, ex["mode"]))
    elif kind == "scene":
        fades.append(t); scenes.append((t + 0.45, ex["bg"])); t += 0.9
    elif kind == "place":
        pt = fades[-1] + 0.45 if fades and abs(fades[-1] + 0.9 - t) < 1e-6 else t   # swap at mid-fade
        moves[who].append((pt, pt, ex["x"], ex["x"]))
        if "emo" in ex: emos[who].append((pt, ex["emo"]))
    elif kind in ("enter", "exit"):
        d0 = ex.get("delay", 0.0)
        moves[who].append((t + d0, t + d0 + ex["dur"], ex["from"], ex["to"]))
        if ex.get("dash"): dashes.setdefault(who, []).append((t + d0, t + d0 + ex["dur"]))
        if ex.get("wait", True): t += d0 + ex["dur"] + 0.15
    elif kind == "emo":
        emos[who].append((t, ex["emo"]))
        if "sfx" in ex: sfx.append((t, ex["sfx"]))
        t += ex.get("dur", 0)
    elif kind == "bgswap":
        scenes.append((t, ex["bg"]))
    elif kind == "prop":
        props[who].append((t, ex.get("item")))
    elif kind == "pause":
        t += ex["dur"]
    elif kind == "end":
        end_t = t + 0.4; t = end_t + ex["dur"]
DUR = t
print(f"duration {DUR:.1f}s, {len(lines)} lines")

def lerp(a, b, k): return a + (b - a) * k
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)

def char_x(who, tt):
    base = CAST[who]["x"]; walking = 0
    for (a, b, x0, x1) in moves[who]:
        if tt >= b: base = x1
        elif tt >= a: base = lerp(x0, x1, (tt - a) / (b - a)); walking = 1 if x1 > x0 else -1
    if walking and any(a <= tt < b for (a, b) in dashes.get(who, [])): walking = 0
    return base, walking

def prop_at(who, tt):
    it = None
    for (a, v) in props[who]:
        if tt >= a: it = v
    return it

def wallet(x, y, tt):
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.15)
    rrect(-8, -38, 46, 30, 4); fill_stroke((0.55, 0.85, 0.55), lw=3)
    txt("$", 15, -24, 24, (0.2, 0.5, 0.25))
    rrect(-38, -22, 76, 50, 10); fill_stroke((0.2, 0.62, 0.35), lw=5)
    line([(-38, -4), (38, -4)], 4, (0.12, 0.4, 0.22))
    ctx.restore()

def kite_shape(cx, cy, s, rot, tt, stuck=False):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot + (0 if stuck else math.sin(tt * 3) * 0.08)); ctx.scale(s, s)
    for (pts, c_) in (([(0, -70), (48, 0), (0, 0)], (0.95, 0.3, 0.35)), ([(0, -70), (-48, 0), (0, 0)], (1, 0.82, 0.2)),
                      ([(0, 80), (48, 0), (0, 0)], (0.3, 0.6, 0.95)), ([(0, 80), (-48, 0), (0, 0)], (0.35, 0.75, 0.4))):
        ctx.new_path(); ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2]); ctx.close_path(); col(c_); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -70); ctx.line_to(48, 0); ctx.line_to(0, 80); ctx.line_to(-48, 0); ctx.close_path()
    col(OUTL); ctx.set_line_width(5); ctx.stroke(); line([(0, -70), (0, 80)], 3); line([(-48, 0), (48, 0)], 3)
    ctx.new_path(); ctx.move_to(0, 80)
    for k_ in range(1, 7): ctx.line_to(math.sin(k_ * 1.3 + (0 if stuck else tt * 4)) * 14, 80 + k_ * 22)
    col(OUTL); ctx.set_line_width(3); ctx.stroke()
    for k_ in (2, 4, 6):
        bx_, by_ = math.sin(k_ * 1.3 + (0 if stuck else tt * 4)) * 14, 80 + k_ * 22
        ctx.new_path(); ctx.move_to(bx_ - 12, by_ - 7); ctx.line_to(bx_ + 12, by_ + 7); ctx.line_to(bx_ + 12, by_ - 7); ctx.line_to(bx_ - 12, by_ + 7); ctx.close_path()
        col((0.95, 0.3, 0.35)); ctx.fill()
    ctx.restore()

def draw_bike(mode, tt):
    """A kid's bike with its ground line at y=0 (~460 px wide). mode: done | wrong | parts."""
    red = (0.9, 0.18, 0.22); grey = (0.6, 0.62, 0.68)
    def wheel(cx_, cy_, r_=85, flat=False):
        if flat:
            ellipse(cx_, cy_, r_, r_ * 0.28, None, OUTL, 12); ellipse(cx_, cy_, r_ - 10, (r_ - 10) * 0.28, None, grey, 3); circle(cx_, cy_, 9, grey, OUTL, 3); return
        circle(cx_, cy_, r_, None, OUTL, 13); circle(cx_, cy_, r_ - 10, None, grey, 3)
        for k_ in range(8):
            a_ = k_ * math.pi / 4 + tt * 0.0
            line([(cx_, cy_), (cx_ + math.cos(a_) * (r_ - 10), cy_ + math.sin(a_) * (r_ - 10))], 2.5, grey)
        circle(cx_, cy_, 11, grey, OUTL, 3)
    def tube(a_, b_, lw=16): line([a_, b_], lw + 8, OUTL); line([a_, b_], lw, red)
    if mode == "done":
        rh, fh, bb, st, hd = (-140, -85), (150, -85), (-10, -80), (-60, -230), (110, -215)
        wheel(*rh); wheel(*fh)
        tube(rh, bb); tube(rh, st); tube(bb, st); tube(st, hd); tube(bb, hd); tube(hd, fh)
        line([(hd[0] - 4, hd[1]), (hd[0] - 14, hd[1] - 60)], 12, OUTL); line([(hd[0] - 40, hd[1] - 62), (hd[0] + 20, hd[1] - 58)], 12, OUTL)
        ellipse(hd[0] - 44, hd[1] - 62, 16, 9, (0.2, 0.2, 0.25))
        ellipse(st[0] - 6, st[1] - 16, 46, 14, (0.2, 0.2, 0.25), OUTL, 4)
        circle(bb[0], bb[1], 24, grey, OUTL, 4); line([(bb[0], bb[1]), (bb[0] + 26, bb[1] + 40)], 7, OUTL); rrect(bb[0] + 10, bb[1] + 36, 34, 12, 4); fill_stroke((0.25, 0.25, 0.3), lw=3)
        for s_ in (-1, 1):   # gift bow on the handlebars
            ctx.new_path(); ctx.move_to(hd[0] - 10, hd[1] - 70); ctx.curve_to(hd[0] - 10 + s_ * 30, hd[1] - 110, hd[0] - 10 + s_ * 60, hd[1] - 90, hd[0] - 10 + s_ * 46, hd[1] - 64); ctx.close_path()
            fill_stroke((1, 0.85, 0.2), lw=4)
        circle(hd[0] - 10, hd[1] - 70, 12, (1, 0.75, 0.1), OUTL, 3)
    elif mode == "wrong":
        ctx.save(); ctx.rotate(-0.06)
        wheel(-150, -85)
        rh, bb, st, hd = (-150, -85), (-10, -110), (-40, -250), (120, -150)
        tube(rh, bb); tube(bb, st); tube(st, hd); tube(bb, hd)
        wheel(-30, -345, 80)                                   # front wheel bolted on TOP
        line([(hd[0], hd[1]), (hd[0] + 30, -20)], 12, OUTL)
        ellipse(hd[0] + 40, -24, 50, 15, (0.2, 0.2, 0.25), OUTL, 4)   # seat where the front wheel should be
        line([(st[0], st[1]), (st[0] + 10, st[1] + 70)], 12, OUTL)      # handlebar pointing DOWN
        line([(st[0] - 30, st[1] + 72), (st[0] + 50, st[1] + 68)], 12, OUTL)
        line([(hd[0], hd[1]), (hd[0] + 40, hd[1] - 110)], 7, OUTL); rrect(hd[0] + 26, hd[1] - 124, 34, 12, 4); fill_stroke((0.25, 0.25, 0.3), lw=3)  # pedal sticking up
        ctx.restore()
        for (sx_, sy_) in ((210, -8), (240, -14), (262, -6)):        # three extra screws
            line([(sx_, sy_), (sx_ + 18, sy_ - 4)], 6, grey); circle(sx_, sy_, 6, grey, OUTL, 2)
    else:   # parts all over the floor
        wheel(-210, -18, 80, True); wheel(200, -16, 80, True)
        ctx.save(); ctx.translate(-10, -30); ctx.rotate(0.25)
        tube((-90, 0), (20, -10)); tube((-90, 0), (-50, -110)); tube((20, -10), (-50, -110)); tube((-50, -110), (90, -100)); ctx.restore()
        line([(60, -10), (150, -40)], 12, OUTL); line([(140, -60), (160, -20)], 12, OUTL)
        ellipse(-120, -12, 44, 13, (0.2, 0.2, 0.25), OUTL, 4)
        for (sx_, sy_) in ((-300, -4), (-60, 0), (100, -2), (300, -6), (330, 0), (20, 4)):
            line([(sx_, sy_), (sx_ + 18, sy_ - 4)], 6, grey); circle(sx_, sy_, 6, grey, OUTL, 2)

PALM_SKIN = {"palm": (1.0, 0.84, 0.72), "palmL": (0.62, 0.42, 0.3), "palmO": (1.0, 0.82, 0.7)}
PALM_SLEEVE = {"palm": (1.0, 0.55, 0.72), "palmL": (0.2, 0.7, 0.45), "palmO": (0.25, 0.3, 0.5)}
def draw_palm(item, tt):
    """Open palm with a glowing word ("In this town" job palms). item = "palm:WORD", "palmL:" (Leo, blank),
    "palmL:A|B|C" (words flicker through), "palmL:ANYTHING!" (golden rays). palm = light skin, palmL = Leo, palmO = old man."""
    kd, _, words = item.partition(":")
    sk = PALM_SKIN.get(kd, PALM_SKIN["palm"]); sl = PALM_SLEEVE.get(kd, PALM_SLEEVE["palm"])
    lit = words.strip() != ""; big = words.endswith("!")
    if big:                                                      # golden rays behind the hand
        for k in range(16):
            a_ = k / 16 * 2 * math.pi + tt * 0.6
            ctx.new_path(); ctx.move_to(0, 10); ctx.line_to(math.cos(a_ - 0.09) * 330, 10 + math.sin(a_ - 0.09) * 330)
            ctx.line_to(math.cos(a_ + 0.09) * 330, 10 + math.sin(a_ + 0.09) * 330); ctx.close_path(); col((1, 0.86, 0.3), 0.3); ctx.fill()
    if lit:
        g = cairo.RadialGradient(0, 10, 5, 0, 10, 170); g.add_color_stop_rgba(0, 1, 0.9, 0.45, 0.55 + 0.15 * math.sin(tt * 6)); g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
        ctx.new_path(); ctx.arc(0, 10, 170, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    rrect(-52, 96, 104, 74, 12); fill_stroke(sl, lw=4)                                   # sleeve
    rrect(-38, 64, 76, 44, 14); fill_stroke(sk, lw=4)                                    # wrist
    for (fx_, L_) in ((-39, 64), (-13, 78), (13, 74), (39, 58)):                         # fingers
        rrect(fx_ - 12, -38 - L_, 24, L_ + 30, 12); fill_stroke(sk, lw=4)
        line([(fx_ - 7, -30 - L_ * 0.55), (fx_ + 7, -30 - L_ * 0.55)], 2, tuple(v * 0.78 for v in sk))
    ctx.save(); ctx.translate(-50, 34); ctx.rotate(-0.85); rrect(-12, -74, 24, 84, 12); fill_stroke(sk, lw=4); ctx.restore()   # thumb
    rrect(-56, -50, 112, 132, 42); fill_stroke(sk, lw=4)                                 # palm
    dk = tuple(v * 0.8 for v in sk)
    ctx.new_path(); ctx.move_to(-44, -14); ctx.curve_to(-10, -4, 20, -10, 46, -26); col(dk); ctx.set_line_width(2.5); ctx.stroke()
    ctx.new_path(); ctx.move_to(-46, 4); ctx.curve_to(-14, 16, 6, 30, 10, 66); col(dk); ctx.set_line_width(2.5); ctx.stroke()
    if lit:
        opts = words.split("|"); w_ = opts[int(tt * 6) % len(opts)] if len(opts) > 1 else words
        size = min(34, 34 * 98 / max(1, text_w(w_, 34)))
        txt(w_, 0, 22, size, (1, 0.9, 0.35), 6, (0.45, 0.22, 0.05))
        for k in range(6):                                                               # sparkles
            a_ = k / 6 * 2 * math.pi + tt * 1.5; r_ = 95 + 15 * math.sin(tt * 4 + k)
            sx_, sy_, ss_ = math.cos(a_) * r_, 10 + math.sin(a_) * r_ * 1.1, 5 + 3 * abs(math.sin(tt * 5 + k))
            ctx.new_path(); ctx.move_to(sx_, sy_ - ss_ * 2); ctx.line_to(sx_ + ss_ * 0.5, sy_); ctx.line_to(sx_, sy_ + ss_ * 2); ctx.line_to(sx_ - ss_ * 0.5, sy_); ctx.close_path()
            col((1, 0.95, 0.6), 0.9); ctx.fill()
    else:                                                                                # blank: a faint shimmer that dies out
        a_ = 0.35 * (0.5 + 0.5 * math.sin(tt * 3))
        g = cairo.RadialGradient(0, 15, 2, 0, 15, 60); g.add_color_stop_rgba(0, 1, 1, 1, a_); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.new_path(); ctx.arc(0, 15, 60, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

INS_T0 = [0.0]      # start time of the insert being drawn (props can animate from it)

def draw_sms(item, tt):
    """Phone screen with one text message: 'sms:line 1|line 2|...'; sender = ep.SMS_FROM. Typing dots first, then the bubble."""
    body_ = item[4:]; who_ = getattr(ep, "SMS_FROM", "UNKNOWN")
    if body_.startswith("@") and ";" in body_: who_, body_ = body_[1:].split(";", 1)            # "sms:@NAME;line|line" = another sender
    lines_ = body_.split("|"); lt = tt - INS_T0[0]
    rrect(-160, -300, 320, 600, 44); col((0.08, 0.08, 0.1)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(6); ctx.stroke()
    rrect(-146, -284, 292, 568, 34); col((0.95, 0.96, 0.98)); ctx.fill()
    rrect(-40, -276, 80, 18, 9); col((0.08, 0.08, 0.1)); ctx.fill()                                  # notch
    ctx.rectangle(-146, -250, 292, 92); col((0.9, 0.91, 0.94)); ctx.fill()
    circle(-100, -204, 30, (0.85, 0.25, 0.3)); txt(who_.replace("MR. ", "")[:1], -100, -204, 34, (1, 1, 1))
    gl_ = (int(tt * 7) % 9 == 0)                                                                   # glitch flicker on the name
    for dx_, c_ in (((-3, (1, 0.2, 0.3)), (3, (0.2, 0.8, 1))) if gl_ else ()): txt(who_, -56 + dx_, -214, 30, c_, anchor="l", alpha=0.7)
    txt(who_, -56, -214, 30, (0.1, 0.1, 0.14), anchor="l")
    txt("now", -56, -180, 22, (0.5, 0.5, 0.56), anchor="l")
    if lt < 0.55:                                                                                  # typing...
        rrect(-126, -130, 110, 60, 30); col((0.86, 0.87, 0.9)); ctx.fill()
        for i_ in range(3): circle(-98 + i_ * 27, -100, 8, (0.45, 0.45, 0.5), a=0.4 + 0.6 * (int(lt * 8 + i_) % 3 == 0))
        return
    fs_ = 27; w_ = max(text_w(l_, fs_) for l_ in lines_) + 44; h_ = len(lines_) * 38 + 30
    k_ = max(0.05, min(1.0, (lt - 0.55) / 0.15))
    ctx.save(); ctx.translate(-126, -130); ctx.scale(k_, k_)
    rrect(0, 0, w_, h_, 26); col((0.86, 0.87, 0.9)); ctx.fill()
    for i_, l_ in enumerate(lines_):
        hot = l_.isupper() and len(l_) > 3
        txt(l_, 22, 34 + i_ * 38, fs_, (0.85, 0.15, 0.2) if hot else (0.08, 0.08, 0.1), anchor="l")
    ctx.restore()
    txt("Delivered", 120, -130 + h_ + 26, 20, (0.55, 0.55, 0.6), anchor="r")

def draw_clockd(item, tt):
    """Digital wall clock 'clockd:10:15' (colon blinks)."""
    t_ = item[7:]
    rrect(-200, -95, 400, 190, 26); col((0.12, 0.12, 0.14)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(6); ctx.stroke()
    rrect(-176, -72, 352, 144, 16); col((0.03, 0.03, 0.04)); ctx.fill()
    shown = t_ if int(tt * 2) % 2 == 0 else t_.replace(":", " ")
    for a_, sz_ in ((0.25, 104), (1.0, 96)): txt(shown, 0, 4, sz_, (1, 0.2, 0.2), alpha=a_)
    txt("AM", 150, 52, 22, (1, 0.35, 0.3))

def draw_prop(item, x, y, tt):
    if item == "wallet": wallet(x, y, tt); return
    ctx.save(); ctx.translate(x, y)
    if item.startswith("palm"): draw_palm(item, tt)
    elif item.startswith("sms:"): draw_sms(item, tt)
    elif item.startswith("clockd:"): draw_clockd(item, tt)
    elif item == "photo096": photo096(tt)
    elif item in ("spider", "spider_thread"):                                    # rubber / real spider; the real one hangs on a thread
        if item == "spider_thread":
            dy_ = track_at("spider", tt, -520.0); ctx.translate(0, dy_ + math.sin(tt * 2.5) * 6)
            line([(0, -1600), (0, -16)], 2, (0.85, 0.85, 0.9), 0.9)
        for sd_ in (-1, 1):
            for k_ in range(4):
                a_ = -0.9 + k_ * 0.55 + (math.sin(tt * 9 + k_) * 0.08 if item == "spider_thread" else 0)
                kx_, ky_ = sd_ * (22 + 26 * math.cos(a_)), -14 + 26 * math.sin(a_)
                line([(sd_ * 8, 0), (kx_, ky_ - 16), (kx_ + sd_ * 14, ky_ + 14)], 6, (0.08, 0.07, 0.08))
        ellipse(0, 6, 22, 20, (0.1, 0.09, 0.1), OUTL, 3); ellipse(0, -16, 14, 12, (0.14, 0.12, 0.13), OUTL, 3)
        ellipse(-6, 0, 6, 4, (1, 1, 1), a=0.35)
        for ex_ in (-5, 5): circle(ex_, -18, 3.2, (0.95, 0.25, 0.2) if item == "spider_thread" else (1, 1, 1))
    elif item.startswith("cake:"):                                      # sheet cake with frosting text (Room 204 goodbye)
        msg_ = item.split(":", 1)[1]
        ellipse(0, 6, 150, 16, (1, 1, 1), OUTL, 4)
        rrect(-130, -100, 260, 104, 16); fill_stroke((0.55, 0.35, 0.22), lw=5)
        rrect(-134, -112, 268, 44, 18); fill_stroke((1, 0.96, 0.9), lw=5)
        for k_ in range(9): circle(-120 + k_ * 30, -70, 11, (1, 0.96, 0.9))
        for cx_ in (-60, 0, 60):
            ctx.rectangle(cx_ - 5, -146, 10, 34); fill_stroke((0.4, 0.7, 1), lw=2)
            ellipse(cx_, -156, 7, 12 * (1 + 0.2 * math.sin(tt * 20 + cx_)), (1, 0.75, 0.2))
        words_ = msg_.split(" "); half_ = (len(words_) + 1) // 2
        rows_ = [" ".join(words_[:half_]), " ".join(words_[half_:])] if len(msg_) > 14 else [msg_]
        for r_, t_ in enumerate(rows_):
            txt(t_, 0, -40 + r_ * 30 - (15 if len(rows_) > 1 else 0), 24 if len(rows_) > 1 else 28, (0.95, 0.35, 0.55), 3, (1, 1, 1))
    elif item.startswith("bigcard:"):                                   # big thank-you card: "bigcard:line|line|..."
        rows_ = item.split(":", 1)[1].split("|")
        ctx.save(); ctx.rotate(-0.02)
        hh_ = 110 + 92 * len(rows_)
        rrect(-460, -hh_, 920, hh_, 26); fill_stroke((1, 0.97, 0.88), lw=8)
        rrect(-436, -hh_ + 24, 872, hh_ - 48, 18); col((0.95, 0.45, 0.55)); ctx.set_line_width(5); ctx.set_dash([18, 12]); ctx.stroke(); ctx.set_dash([])
        for r_, t_ in enumerate(rows_):
            big_ = r_ == 0
            c_ = (0.9, 0.25, 0.35) if big_ else (0.2, 0.45, 0.85) if r_ < len(rows_) - 1 else (0.3, 0.55, 0.3)
            txt(t_, 0, -hh_ + 100 + r_ * 92, 66 if big_ else 56, c_)
        for hx_, hy_ in ((-400, -hh_ + 60), (400, -60)):
            ctx.new_path(); ctx.move_to(hx_, hy_ + 14); ctx.curve_to(hx_ - 26, hy_ - 4, hx_ - 16, hy_ - 26, hx_, hy_ - 12)
            ctx.curve_to(hx_ + 16, hy_ - 26, hx_ + 26, hy_ - 4, hx_, hy_ + 14); col((0.95, 0.3, 0.4)); ctx.fill()
        ctx.restore()
    elif item == "cake":
        ellipse(0, 10, 70, 14, (1, 1, 1), OUTL, 4)
        rrect(-55, -50, 110, 58, 14); fill_stroke((1, 0.75, 0.82), lw=5)
        rrect(-40, -90, 80, 44, 12); fill_stroke((1, 0.92, 0.95), lw=5)
        for cx_ in (-20, 0, 20):
            ctx.rectangle(cx_ - 4, -118, 8, 28); fill_stroke((0.4, 0.7, 1), lw=2)
            f = 1 + 0.2 * math.sin(tt * 20 + cx_)
            ellipse(cx_, -128, 6, 11 * f, (1, 0.75, 0.2))
        for cx_ in (-35, -10, 15, 40): circle(cx_, -30, 6, (0.95, 0.3, 0.4))
    elif item == "gift":
        rrect(-48, -70, 96, 82, 8); fill_stroke((0.9, 0.2, 0.3), lw=5)
        ctx.rectangle(-9, -70, 18, 82); col((1, 0.85, 0.25)); ctx.fill()
        ctx.rectangle(-48, -36, 96, 14); col((1, 0.85, 0.25)); ctx.fill()
        ellipse(-18, -80, 20, 12, (1, 0.85, 0.25), OUTL, 4); ellipse(18, -80, 20, 12, (1, 0.85, 0.25), OUTL, 4)
    elif item in ("cookie", "half_cookie"):
        if item == "cookie": ctx.new_path(); ctx.arc(0, -20, 34, 0, 2 * math.pi)
        else: ctx.new_path(); ctx.arc(0, -20, 34, math.pi * 0.5, math.pi * 1.5); ctx.close_path()
        fill_stroke((0.85, 0.6, 0.3), (0.5, 0.3, 0.15), 4)
        for (dx, dy) in ((-12, -30), (-18, -8), (8, -15), (14, -32)):
            if item == "cookie" or dx < 0: circle(dx, dy, 5, (0.35, 0.2, 0.1))
    elif item == "cookie_box":
        rrect(-60, -60, 120, 72, 12); fill_stroke((0.3, 0.55, 0.95), lw=5)
        rrect(-66, -72, 132, 22, 8); fill_stroke((0.25, 0.45, 0.85), lw=5)
        for dx in (-34, 0, 34): circle(dx, -86, 18, (0.85, 0.6, 0.3), (0.5, 0.3, 0.15), 3)
        txt("COOKIES", 0, -24, 24, (1, 1, 1))
    elif item in ("globe", "globe_gold", "globe_dark"):
        if item == "globe_gold": circle(0, -40, 85 + 6 * math.sin(tt * 4), (1, 0.85, 0.3), a=0.35)
        rrect(-38, 0, 76, 28, 8); fill_stroke((0.5, 0.3, 0.15), lw=4)
        inside = {"globe": (0.75, 0.88, 1.0), "globe_gold": (1, 0.88, 0.45), "globe_dark": (0.22, 0.22, 0.32)}[item]
        circle(0, -42, 46, inside)
        ctx.save(); ctx.new_path(); ctx.arc(0, -42, 46, 0, 2 * math.pi); ctx.clip()
        ellipse(0, -8, 60, 18, (1, 1, 1))
        for hx_, hh in ((-22, 22), (0, 30), (20, 18)):
            ctx.rectangle(hx_ - 8, -12 - hh, 16, hh); col((0.9, 0.45, 0.35)); ctx.fill()
            ctx.new_path(); ctx.move_to(hx_ - 11, -12 - hh); ctx.line_to(hx_, -24 - hh); ctx.line_to(hx_ + 11, -12 - hh); ctx.close_path(); col((1, 1, 1)); ctx.fill()
        if item != "globe_dark":
            for i_ in range(9):
                a_ = tt * 1.5 + i_ * 0.7
                circle(math.cos(a_ * 1.3) * 30, -50 + math.sin(a_) * 25, 3, (1, 1, 1))
        ctx.restore()
        circle(0, -42, 46, None, (0.6, 0.75, 0.95), 4)
        arc_line(-14, -58, 22, math.pi * 1.1, math.pi * 1.5, 5, (1, 1, 1))
    elif item in ("sandwich_purple", "sandwich_bite"):
        ctx.save(); ctx.rotate(-0.15)
        for dy, c_ in ((-12, (0.95, 0.85, 0.6)), (-26, (0.6, 0.35, 0.8)), (-40, (0.95, 0.85, 0.6))):
            rrect(-42, dy - 10, 84, 18, 8); fill_stroke(c_, lw=4)
        if item == "sandwich_bite":
            for (cx_, cy_) in ((40, -40), (44, -24), (40, -10)): circle(cx_, cy_, 9, (0.6, 0.35, 0.8), OUTL, 2)
        ctx.restore()
    elif item in ("test", "test_aplus"):
        ctx.save(); ctx.rotate(-0.15)
        rrect(-36, -86, 72, 92, 4); fill_stroke((1, 1, 0.97), lw=4)
        for k_ in range(4): line([(-26, -70 + k_ * 16), (20, -70 + k_ * 16)], 3, (0.55, 0.6, 0.7))
        if item == "test_aplus":
            txt("A+", 10, -60, 34, (0.9, 0.1, 0.15)); circle(10, -60, 26, None, (0.9, 0.1, 0.15), 3)
        ctx.restore()
    elif item == "phone":
        ring_ = math.sin(tt * 40) * 0.15
        ctx.save(); ctx.rotate(ring_)
        rrect(-20, -70, 40, 70, 8); fill_stroke((0.15, 0.15, 0.2), lw=4); rrect(-15, -63, 30, 50, 4); col((0.5, 0.85, 1)); ctx.fill()
        for r_ in (30, 45): arc_line(0, -35, r_, -0.6, 0.6, 4, (1, 0.8, 0.2)); arc_line(0, -35, r_, math.pi - 0.6, math.pi + 0.6, 4, (1, 0.8, 0.2))
        ctx.restore()
    elif item in ("cone", "cone_double"):
        ctx.new_path(); ctx.move_to(-22, -40); ctx.line_to(22, -40); ctx.line_to(0, 20); ctx.close_path(); fill_stroke((0.9, 0.65, 0.35), lw=4)
        line([(-12, -30), (6, 0)], 2, (0.7, 0.45, 0.2)); line([(12, -30), (-6, 0)], 2, (0.7, 0.45, 0.2))
        circle(0, -58, 26, (1, 0.6, 0.7), OUTL, 4)
        if item == "cone_double": circle(0, -96, 24, (0.55, 0.35, 0.2), OUTL, 4); circle(6, -122, 7, (0.9, 0.1, 0.2), OUTL, 3)
    elif item == "cone_empty":
        ctx.new_path(); ctx.move_to(-22, -40); ctx.line_to(22, -40); ctx.line_to(0, 20); ctx.close_path(); fill_stroke((0.9, 0.65, 0.35), lw=4)
    elif item == "splat":
        ctx.new_path()
        for i_ in range(12):
            a_ = i_ / 12 * 2 * math.pi; r_ = 40 if i_ % 2 else 28
            ctx.line_to(math.cos(a_) * r_ * 1.4, math.sin(a_) * r_ * 0.45)
        ctx.close_path(); fill_stroke((1, 0.6, 0.7), lw=4)
    elif item == "hamster":
        bob = math.sin(tt * 14) * 2
        ctx.new_path(); ctx.save(); ctx.translate(0, -30 + bob); ctx.scale(46, 32); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); t_fill((0.93, 0.66, 0.36), 4)
        ctx.new_path(); ctx.save(); ctx.translate(-6, -22 + bob); ctx.scale(26, 16); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((1, 0.95, 0.85)); ctx.fill()
        for dx in (-26, -6): circle(dx, -60 + bob, 11, (0.93, 0.66, 0.36), TO, 3.5); circle(dx, -60 + bob, 5, (1, 0.6, 0.65))
        circle(-30, -38 + bob, 4.5, TO); circle(-44, -30 + bob, 4, (1, 0.5, 0.55))
        for dx in (-30, 18): line([(dx, -4), (dx, 2)], 5, (1, 0.7, 0.7))
        line([(-44, -28 + bob), (-62, -32 + bob)], 1.5, TO); line([(-44, -26 + bob), (-62, -22 + bob)], 1.5, TO)
    elif item == "pencil":
        ctx.save(); ctx.rotate(-0.6)
        ctx.new_path(); ctx.rectangle(-8, -95, 16, 70); t_fill((1, 0.8, 0.2), 3.5)
        ctx.new_path(); ctx.rectangle(-8, -110, 16, 15); t_fill((1, 0.6, 0.7), 3.5)
        ctx.new_path(); ctx.move_to(-8, -25); ctx.line_to(8, -25); ctx.line_to(0, -5); ctx.close_path(); t_fill((0.95, 0.85, 0.65), 3.5)
        ctx.restore()
    elif item == "poster_volcano":
        ctx.new_path(); ctx.rectangle(-130, -200, 260, 190); t_fill((1, 1, 0.97), 5)
        ctx.new_path(); ctx.move_to(-95, -35); ctx.line_to(-25, -150); ctx.line_to(25, -150); ctx.line_to(95, -35); ctx.close_path(); t_fill((0.55, 0.38, 0.25), 4)
        for dx, h_ in ((-14, 30), (0, 45), (14, 28)):
            ctx.new_path(); ctx.move_to(dx - 10, -150); ctx.line_to(dx, -150 - h_); ctx.line_to(dx + 10, -150); ctx.close_path(); t_fill((0.95, 0.35, 0.15), 3)
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(26)
        w_ = ctx.text_extents("VOLCANOES")[4]; ctx.move_to(-w_ / 2, -15); ctx.text_path("VOLCANOES"); col(TO); ctx.fill()
    elif item == "note":
        ctx.save(); ctx.rotate(-0.12)
        rrect(-30, -52, 60, 46, 4); fill_stroke((1, 1, 0.97), OUTL, 4)
        line([(-30, -29), (30, -29)], 2, (0.75, 0.75, 0.75))
        hx_, hy_ = 0, -36
        ctx.new_path(); ctx.move_to(hx_, hy_ + 8); ctx.curve_to(hx_ - 14, hy_ - 2, hx_ - 8, hy_ - 14, hx_, hy_ - 6)
        ctx.curve_to(hx_ + 8, hy_ - 14, hx_ + 14, hy_ - 2, hx_, hy_ + 8); col((0.9, 0.2, 0.3)); ctx.fill()
        ctx.restore()
    elif item == "book":
        ctx.save(); ctx.rotate(-0.1)
        rrect(-46, -70, 92, 64, 6); fill_stroke((0.55, 0.2, 0.2), lw=4)
        rrect(-40, -66, 80, 56, 4); fill_stroke((0.98, 0.95, 0.85), lw=3)
        line([(0, -66), (0, -10)], 3)
        for k_ in range(3): line([(-32, -54 + k_ * 12), (-8, -54 + k_ * 12)], 2, (0.6, 0.6, 0.6)); line([(8, -54 + k_ * 12), (32, -54 + k_ * 12)], 2, (0.6, 0.6, 0.6))
        ctx.restore()
    elif item == "newspaper":
        ctx.save(); ctx.rotate(-0.12)
        rrect(-50, -100, 100, 92, 3); fill_stroke((0.94, 0.92, 0.85), lw=4)
        txt("NEWS", 0, -84, 22, NAVY)
        line([(-40, -70), (40, -70)], 3)
        for k_ in range(4): line([(-40, -58 + k_ * 12), (-4, -58 + k_ * 12)], 2, (0.55, 0.55, 0.55))
        rrect(4, -62, 36, 34, 2); col((0.7, 0.7, 0.72)); ctx.fill()
        ctx.restore()
    elif item == "phonograph":
        rrect(-90, -70, 180, 70, 8); fill_stroke((0.55, 0.32, 0.18), lw=5)
        rrect(-70, -120, 120, 46, 20); fill_stroke((0.75, 0.6, 0.35), lw=4)
        for k_ in range(5): line([(-58 + k_ * 22, -116), (-58 + k_ * 22, -78)], 2, (0.55, 0.42, 0.25))
        line([(60, -100), (95, -130)], 8)
        ctx.new_path(); ctx.move_to(90, -125); ctx.line_to(190, -260); ctx.curve_to(230, -230, 250, -170, 245, -140); ctx.line_to(100, -118); ctx.close_path()
        fill_stroke((0.85, 0.7, 0.3), lw=5)
        circle(-80, -95, 10, (0.4, 0.4, 0.45), OUTL, 3); line([(-80, -95), (-110, -115)], 5)
    elif item in ("bulb_off", "bulb_on", "bulb_pop"):
        on = item == "bulb_on"
        if on:
            fl = 1 + 0.04 * math.sin(tt * 30)
            g = cairo.RadialGradient(0, -60, 5, 0, -60, 260 * fl)
            g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.85); g.add_color_stop_rgba(0.35, 1, 0.85, 0.35, 0.35); g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
            ctx.set_source(g); ctx.arc(0, -60, 260 * fl, 0, 2 * math.pi); ctx.fill()
        ctx.new_path(); ctx.arc(0, -66, 36, math.pi * 0.75, math.pi * 2.25); ctx.line_to(14, -20); ctx.line_to(-14, -20); ctx.close_path()
        fill_stroke((1, 0.97, 0.75) if on else (0.85, 0.9, 0.95) if item == "bulb_off" else (0.6, 0.62, 0.65), lw=4)
        ctx.new_path(); ctx.move_to(-8, -24); ctx.line_to(-8, -60); ctx.curve_to(-8, -78, 8, -78, 8, -60); ctx.line_to(8, -24)
        col((1, 0.6, 0.1) if on else (0.35, 0.3, 0.3)); ctx.set_line_width(3); ctx.stroke()
        for k_ in range(3): rrect(-16, -22 + k_ * 9, 32, 9, 3); fill_stroke((0.7, 0.7, 0.72), lw=2)
        if item == "bulb_pop":
            for a_ in range(5): circle(math.cos(a_ * 1.3 + tt) * 30, -110 - a_ * 8 - (tt * 30) % 20, 8 + a_ * 2, (0.6, 0.6, 0.62), a=0.5)
    elif item in ("lemon_stand", "lemon_stand_sold"):
        ctx.save(); ctx.translate(0, -70)
        for px in (-185, 185): line([(px, -170), (px, -540)], 12, (0.55, 0.35, 0.2))
        ctx.new_path(); ctx.move_to(-215, -560); ctx.line_to(215, -560); ctx.line_to(215, -500)
        for k_ in range(8): ctx.arc(215 - 26.9 - k_ * 53.75, -500, 26.9, 0, math.pi)
        ctx.close_path(); col((1, 1, 1)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(5); ctx.stroke()
        ctx.save(); ctx.new_path(); ctx.rectangle(-215, -560, 430, 90); ctx.clip()
        for k_ in range(8):
            if k_ % 2 == 0:
                ctx.new_path(); ctx.rectangle(-215 + k_ * 53.75, -560, 53.75, 60); ctx.arc(-215 + k_ * 53.75 + 26.9, -500, 26.9, 0, math.pi); col((1, 0.82, 0.2)); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.move_to(-215, -560); ctx.line_to(215, -560); col(OUTL); ctx.set_line_width(5); ctx.stroke()
        ctx.restore()
        rrect(-180, -235, 360, 235, 8); fill_stroke((0.95, 0.8, 0.5), lw=6)
        for k_ in range(1, 4): line([(-180, -235 + k_ * 58), (180, -235 + k_ * 58)], 3, (0.8, 0.62, 0.35))
        rrect(-205, -262, 410, 32, 8); fill_stroke((0.75, 0.5, 0.28), lw=5)
        rrect(-135, -200, 270, 110, 12); fill_stroke((1, 1, 0.96), lw=5)
        txt("LEMONADE", 0, -168, 44, (1, 0.72, 0.1), 6, OUTL); txt("50¢", 0, -118, 38, (0.85, 0.25, 0.2))
        ctx.new_path(); ctx.move_to(100, -262); ctx.line_to(96, -340); ctx.curve_to(110, -352, 150, -352, 164, -340); ctx.line_to(160, -262); ctx.close_path()
        fill_stroke((0.85, 0.95, 1.0), lw=4)
        ctx.new_path(); ctx.rectangle(101, -320, 57, 56); col((1, 0.9, 0.3), 0.9); ctx.fill()
        circle(130, -298, 12, (1, 0.95, 0.5), (0.9, 0.75, 0.1), 3)
        for k_, cx_ in enumerate((-150, -110)):
            rrect(cx_, -300, 30, 38, 5); fill_stroke((0.9, 0.97, 1.0), lw=3)
        if item == "lemon_stand_sold":
            ctx.save(); ctx.translate(0, -150); ctx.rotate(-0.12)
            rrect(-170, -40, 340, 80, 12); fill_stroke((0.9, 0.2, 0.25), (1, 1, 1), 6)
            txt("SOLD OUT!", 0, 0, 52, (1, 1, 1)); ctx.restore()
    elif item in ("sandwich", "sandwich_half"):
        ctx.save(); ctx.rotate(-0.15)
        wd = 84 if item == "sandwich" else 46; x0 = -wd / 2
        rrect(x0, -40, wd, 16, 6); fill_stroke((0.95, 0.82, 0.55), lw=4)
        ctx.new_path(); ctx.move_to(x0 - 4, -26)
        for k_ in range(6): ctx.line_to(x0 + k_ * wd / 5, -20 + (5 if k_ % 2 else -3))
        col((0.35, 0.75, 0.3)); ctx.set_line_width(6); ctx.stroke()
        rrect(x0 + 2, -26, wd - 4, 8, 3); col((0.95, 0.35, 0.3)); ctx.fill()
        rrect(x0, -18, wd, 16, 6); fill_stroke((0.95, 0.82, 0.55), lw=4)
        ctx.restore()
    elif item == "hammer":
        ctx.save(); ctx.rotate(-0.15)
        line([(0, 40), (0, -120)], 16, OUTL); line([(0, 40), (0, -120)], 9, (0.55, 0.35, 0.2))
        for k_ in range(3): line([(-8, 20 - k_ * 22), (8, 12 - k_ * 22)], 4, (0.35, 0.22, 0.12))
        rrect(-62, -175, 124, 70, 10); fill_stroke((0.68, 0.7, 0.75), lw=5)
        rrect(-62, -150, 124, 18, 4); col((0.55, 0.57, 0.62)); ctx.fill()
        if (tt * 4) % 2 < 1:
            for (a_, b_) in (((-70, -190), (-95, -230)), ((70, -190), (95, -230)), ((0, -185), (5, -240))):
                line([a_, ((a_[0] + b_[0]) / 2 + 10, (a_[1] + b_[1]) / 2), b_], 4, (0.7, 0.85, 1.0))
        ctx.restore()
    elif item == "club":
        ctx.save(); ctx.rotate(-0.3)
        ctx.new_path(); ctx.move_to(-8, 30); ctx.line_to(8, 30); ctx.line_to(26, -140); ctx.curve_to(26, -175, -26, -175, -26, -140); ctx.close_path()
        fill_stroke((0.6, 0.4, 0.22), lw=4)
        for (dx, dy) in ((-10, -120), (10, -90), (-4, -60)): circle(dx, dy, 5, (0.45, 0.28, 0.15))
        ctx.restore()
    elif item == "bow":
        ctx.new_path(); ctx.arc(-30, -40, 90, -1.1, 1.1); col((0.55, 0.35, 0.2)); ctx.set_line_width(8); ctx.stroke()
        line([(-30 + 90 * math.cos(-1.1), -40 + 90 * math.sin(-1.1)), (-30 + 90 * math.cos(1.1), -40 + 90 * math.sin(1.1))], 2, (0.9, 0.9, 0.9))
    elif item == "candy":
        ctx.save(); ctx.rotate(0.3)
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(s_ * 22, -40); ctx.line_to(s_ * 44, -54); ctx.line_to(s_ * 44, -26); ctx.close_path(); fill_stroke((1, 0.5, 0.65), lw=3)
        circle(0, -40, 24, (1, 0.5, 0.65), OUTL, 3)
        for k_ in range(3): arc_line(0, -40, 8 + k_ * 6, 0.3, 2.4, 3, (1, 1, 1))
        ctx.restore()
    elif item in ("big_gift", "big_gift_open"):
        bw_, bh_ = 400, 380
        rrect(-bw_ / 2, -bh_, bw_, bh_, 10); fill_stroke((0.85, 0.15, 0.2), lw=7)
        ctx.rectangle(-26, -bh_, 52, bh_); col((1, 0.85, 0.25)); ctx.fill()
        ctx.rectangle(-bw_ / 2, -bh_ / 2 - 20, bw_, 40); col((1, 0.85, 0.25)); ctx.fill()
        rrect(-bw_ / 2, -bh_, bw_, bh_, 10); col(OUTL); ctx.set_line_width(7); ctx.stroke()
        ctx.save(); ctx.translate(110, -80); ctx.rotate(0.1)
        rrect(-70, -30, 140, 60, 8); fill_stroke((1, 0.98, 0.9), lw=4); txt("FOR EMMA", 0, 0, 26, (0.85, 0.15, 0.2)); ctx.restore()
        if item == "big_gift":
            rrect(-bw_ / 2 - 20, -bh_ - 50, bw_ + 40, 60, 10); fill_stroke((0.85, 0.15, 0.2), lw=7)
            ctx.rectangle(-26, -bh_ - 50, 52, 60); col((1, 0.85, 0.25)); ctx.fill()
            rrect(-bw_ / 2 - 20, -bh_ - 50, bw_ + 40, 60, 10); col(OUTL); ctx.set_line_width(7); ctx.stroke()
            for s_ in (-1, 1):
                ctx.new_path(); ctx.move_to(0, -bh_ - 50); ctx.curve_to(s_ * 50, -bh_ - 130, s_ * 120, -bh_ - 100, s_ * 90, -bh_ - 50); ctx.close_path()
                fill_stroke((1, 0.85, 0.25), lw=5)
            circle(0, -bh_ - 55, 20, (1, 0.75, 0.15), OUTL, 4)
            wob = math.sin(tt * 30) * 4 if int(tt * 1.5) % 3 == 0 else 0
            ctx.translate(wob, 0)
        else:
            ctx.save(); ctx.translate(-200, -bh_ - 360); ctx.rotate(-0.45)
            rrect(-bw_ / 2 - 20, -30, bw_ + 40, 60, 10); fill_stroke((0.85, 0.15, 0.2), lw=7)
            ctx.rectangle(-26, -30, 52, 60); col((1, 0.85, 0.25)); ctx.fill(); ctx.restore()
    elif item == "balloons":
        rrect(-22, -24, 44, 24, 6); fill_stroke((0.6, 0.6, 0.65), lw=4)
        for k_, (dx, c_) in enumerate(((-70, (0.95, 0.3, 0.35)), (0, (0.3, 0.6, 0.95)), (70, (1, 0.8, 0.2)))):
            bx_ = dx + math.sin(tt * 1.5 + k_) * 10; by_ = -430 - (k_ % 2) * 70
            line([(0, -24), (bx_, by_ + 62)], 3, (0.4, 0.4, 0.45))
            ctx.save(); ctx.translate(bx_, by_); ctx.scale(1, 1.2); circle(0, 0, 52, c_, OUTL, 5); ctx.restore()
            circle(bx_ - 18, by_ - 24, 11, (1, 1, 1), a=0.6)
    elif item == "bday_banner" or item.startswith("banner:"):
        word = "HAPPY BIRTHDAY!" if item == "bday_banner" else item[7:]; w_ = 60; x0_ = -len(word) * w_ / 2
        ctx.new_path(); ctx.move_to(x0_ - 30, -10); ctx.curve_to(-200, 50, 200, 50, -x0_ + 30, -10); col(OUTL); ctx.set_line_width(4); ctx.stroke()
        for k_, ch in enumerate(word):
            if ch == " ": continue
            px_ = x0_ + k_ * w_ + w_ / 2; py_ = 6 + 30 * (1 - (px_ / (-x0_)) ** 2)
            c_ = ((0.95, 0.3, 0.35), (0.3, 0.6, 0.95), (1, 0.75, 0.15), (0.35, 0.75, 0.4))[k_ % 4]
            ctx.new_path(); ctx.move_to(px_ - 28, py_); ctx.line_to(px_ + 28, py_); ctx.line_to(px_, py_ + 72); ctx.close_path(); fill_stroke(c_, lw=3)
            txt(ch, px_, py_ + 24, 30, (1, 1, 1), 5, OUTL)
    elif item == "arrow":
        for k_ in range(3): line([(-260 + k_ * 20, -14 + k_ * 14), (-140, -14 + k_ * 14)], 4, (1, 1, 1), 0.6)
        line([(-90, 0), (70, 0)], 9, (0.55, 0.38, 0.2))
        ctx.new_path(); ctx.move_to(105, 0); ctx.line_to(65, -18); ctx.line_to(65, 18); ctx.close_path(); fill_stroke((0.75, 0.77, 0.82), lw=3)
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(-90, 0); ctx.line_to(-112, s_ * 20); ctx.line_to(-72, s_ * 20); ctx.line_to(-55, 0); ctx.close_path(); fill_stroke((0.9, 0.25, 0.25), lw=3)
    elif item == "mop":
        line([(0, -190), (0, 200)], 13, (0.6, 0.42, 0.25))
        rrect(-42, 192, 84, 22, 6); fill_stroke((0.4, 0.45, 0.55), lw=4)
        for k_ in range(-4, 5): line([(k_ * 9, 212), (k_ * 11 + math.sin(tt * 6 + k_) * 3, 285)], 10, (0.93, 0.93, 0.86))
    elif item == "bucket":
        ctx.new_path(); ctx.move_to(-75, -140); ctx.line_to(75, -140); ctx.line_to(60, -24); ctx.line_to(-60, -24); ctx.close_path(); fill_stroke((1, 0.82, 0.15), lw=5)
        ellipse(0, -140, 75, 15, (0.55, 0.75, 0.9), OUTL, 4)
        for wx_ in (-45, 45): circle(wx_, -14, 13, (0.25, 0.25, 0.3), OUTL, 3)
    elif item == "giant_card":
        ctx.save(); ctx.rotate(-0.02)
        rrect(-420, -640, 840, 420, 26); fill_stroke((1, 0.97, 0.88), lw=8)
        rrect(-396, -616, 792, 372, 18); col((0.95, 0.45, 0.55)); ctx.set_line_width(5); ctx.set_dash([18, 12]); ctx.stroke(); ctx.set_dash([])
        txt("THANK YOU,", 0, -548, 70, (0.9, 0.25, 0.35))
        txt("MR. WALT!", 0, -452, 100, (0.2, 0.45, 0.85))
        txt("30 years of keeping us safe & clean", 0, -360, 32, (0.3, 0.55, 0.3))
        for (sx_, sy_, c_) in ((-340, -560, (1, 0.75, 0.15)), (340, -560, (0.95, 0.4, 0.6)), (-330, -300, (0.4, 0.7, 1)), (330, -300, (1, 0.75, 0.15))):
            star(sx_, sy_, 30, c_, rot=tt)
        for (hx_, hy_) in ((-250, -290), (250, -290), (0, -290)):
            ctx.new_path(); ctx.move_to(hx_, hy_ + 18); ctx.curve_to(hx_ - 30, hy_, hx_ - 18, hy_ - 26, hx_, hy_ - 10); ctx.curve_to(hx_ + 18, hy_ - 26, hx_ + 30, hy_, hx_, hy_ + 18)
            col((0.9, 0.2, 0.3)); ctx.fill()
        ctx.restore()
    elif item == "closed_sign":
        line([(0, 0), (0, -70)], 7, (0.5, 0.35, 0.2))
        rrect(-90, -150, 180, 80, 10); fill_stroke((0.9, 0.2, 0.22), lw=5); txt("CLOSED", 0, -110, 38, (1, 1, 1))
    elif item in ("icecart_new", "icecart_old"):
        new_ = item == "icecart_new"
        if not new_: ctx.rotate(0.07)
        body = (1, 1, 1) if new_ else (0.8, 0.78, 0.72); trim = (0.95, 0.35, 0.55) if new_ else (0.55, 0.45, 0.45)
        line([(0, -260), (0, -430)], 10, (0.5, 0.5, 0.55))
        ctx.new_path(); ctx.move_to(-210, -400); ctx.line_to(0, -530); ctx.line_to(210, -400); ctx.close_path(); fill_stroke((1, 0.5, 0.65) if new_ else (0.62, 0.52, 0.55), lw=6)
        for k_ in range(-2, 3): line([(0, -530), (k_ * 84, -400)], 5, (1, 1, 1) if new_ else (0.8, 0.78, 0.75))
        rrect(-190, -280, 380, 230, 18); fill_stroke(body, trim, 7)
        txt("ICE CREAM", 0, -210, 56, trim)
        for k_, c_ in enumerate(((1, 0.6, 0.7), (0.55, 0.35, 0.2), (0.6, 0.9, 0.6))): circle(-95 + k_ * 95, -120, 30, c_ if new_ else tuple(v * 0.75 for v in c_), OUTL, 4)
        if new_:
            for wx_ in (-125, 125): circle(wx_, -36, 38, (0.3, 0.3, 0.35), OUTL, 5); circle(wx_, -36, 12, (0.8, 0.8, 0.85))
            for s_ in (-1, 1):
                ctx.new_path(); ctx.move_to(0, -280); ctx.curve_to(s_ * 60, -360, s_ * 140, -330, s_ * 100, -280); ctx.close_path(); fill_stroke((0.9, 0.15, 0.2), lw=5)
            circle(0, -282, 22, (0.95, 0.25, 0.3), OUTL, 4)
            for (sx_, sy_) in ((-240, -460), (240, -470), (-260, -150), (260, -160)): star(sx_, sy_, 22 + 6 * math.sin(tt * 6 + sx_), (1, 0.9, 0.3))
        else:
            circle(-125, -36, 38, (0.3, 0.3, 0.35), OUTL, 5)
            line([(60, -270), (90, -200), (70, -150), (100, -90)], 5, OUTL)
            rrect(110, -60, 60, 18, 4); fill_stroke((0.6, 0.6, 0.6), lw=3)
    elif item == "console":
        rrect(-62, -76, 124, 52, 10); fill_stroke((0.2, 0.2, 0.26), lw=4); circle(40, -50, 6, (0.3, 0.9, 0.4))
        rrect(-48, -22, 76, 28, 13); fill_stroke((0.32, 0.32, 0.4), lw=3)
        circle(-30, -8, 5, (0.9, 0.3, 0.3)); circle(12, -8, 5, (0.3, 0.6, 0.95))
    elif item == "game_box":
        ctx.save(); ctx.rotate(-0.1)
        rrect(-48, -128, 96, 128, 6); fill_stroke((0.2, 0.45, 0.9), lw=4)
        txt("SUPER", 0, -104, 20, (1, 0.85, 0.2)); txt("QUEST", 0, -80, 24, (1, 1, 1)); star(0, -40, 20, (1, 0.85, 0.2))
        ctx.restore()
    elif item == "strings":
        ctx.save(); ctx.rotate(0.08)
        rrect(-55, -90, 110, 80, 6); fill_stroke((0.95, 0.9, 0.75), lw=4)
        txt("GUITAR", 0, -66, 20, (0.55, 0.3, 0.15)); txt("STRINGS", 0, -44, 18, (0.55, 0.3, 0.15))
        line([(-55, -22), (55, -22)], 7, (0.9, 0.2, 0.25))
        ctx.restore()
    elif item in ("guitar", "guitar_broken", "guitar_stand"):
        if item == "guitar_stand": ctx.translate(0, -230); ctx.rotate(0.12)
        ctx.save(); ctx.rotate(-0.18)
        rrect(-12, -190, 24, 200, 4); fill_stroke((0.42, 0.26, 0.14), lw=4)
        rrect(-18, -230, 36, 46, 6); fill_stroke((0.35, 0.2, 0.1), lw=4)
        circle(0, 160, 82, (0.85, 0.55, 0.25), OUTL, 5); circle(0, 60, 62, (0.85, 0.55, 0.25), OUTL, 5)
        circle(0, 160, 80, (0.85, 0.55, 0.25)); circle(0, 60, 60, (0.85, 0.55, 0.25))
        circle(0, 100, 26, (0.25, 0.15, 0.08)); rrect(-30, 190, 60, 14, 4); fill_stroke((0.35, 0.2, 0.1), lw=3)
        if item == "guitar_broken":
            for k_ in (-6, 6):
                ctx.new_path(); ctx.move_to(k_, -190)
                for q_ in range(8): ctx.line_to(k_ + math.sin(q_ * 1.4) * 18, -190 + q_ * 14)
                col((0.85, 0.85, 0.8)); ctx.set_line_width(2.5); ctx.stroke()
        else:
            for k_ in (-6, 0, 6): line([(k_, -200), (k_, 196)], 2, (0.92, 0.92, 0.85))
        ctx.restore()
    elif item == "socks":
        for s_ in (-1, 1):
            ctx.save(); ctx.translate(s_ * 26, 0); ctx.rotate(s_ * 0.15)
            ctx.new_path(); ctx.move_to(-16, -110); ctx.line_to(16, -110); ctx.line_to(16, -30); ctx.curve_to(16, -10, 50, -14, 50, -2); ctx.curve_to(50, 14, -16, 14, -16, -10); ctx.close_path()
            fill_stroke((0.95, 0.3, 0.35) if s_ < 0 else (0.3, 0.7, 0.4), lw=4)
            for q_ in range(3): line([(-16, -96 + q_ * 22), (16, -96 + q_ * 22)], 6, (1, 1, 1))
            ctx.restore()
    elif item == "mug":
        rrect(-46, -96, 92, 96, 10); fill_stroke((1, 1, 1), lw=5)
        ctx.new_path(); ctx.arc(52, -48, 24, -math.pi / 2, math.pi / 2); col(OUTL); ctx.set_line_width(7); ctx.stroke()
        txt("WORLD'S", 0, -74, 15, (0.2, 0.4, 0.8)); txt("OKAYEST", 0, -52, 18, (0.9, 0.25, 0.3)); txt("TEACHER", 0, -30, 15, (0.2, 0.4, 0.8))
    elif item == "test_f":
        ctx.save(); ctx.rotate(-0.08)
        rrect(-60, -150, 120, 150, 4); fill_stroke((1, 1, 0.97), lw=4)
        for k_ in range(4): line([(-44, -112 + k_ * 18), (30, -112 + k_ * 18)], 3, (0.6, 0.65, 0.8))
        txt("F", 30, -128, 48, (0.9, 0.1, 0.15))
        txt("Signed: Mom", -2, -22, 15, (0.2, 0.3, 0.75))
        ctx.restore()
    elif item == "slip":
        ctx.save(); ctx.rotate(0.06)
        rrect(-70, -70, 140, 64, 4); fill_stroke((1, 1, 0.97), lw=4)
        txt("MR. GRANT", 0, -38, 22, (0.85, 0.15, 0.2))
        ctx.restore()
    elif item == "results":
        ctx.save(); ctx.rotate(-0.05)
        rrect(-65, -150, 130, 150, 4); fill_stroke((1, 1, 0.97), lw=4)
        txt("VOTES", 0, -128, 20, (0.2, 0.3, 0.7))
        for k_ in range(5): txt("I", -30 + k_ * 14, -92, 22, NAVY)
        txt("II", 30, -60, 26, (0.9, 0.2, 0.25))
        ctx.restore()
    elif item == "sack":
        for (gx_, gy_, c_) in ((-34, -18, (0.3, 0.6, 0.95)), (26, -26, (1, 0.8, 0.2))):
            rrect(gx_ - 26, gy_ - 26, 52, 52, 6); fill_stroke(c_, lw=4); ctx.rectangle(gx_ - 5, gy_ - 26, 10, 52); col((1, 1, 1)); ctx.fill()
        ctx.new_path(); ctx.move_to(-55, 10); ctx.curve_to(-150, 60, -140, 220, -60, 235); ctx.line_to(60, 235); ctx.curve_to(140, 220, 150, 60, 55, 10); ctx.close_path()
        fill_stroke((0.78, 0.16, 0.2), lw=6)
        rrect(-48, 0, 96, 22, 9); fill_stroke((1, 0.85, 0.25), lw=4)
        star(0, 130, 26, (1, 0.85, 0.25))
    elif item == "gift_pile":
        for (gx_, gy_, gw_, gh_, c_, r_) in ((-110, 0, 120, 100, (0.85, 0.2, 0.25), (1, 0.85, 0.25)), (20, 0, 140, 120, (0.3, 0.6, 0.95), (1, 1, 1)),
                                             (140, 0, 90, 80, (0.4, 0.78, 0.45), (0.9, 0.2, 0.25)), (-40, -100, 100, 84, (1, 0.8, 0.2), (0.85, 0.2, 0.25)),
                                             (80, -120, 80, 70, (0.9, 0.45, 0.8), (1, 1, 1))):
            rrect(gx_ - gw_ / 2, gy_ - gh_, gw_, gh_, 6); col(c_); ctx.fill()
            ctx.rectangle(gx_ - 7, gy_ - gh_, 14, gh_); col(r_); ctx.fill(); ctx.rectangle(gx_ - gw_ / 2, gy_ - gh_ / 2 - 6, gw_, 12); col(r_); ctx.fill()
            rrect(gx_ - gw_ / 2, gy_ - gh_, gw_, gh_, 6); col(OUTL); ctx.set_line_width(5); ctx.stroke()
            ellipse(gx_ - 14, gy_ - gh_ - 8, 16, 10, r_, OUTL, 3); ellipse(gx_ + 14, gy_ - gh_ - 8, 16, 10, r_, OUTL, 3)
    elif item in ("bike_done", "bike_wrong", "bike_parts"):
        draw_bike(item[5:], tt)
    elif item == "bike_box":
        rrect(-240, -330, 480, 330, 8); fill_stroke((0.82, 0.64, 0.42), lw=6)
        line([(-240, -270), (240, -270)], 4, (0.6, 0.45, 0.28))
        txt("SUPER BIKE", 0, -300, 44, (0.85, 0.15, 0.2), 4, (1, 1, 1))
        ctx.save(); ctx.translate(-80, -40); ctx.scale(0.42, 0.42); draw_bike("done", tt); ctx.restore()
        ctx.save(); ctx.translate(140, -150); ctx.rotate(0.12)
        star(0, 0, 95, (1, 0.85, 0.2)); txt("EASY!", 0, -14, 30, (0.85, 0.15, 0.2)); txt("5 MIN", 0, 22, 28, NAVY); ctx.restore()
    elif item == "wrench":
        ctx.save(); ctx.rotate(0.35)
        rrect(-9, -110, 18, 110, 8); fill_stroke((0.65, 0.67, 0.72), lw=4)
        ctx.new_path(); ctx.arc(0, -128, 28, 0, 2 * math.pi); fill_stroke((0.65, 0.67, 0.72), lw=4)
        ctx.rectangle(-9, -162, 18, 34); col((0.35, 0.5, 0.75)); ctx.fill()
        ctx.restore()
    elif item == "manual":
        ctx.save(); ctx.rotate(-0.08)
        rrect(-62, -150, 124, 150, 6); fill_stroke((1, 1, 0.97), lw=4)
        txt("HOW TO", 0, -128, 18, NAVY); txt("BUILD", 0, -106, 22, (0.85, 0.15, 0.2))
        ctx.save(); ctx.translate(0, -30); ctx.scale(0.2, 0.2); draw_bike("done", tt); ctx.restore()
        txt("STEP 1 of 84", 0, -14, 14, NAVY)
        ctx.restore()
    elif item in ("music_box", "music_box_closed"):
        wood = (0.55, 0.32, 0.18); gold = (1, 0.82, 0.3)
        if item == "music_box":
            ctx.new_path(); ctx.move_to(-80, -72); ctx.line_to(80, -72); ctx.line_to(66, -190); ctx.line_to(-66, -190); ctx.close_path(); fill_stroke(wood, lw=5)
            ctx.new_path(); ctx.move_to(-62, -82); ctx.line_to(62, -82); ctx.line_to(52, -178); ctx.line_to(-52, -178); ctx.close_path(); fill_stroke((0.78, 0.88, 0.98), gold, 4)
            ctx.save(); ctx.translate(0, -72); sx_ = math.cos(tt * 3.5)                # spinning ballerina
            line([(0, 0), (0, -26)], 4, gold)
            ctx.save(); ctx.scale(max(0.25, abs(sx_)), 1)
            ellipse(0, -36, 30, 9, (1, 0.6, 0.75), OUTL, 3); rrect(-7, -64, 14, 28, 5); fill_stroke((1, 0.6, 0.75), lw=3)
            line([(-6, -58), (-26, -78)], 4, (1, 0.85, 0.75)); line([(6, -58), (26, -78)], 4, (1, 0.85, 0.75))
            ctx.restore(); circle(0, -74, 10, (1, 0.85, 0.75), OUTL, 3); circle(0, -84, 6, (0.4, 0.25, 0.15)); ctx.restore()
            for k_ in range(3):                                                    # floating notes
                ph_ = (tt * 0.55 + k_ / 3) % 1; nx_ = 60 + k_ * 26 + math.sin(tt * 2 + k_) * 18; ny_ = -150 - ph_ * 190
                a_ = min(1, ph_ * 5) * (1 - ph_)
                ctx.save(); ctx.translate(nx_, ny_); ctx.rotate(-0.2)
                ellipse(0, 0, 13, 9, (0.95, 0.45, 0.6), a=a_); line([(11, 0), (11, -42)], 4, (0.95, 0.45, 0.6), a_)
                line([(11, -42), (26, -30)], 4, (0.95, 0.45, 0.6), a_); ctx.restore()
        rrect(-86, -76, 172, 76, 10); fill_stroke(wood, lw=5)
        rrect(-86, -76, 172, 14, 6); col(gold); ctx.fill()
        if item == "music_box_closed": rrect(-90, -96, 180, 26, 8); fill_stroke(tuple(c_ * 0.85 for c_ in wood), lw=5)
        circle(0, -36, 13, gold, OUTL, 3)
        for s_ in (-1, 1):
            ctx.new_path(); hx_, hy_ = s_ * 50, -34
            ctx.move_to(hx_, hy_ + 9); ctx.curve_to(hx_ - 13, hy_, hx_ - 8, hy_ - 12, hx_, hy_ - 5); ctx.curve_to(hx_ + 8, hy_ - 12, hx_ + 13, hy_, hx_, hy_ + 9)
            col((0.9, 0.3, 0.4)); ctx.fill()
    elif item in ("sweater_up", "sweater_fold"):
        grn = (0.15, 0.55, 0.32); red_ = (0.9, 0.18, 0.22)
        def reindeer(cx_, cy_, r_):
            for s_ in (-1, 1):
                line([(cx_ + s_ * r_ * 0.4, cy_ - r_ * 0.7), (cx_ + s_ * r_ * 0.9, cy_ - r_ * 1.6)], 6, (0.5, 0.32, 0.18))
                line([(cx_ + s_ * r_ * 0.7, cy_ - r_ * 1.25), (cx_ + s_ * r_ * 1.2, cy_ - r_ * 1.3)], 6, (0.5, 0.32, 0.18))
            ellipse(cx_, cy_, r_ * 0.8, r_, (0.62, 0.42, 0.25), OUTL, 4)
            circle(cx_ - r_ * 0.3, cy_ - r_ * 0.2, r_ * 0.12, (1, 1, 1)); circle(cx_ + r_ * 0.3, cy_ - r_ * 0.2, r_ * 0.12, (1, 1, 1))
            circle(cx_ - r_ * 0.3, cy_ - r_ * 0.2, r_ * 0.06, OUTL); circle(cx_ + r_ * 0.3, cy_ - r_ * 0.2, r_ * 0.06, OUTL)
            circle(cx_, cy_ + r_ * 0.5, r_ * 0.3, red_, OUTL, 3); circle(cx_ - r_ * 0.08, cy_ + r_ * 0.42, r_ * 0.08, (1, 1, 1), a=0.8)
        if item == "sweater_fold":
            rrect(-85, -100, 170, 100, 10); fill_stroke(grn, lw=5)
            ctx.new_path(); ctx.move_to(-85, -26)
            for q_ in range(9): ctx.line_to(-85 + q_ * 21.25 + 10, -26 + (-10 if q_ % 2 == 0 else 10))
            col(red_); ctx.set_line_width(7); ctx.stroke()
            reindeer(0, -62, 24)
        else:
            ctx.translate(0, -60)
            for s_ in (-1, 1):
                ctx.new_path(); ctx.move_to(s_ * 110, -150); ctx.line_to(s_ * 230, -20); ctx.line_to(s_ * 190, 20); ctx.line_to(s_ * 110, -60); ctx.close_path(); fill_stroke(grn, lw=6)
            rrect(-120, -170, 240, 260, 24); fill_stroke(grn, lw=6)
            ellipse(0, -168, 50, 18, red_, OUTL, 5)
            for yb_ in (-110, 50):
                ctx.new_path(); ctx.move_to(-120, yb_)
                for q_ in range(13): ctx.line_to(-120 + q_ * 20 + 10, yb_ + (-12 if q_ % 2 == 0 else 12))
                col((1, 1, 1)); ctx.set_line_width(9); ctx.stroke()
            reindeer(0, -10, 44)
            for (dx_, dy_) in ((-85, -60), (85, -60), (-80, 70), (80, 70), (-90, 10), (90, 10)): star(dx_, dy_, 12, (1, 0.85, 0.2))
    elif item == "old_book":
        ctx.save(); ctx.rotate(-0.1)
        rrect(-24, -196, 60, 60, 4); fill_stroke((1, 0.95, 0.8), lw=3)                    # library card sticking out
        txt("1975", 6, -176, 16, (0.85, 0.15, 0.2))
        rrect(-70, -160, 140, 170, 8); fill_stroke((0.55, 0.15, 0.15), lw=5)
        ctx.rectangle(-70, -160, 16, 170); col((0.4, 0.1, 0.1)); ctx.fill()
        txt("TREASURE", 8, -110, 20, (1, 0.82, 0.35)); txt("ISLAND", 8, -84, 22, (1, 0.82, 0.35))
        rrect(-30, -50, 76, 30, 4); col((1, 0.82, 0.35)); ctx.set_line_width(3); ctx.stroke()
        for (cx_, cy_) in ((66, -156), (66, 6)): circle(cx_, cy_, 9, (0.75, 0.6, 0.45))
        ctx.restore()
    elif item == "due_card":
        ctx.save(); ctx.rotate(-0.06)
        rrect(-110, -170, 220, 170, 6); fill_stroke((1, 0.96, 0.82), lw=4)
        txt("DATE DUE", 0, -146, 24, NAVY)
        line([(-100, -128), (100, -128)], 3, (0.6, 0.6, 0.75))
        txt("MAY 3, 1975", 0, -96, 30, (0.85, 0.15, 0.2))
        txt("F. BAKER", 0, -56, 26, (0.2, 0.3, 0.75))
        for k_ in range(2): line([(-100, -34 + k_ * 20), (100, -34 + k_ * 20)], 2, (0.75, 0.75, 0.85))
        ctx.restore()
    elif item == "library_desk":
        rrect(-230, -270, 460, 270, 6); fill_stroke((0.55, 0.34, 0.2), lw=6)
        for k_ in (-150, 0, 150): rrect(k_ - 60, -230, 120, 200, 6); col((0.47, 0.28, 0.16)); ctx.fill()
        rrect(-250, -290, 500, 28, 8); fill_stroke((0.68, 0.45, 0.28), lw=5)
        rrect(-90, -205, 180, 56, 8); fill_stroke((0.95, 0.9, 0.75), lw=4); txt("RETURNS", 0, -177, 30, (0.55, 0.3, 0.15))
        for k_, c_ in enumerate(((0.3, 0.5, 0.8), (0.85, 0.3, 0.3), (0.35, 0.65, 0.4))):
            rrect(-200 + k_ * 6, -290 - 26 * (k_ + 1), 110, 24, 4); fill_stroke(c_, lw=3)
        ctx.new_path(); ctx.arc(170, -290, 26, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke((1, 0.8, 0.25), lw=4)
        circle(170, -318, 6, (1, 0.8, 0.25), OUTL, 2)
    elif item == "old_desk":
        rrect(-130, -190, 260, 26, 6); fill_stroke((0.62, 0.42, 0.25), lw=5)
        for dx_ in (-110, 110): line([(dx_, -165), (dx_, 0)], 12, (0.45, 0.3, 0.18))
        rrect(-120, -165, 240, 60, 4); fill_stroke((0.55, 0.36, 0.2), lw=4)
        txt("J+H 1965", 0, -135, 22, (0.35, 0.2, 0.1))
        line([(-110, -40), (110, -40)], 8, (0.45, 0.3, 0.18))
    elif item in ("dirt", "dirt_big"):
        k_ = 1.0 if item == "dirt" else 1.6
        ctx.new_path(); ctx.move_to(-110 * k_, 0); ctx.curve_to(-80 * k_, -70 * k_, 80 * k_, -70 * k_, 110 * k_, 0); ctx.close_path(); fill_stroke((0.5, 0.33, 0.2), lw=5)
        for (dx_, dy_) in ((-40, -20), (10, -36), (50, -14), (-10, -10)): circle(dx_ * k_, dy_ * k_, 6, (0.38, 0.25, 0.15))
    elif item == "treasure_map":
        ctx.save(); ctx.rotate(-0.04)
        pts_ = [(-160, -230), (-60, -238), (60, -226), (160, -234), (166, -120), (158, 0), (40, 6), (-70, -4), (-164, 2), (-158, -110)]
        ctx.new_path(); ctx.move_to(*pts_[0])
        for p_ in pts_[1:]: ctx.line_to(*p_)
        ctx.close_path(); fill_stroke((0.93, 0.84, 0.6), (0.55, 0.38, 0.2), 5)
        txt("THUNDER CLUB", 0, -206, 24, (0.55, 0.25, 0.1))
        ctx.new_path(); ctx.move_to(-120, -150); ctx.curve_to(-90, -110, -70, -100, -50, -95); ctx.curve_to(-10, -90, 0, -150, 20, -150)
        ctx.curve_to(60, -150, 70, -100, 95, -95); ctx.curve_to(115, -90, 100, -45, 118, -38)
        ctx.set_dash([9, 7]); col((0.7, 0.2, 0.15)); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])
        ellipse(-128, -160, 18, 10, (0.4, 0.6, 0.85), OUTL, 2); ctx.new_path(); ctx.move_to(-110, -160); ctx.line_to(-98, -170); ctx.line_to(-98, -150); ctx.close_path(); fill_stroke((0.4, 0.6, 0.85), lw=2)
        ctx.new_path(); ctx.move_to(-66, -100); ctx.line_to(-50, -116); ctx.line_to(-34, -100); ctx.close_path(); fill_stroke((0.85, 0.4, 0.3), lw=2); ctx.rectangle(-62, -100, 24, 18); fill_stroke((0.95, 0.85, 0.6), lw=2)
        ellipse(20, -160, 20, 12, (0.45, 0.65, 0.4), OUTL, 2); circle(42, -162, 6, (0.45, 0.65, 0.4), OUTL, 2)
        line([(92, -95), (92, -120)], 5, (0.5, 0.33, 0.2)); circle(92, -128, 14, (0.3, 0.6, 0.3), OUTL, 2)
        rrect(70, -50, 40, 8, 2); fill_stroke((0.6, 0.4, 0.25), lw=2)
        for d_ in (-1, 1): line([(124 - 10, -36 - 10 * d_), (124 + 10, -36 + 10 * d_)], 6, (0.85, 0.1, 0.1))
        txt("1965", -122, -24, 18, (0.55, 0.25, 0.1))
        for (bx_, by_) in ((-140, -214), (138, -210)):
            ctx.new_path(); ctx.move_to(bx_ + 4, by_ - 14); ctx.line_to(bx_ - 6, by_ + 2); ctx.line_to(bx_, by_ + 2); ctx.line_to(bx_ - 4, by_ + 14)
            ctx.line_to(bx_ + 6, by_ - 2); ctx.line_to(bx_, by_ - 2); ctx.close_path(); col((0.95, 0.7, 0.1)); ctx.fill()
        ctx.restore()
    elif item.startswith("check:"):        # giant prize check: "check:$10,000|PAY TO: ..."
        rows_ = item[6:].split("|")
        ctx.save(); ctx.rotate(-0.05)
        rrect(-190, -150, 380, 150, 8); fill_stroke((0.94, 0.98, 0.92), (0.15, 0.4, 0.2), 6)
        rrect(-178, -140, 356, 130, 4); col((0.15, 0.4, 0.2)); ctx.set_line_width(2); ctx.stroke()
        if len(rows_) > 1: txt(rows_[1], 0, -118, 18, (0.15, 0.4, 0.2))
        txt(rows_[0], 0, -74, 58, (0.1, 0.3, 0.15))
        line([(-150, -34), (20, -34)], 2, (0.15, 0.4, 0.2)); txt("BIG CHALLENGE BANK", 100, -30, 13, (0.15, 0.4, 0.2))
        ctx.restore()
    elif item.startswith("news:"):
        rows_ = item[5:].split("|")
        ctx.save(); ctx.rotate(-0.05)
        rrect(-170, -330, 340, 330, 4); fill_stroke((0.95, 0.92, 0.82), (0.45, 0.38, 0.28), 4)
        txt("THE DAILY HERALD", 0, -305, 22, (0.15, 0.12, 0.1)); line([(-150, -290), (150, -290)], 3, (0.3, 0.25, 0.2))
        txt(rows_[0], 0, -262, 24 if len(rows_[0]) < 22 else 19, (0.1, 0.08, 0.06))
        ctx.rectangle(-140, -238, 160, 150); col((0.78, 0.74, 0.66)); ctx.fill()
        ctx.save(); ctx.translate(-60, -150); ctx.rotate(math.pi)                                                 # photo: a girl doing a headspin
        circle(0, 50, 16, (0.35, 0.3, 0.26)); line([(0, 34), (0, -10)], 10, (0.35, 0.3, 0.26))
        line([(0, -10), (-24, -44)], 8, (0.35, 0.3, 0.26)); line([(0, -10), (26, -40)], 8, (0.35, 0.3, 0.26))
        line([(0, 20), (-30, 40)], 7, (0.35, 0.3, 0.26)); line([(0, 20), (30, 40)], 7, (0.35, 0.3, 0.26)); ctx.restore()
        for k_ in range(6): line([(36, -228 + k_ * 24), (150, -228 + k_ * 24)], 3, (0.6, 0.56, 0.5))
        if len(rows_) > 1: txt(rows_[1], 0, -60, 44, (0.75, 0.15, 0.1))
        for k_ in range(2): line([(-150, -30 + k_ * 14), (150, -30 + k_ * 14)], 3, (0.6, 0.56, 0.5))
        ctx.restore()
    elif item.startswith("note:"):
        rows_ = item[5:].split("|"); fs_ = 20
        wd_ = max(text_w(r_, fs_) for r_ in rows_) + 50; ht_ = len(rows_) * fs_ * 1.4 + 36
        ctx.save(); ctx.rotate(-0.04)
        rrect(-wd_ / 2, -ht_, wd_, ht_, 4); fill_stroke((1, 0.96, 0.82), (0.55, 0.38, 0.2), 4)
        for k_, r_ in enumerate(rows_): txt(r_, 0, -ht_ + 30 + k_ * fs_ * 1.4, fs_, (0.3, 0.2, 0.55))
        ctx.restore()
    elif item in ("tin", "key"):
        if item == "tin":
            rrect(-38, -46, 76, 40, 8); fill_stroke((0.62, 0.55, 0.42), lw=4)
            ellipse(0, -46, 38, 10, (0.7, 0.62, 0.48), OUTL, 4)
            for (dx_, dy_) in ((-22, -24), (18, -30), (6, -16)): circle(dx_, dy_, 5, (0.65, 0.35, 0.2), a=0.7)
            ctx.new_path(); ctx.move_to(4, -40); ctx.line_to(-6, -27); ctx.line_to(0, -27); ctx.line_to(-4, -14); ctx.line_to(6, -29); ctx.line_to(0, -29); ctx.close_path(); col((0.95, 0.75, 0.1)); ctx.fill()
        else:
            circle(0, -50, 16, None, (0.9, 0.72, 0.2), 7); line([(0, -34), (0, 0)], 7, (0.9, 0.72, 0.2))
            line([(0, -10), (12, -10)], 6, (0.9, 0.72, 0.2)); line([(0, -2), (9, -2)], 6, (0.9, 0.72, 0.2))
    elif item == "shovel":
        ctx.save(); ctx.rotate(0.2)
        line([(0, -170), (0, 120)], 12, (0.6, 0.42, 0.25)); line([(-20, -170), (20, -170)], 12, (0.6, 0.42, 0.25))
        ctx.new_path(); ctx.move_to(-34, 110); ctx.line_to(34, 110); ctx.line_to(28, 180); ctx.line_to(0, 205); ctx.line_to(-28, 180); ctx.close_path()
        fill_stroke((0.65, 0.67, 0.72), lw=4); ctx.restore()
    elif item == "fountain":
        ellipse(0, -10, 230, 40, (0.62, 0.64, 0.7), OUTL, 6); rrect(-230, -80, 460, 70, 20); fill_stroke((0.68, 0.7, 0.76), lw=6)
        ellipse(0, -80, 215, 32, (0.45, 0.72, 0.95), OUTL, 5)
        rrect(-36, -230, 72, 150, 14); fill_stroke((0.68, 0.7, 0.76), lw=5)
        ctx.save(); ctx.translate(0, -290); ctx.rotate(-0.25)                       # the stone fish
        ellipse(0, 0, 80, 46, (0.7, 0.72, 0.78), OUTL, 5)
        ctx.new_path(); ctx.move_to(-70, 0); ctx.line_to(-125, -38); ctx.line_to(-125, 38); ctx.close_path(); fill_stroke((0.7, 0.72, 0.78), lw=5)
        circle(42, -12, 10, (1, 1, 1), OUTL, 3); circle(44, -12, 4, OUTL); ellipse(78, 6, 10, 8, (0.3, 0.3, 0.35))
        for k_ in range(3): arc_line(-10 + k_ * 22, 0, 26, -0.9, 0.9, 3, (0.55, 0.57, 0.62))
        ctx.restore()
        ctx.new_path(); ctx.move_to(70, -300); ctx.curve_to(150, -360, 210, -260, 190, -95)
        ctx.set_dash([18, 10], -tt * 60); col((0.55, 0.8, 1.0)); ctx.set_line_width(10); ctx.stroke(); ctx.set_dash([])
        for k_ in range(4): circle(185 + math.sin(tt * 7 + k_) * 12, -100 + (tt * 90 + k_ * 9) % 30, 5, (0.7, 0.88, 1.0))
    elif item == "turtle_rock":
        ctx.new_path(); ctx.move_to(-230, 0); ctx.curve_to(-230, -210, 200, -230, 220, 0); ctx.close_path(); fill_stroke((0.58, 0.58, 0.55), lw=6)
        for (hx_, hy_) in ((-120, -60), (-30, -110), (70, -100), (150, -50), (-60, -30), (40, -40)):
            ctx.new_path()
            for k_ in range(6): ctx.line_to(hx_ + 38 * math.cos(k_ * math.pi / 3), hy_ + 28 * math.sin(k_ * math.pi / 3))
            ctx.close_path(); col((0.48, 0.48, 0.45)); ctx.set_line_width(4); ctx.stroke()
        ellipse(255, -50, 52, 40, (0.58, 0.58, 0.55), OUTL, 6); circle(275, -62, 8, OUTL)
        ellipse(-250, -12, 30, 14, (0.58, 0.58, 0.55), OUTL, 5)
        for fx_ in (-150, 150): ellipse(fx_, -4, 40, 16, (0.55, 0.55, 0.52), OUTL, 4)
    elif item == "owl_tree":
        ctx.new_path(); ctx.move_to(-130, 0); ctx.curve_to(-100, -200, -110, -500, -90, -760); ctx.line_to(90, -760); ctx.curve_to(110, -500, 100, -200, 130, 0); ctx.close_path()
        fill_stroke((0.5, 0.32, 0.2), lw=7)
        for k_ in range(5): line([(-60 + k_ * 30, -40 - k_ * 13), (-50 + k_ * 28, -700 + k_ * 20)], 3, (0.42, 0.26, 0.15))
        ellipse(0, -330, 62, 78, (0.15, 0.08, 0.05), OUTL, 6)                       # the hollow
        bl_ = 1 if int(tt * 1.3) % 4 else max(0.1, abs(math.cos(tt * 20)))
        ellipse(0, -320, 44, 54, (0.62, 0.45, 0.3), OUTL, 4)                         # the owl inside
        for s_ in (-1, 1):
            circle(s_ * 18, -336, 15, (1, 1, 1), OUTL, 3); ellipse(s_ * 18, -336, 7, 7 * bl_, OUTL)
            ctx.new_path(); ctx.move_to(s_ * 14, -366); ctx.line_to(s_ * 32, -386); ctx.line_to(s_ * 34, -360); ctx.close_path(); fill_stroke((0.62, 0.45, 0.3), lw=3)
        ctx.new_path(); ctx.move_to(-7, -322); ctx.line_to(7, -322); ctx.line_to(0, -308); ctx.close_path(); fill_stroke((1, 0.75, 0.2), lw=2)
        txt("J + H", 0, -170, 34, (0.3, 0.18, 0.1))
        ctx.new_path(); ctx.arc(0, -172, 56, 0, 2 * math.pi); col((0.3, 0.18, 0.1)); ctx.set_line_width(4); ctx.stroke()
        for (cx_, cy_, r_) in ((-160, -800, 150), (40, -880, 170), (190, -790, 140)): circle(cx_, cy_, r_, (0.22, 0.5, 0.28), OUTL, 6)
    elif item in ("treasure_box", "treasure_box_open"):
        rrect(-110, -130, 220, 130, 10); fill_stroke((0.42, 0.5, 0.45), lw=6)
        for dx_ in (-80, 80): ctx.rectangle(dx_ - 10, -130, 20, 130); col((0.32, 0.38, 0.34)); ctx.fill()
        for (dx_, dy_) in ((-50, -40), (40, -100), (90, -30), (-95, -110)): circle(dx_, dy_, 9, (0.6, 0.38, 0.2), a=0.6)
        rrect(-110, -130, 220, 130, 10); col(OUTL); ctx.set_line_width(6); ctx.stroke()
        if item == "treasure_box":
            rrect(-118, -170, 236, 48, 12); fill_stroke((0.46, 0.55, 0.5), lw=6)
            rrect(-18, -136, 36, 42, 6); fill_stroke((0.85, 0.7, 0.25), lw=4); circle(0, -118, 6, OUTL)
            ctx.new_path(); ctx.arc(0, -138, 12, math.pi, 2 * math.pi); col(OUTL); ctx.set_line_width(5); ctx.stroke()
        else:
            ctx.save(); ctx.translate(0, -130); ctx.rotate(-0.15)
            rrect(-118, -150, 236, 150, 12); fill_stroke((0.46, 0.55, 0.5), lw=6); rrect(-100, -132, 200, 114, 8); col((0.3, 0.36, 0.32)); ctx.fill()
            ctx.restore()
            rrect(-60, -158, 90, 66, 3); fill_stroke((0.88, 0.8, 0.62), lw=3); circle(-30, -132, 9, (0.55, 0.45, 0.32)); circle(0, -130, 9, (0.55, 0.45, 0.32))
            for dx_ in (-70, 60): star(dx_, -140, 20, (1, 0.82, 0.2)); circle(dx_, -140, 20, None, OUTL, 3)
            for k_ in range(3): star(-80 + k_ * 80, -200 - (tt * 40 + k_ * 20) % 50, 10, (1, 0.95, 0.5), 0.8)
    elif item == "old_photo":
        ctx.save(); ctx.rotate(0.04)
        rrect(-80, -120, 160, 120, 3); fill_stroke((0.97, 0.94, 0.86), lw=3)
        ctx.rectangle(-68, -108, 136, 84); col((0.75, 0.62, 0.45)); ctx.fill()
        for (dx_, c_) in ((-28, (0.55, 0.42, 0.3)), (28, (0.5, 0.38, 0.28))):
            circle(dx_, -78, 14, (0.9, 0.8, 0.65), OUTL, 2); rrect(dx_ - 16, -64, 32, 40, 8); fill_stroke(c_, lw=2)
            star(dx_ + 6, -50, 6, (1, 0.85, 0.3))
        line([(-12, -56), (12, -56)], 3, (0.9, 0.8, 0.65))
        txt("Joe & Henry, 1965", 0, -12, 13, (0.35, 0.25, 0.15))
        ctx.restore()
    elif item in ("teacher_desk",):
        ctx.new_path(); ctx.rectangle(-230, -250, 460, 250); t_fill((0.72, 0.5, 0.32), 6)
        ctx.new_path(); ctx.rectangle(-250, -268, 500, 26); t_fill((0.8, 0.58, 0.38), 6)
        ctx.new_path(); ctx.rectangle(-200, -220, 180, 70); t_fill((0.78, 0.56, 0.36), 5); circle(-110, -185, 9, (0.9, 0.75, 0.3), TO, 3)
        ctx.new_path(); ctx.rectangle(-108, -176, 4, 10); col(TO); ctx.fill()
        ctx.new_path(); ctx.rectangle(20, -220, 180, 200); t_fill((0.78, 0.56, 0.36), 5)
        for k_, c_ in enumerate(((0.95, 0.95, 0.92), (0.85, 0.9, 1.0))):
            ctx.new_path(); ctx.rectangle(-190 + k_ * 8, -290 - k_ * 10, 130, 22); t_fill(c_, 3)
        circle(150, -292, 22, (0.9, 0.2, 0.2), TO, 4); line([(150, -314), (156, -328)], 4, TO)
    elif item in ("phone_dog", "phone_dark"):
        rrect(-26, -96, 52, 96, 9); fill_stroke((0.15, 0.15, 0.2), lw=4)
        rrect(-21, -89, 42, 78, 5); col((0.6, 0.85, 1.0) if item == "phone_dog" else (0.08, 0.08, 0.12)); ctx.fill()
        if item == "phone_dog":
            ctx.save(); ctx.translate(0, -50)
            ctx.new_path(); ctx.move_to(-20, -16); ctx.line_to(20, -16); ctx.line_to(14, 6); ctx.line_to(-14, 6); ctx.close_path(); fill_stroke((1, 1, 1), lw=2)   # cone
            circle(0, 0, 11, (0.85, 0.62, 0.35), OUTL, 2); ellipse(-9, -4, 4, 7, (0.6, 0.4, 0.2)); ellipse(9, -4, 4, 7, (0.6, 0.4, 0.2))
            circle(-4, -2, 1.8, OUTL); circle(4, -2, 1.8, OUTL); circle(0, 3, 2.4, OUTL); arc_line(0, 4, 4, 0.3, 2.8, 1.5)
            ctx.restore()
            rrect(-18, -26, 36, 11, 4); col((0.25, 0.75, 0.4)); ctx.fill(); txt("FINE!", 0, -20, 8, (1, 1, 1))
    elif item in ("grabber", "grabber_mug"):
        for k_ in range(6):
            ctx.save(); ctx.translate(20 + k_ * 92, -20 - k_ * 14); ctx.rotate(-0.15)
            rrect(-50, -8, 100, 16, 3); fill_stroke((1, 0.85, 0.3), lw=3)
            for q_ in range(5): line([(-40 + q_ * 20, -8), (-40 + q_ * 20, 0)], 2, OUTL)
            ctx.restore()
            rrect(20 + k_ * 92 + 42, -30 - k_ * 14, 16, 22, 3); col((0.75, 0.85, 1.0), 0.85); ctx.fill()
        cx_, cy_ = 590, -110
        for s_ in (-1, 1): line([(cx_, cy_), (cx_ + 30, cy_ + s_ * 26), (cx_ + 50, cy_ + s_ * 14)], 7, (0.5, 0.5, 0.55))
        if item == "grabber_mug":   # the stolen mug hangs upright in the claw
            ctx.save(); ctx.translate(cx_ + 40, cy_ + 10); ctx.rotate(-OBJ_ROT); ctx.translate(0, 60); ctx.scale(0.9, 0.9)
            rrect(-46, -96, 92, 96, 10); fill_stroke((1, 1, 1), lw=5)
            ctx.new_path(); ctx.arc(52, -48, 24, -math.pi / 2, math.pi / 2); col(OUTL); ctx.set_line_width(7); ctx.stroke()
            ctx.restore()
    elif item == "santa_letter":
        ctx.save(); ctx.rotate(-0.12)
        rrect(-44, -110, 88, 110, 4); fill_stroke((1, 1, 0.97), lw=4)
        txt("Dear Santa,", 0, -92, 13, (0.85, 0.15, 0.2))
        for k_ in range(4): line([(-34, -74 + k_ * 14), (30 - (k_ % 2) * 14, -74 + k_ * 14)], 2.5, (0.45, 0.5, 0.65))
        ctx.new_path(); hx_, hy_ = 18, -16
        ctx.move_to(hx_, hy_ + 9); ctx.curve_to(hx_ - 13, hy_, hx_ - 8, hy_ - 12, hx_, hy_ - 5); ctx.curve_to(hx_ + 8, hy_ - 12, hx_ + 13, hy_, hx_, hy_ + 9)
        col((0.9, 0.2, 0.3)); ctx.fill()
        ctx.restore()
    elif item == "xmas_bow":
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(s_ * 30, -34, s_ * 62, -18, s_ * 50, 10); ctx.curve_to(s_ * 40, 22, s_ * 18, 12, 0, 0)
            fill_stroke((0.9, 0.12, 0.18), lw=4)
            ctx.new_path(); ctx.move_to(s_ * 6, 6); ctx.line_to(s_ * 22, 44); ctx.line_to(s_ * 30, 36); ctx.close_path(); fill_stroke((0.9, 0.12, 0.18), lw=3)
        circle(0, 4, 12, (0.75, 0.08, 0.12), OUTL, 3)
    elif item == "kennel_bars":
        rrect(-200, -330, 400, 330, 8); col(OUTL); ctx.set_line_width(12); ctx.stroke()
        for k_ in range(9): line([(-170 + k_ * 42.5, -326), (-170 + k_ * 42.5, -4)], 7, (0.55, 0.57, 0.62))
        line([(-198, -170), (198, -170)], 7, (0.55, 0.57, 0.62))
        ctx.save(); ctx.translate(120, -250); ctx.rotate(0.08)
        rrect(-70, -34, 140, 68, 8); fill_stroke((1, 0.97, 0.85), lw=4)
        txt("PEPPER", 0, -12, 26, (0.85, 0.2, 0.25)); txt("AGE: 12", 0, 16, 20, NAVY)
        ctx.restore()
    elif item == "cookie_plate":
        ellipse(0, -10, 70, 16, (1, 1, 1), OUTL, 4)
        for dx in (-30, 0, 28): circle(dx, -22, 18, (0.85, 0.6, 0.3), (0.5, 0.3, 0.15), 3)
        rrect(50, -80, 34, 70, 6); fill_stroke((1, 1, 1), lw=3)
    elif item == "cookie_plate_empty":
        ellipse(0, -10, 70, 16, (1, 1, 1), OUTL, 4)
        for (dx, dy) in ((-20, -16), (10, -14), (24, -18)): circle(dx, dy, 4, (0.85, 0.6, 0.3))
        rrect(50, -80, 34, 70, 6); fill_stroke((1, 1, 1), lw=3)
    elif item == "banana_peel":
        for k_, a_ in enumerate((-0.9, -0.1, 0.7)):
            ctx.save(); ctx.translate(0, -8); ctx.rotate(a_)
            ctx.new_path(); ctx.move_to(-10, 0); ctx.curve_to(-14, 30, 0, 52, 8, 56); ctx.curve_to(12, 40, 12, 20, 10, 0); ctx.close_path()
            fill_stroke((1, 0.88, 0.25), lw=3); ctx.restore()
        ellipse(0, -10, 16, 12, (1, 0.92, 0.4), OUTL, 3); line([(0, -20), (4, -34)], 5, (0.45, 0.35, 0.2))
    elif item == "water_splash":
        ctx.new_path()
        for k_ in range(14):
            a_ = k_ / 14 * 2 * math.pi; r_ = 95 if k_ % 2 else 60
            ctx.line_to(math.cos(a_) * r_, math.sin(a_) * r_ * 0.8)
        ctx.close_path(); col((0.45, 0.75, 1.0), 0.85); ctx.fill_preserve(); col((0.2, 0.45, 0.85)); ctx.set_line_width(4); ctx.stroke()
        for k_ in range(8):
            a_ = k_ * 0.8 + 0.3; d_ = 120 + (tt * 200) % 60
            ellipse(math.cos(a_) * d_, math.sin(a_) * d_ * 0.8 + 20, 9, 14, (0.45, 0.75, 1.0), a=0.9)
    elif item == "water_balloon":
        ctx.new_path(); ctx.arc(0, -40, 26, 0, 2 * math.pi); fill_stroke((0.35, 0.65, 1.0), lw=3)
        circle(-8, -50, 6, (1, 1, 1), a=0.7); line([(0, -14), (0, -6)], 4, (0.3, 0.55, 0.9))
    elif item == "garlic_bread":
        ctx.save(); ctx.rotate(-0.25)
        rrect(-70, -46, 140, 40, 20); fill_stroke((0.88, 0.62, 0.3), lw=4)
        rrect(-62, -42, 124, 18, 9); col((1, 0.88, 0.5)); ctx.fill()
        for (dx, dy) in ((-40, -34), (-10, -30), (20, -36), (45, -31)): circle(dx, dy, 4, (0.3, 0.6, 0.25))
        ctx.restore()
        circle(48, -64, 18, (0.98, 0.96, 0.9), OUTL, 3); line([(48, -82), (52, -94)], 3, (0.4, 0.6, 0.3))
        for k_ in (-8, 8): line([(48 + k_, -78), (48 + k_ * 0.6, -50)], 2, (0.8, 0.78, 0.7))
    elif item == "lunchbox":
        rrect(-48, -70, 96, 64, 12); fill_stroke((1, 0.6, 0.75), lw=4)
        arc_line(0, -70, 24, math.pi, 2 * math.pi, 6, OUTL)
        for (hx_, hy_) in ((-22, -42), (6, -28), (26, -50)):
            ctx.new_path(); ctx.move_to(hx_, hy_ + 7); ctx.curve_to(hx_ - 10, hy_, hx_ - 6, hy_ - 9, hx_, hy_ - 4)
            ctx.curve_to(hx_ + 6, hy_ - 9, hx_ + 10, hy_, hx_, hy_ + 7); col((0.95, 0.2, 0.35)); ctx.fill()
    elif item == "yardsale":                                            # folding table with a YARD SALE sign and old toys
        rrect(-230, -150, 460, 24, 6); fill_stroke((0.95, 0.95, 0.92), lw=5)
        for lx_ in (-200, 200): line([(lx_, -126), (lx_ - 20 * (1 if lx_ < 0 else -1), 0)], 8, (0.5, 0.52, 0.56))
        rrect(-170, -215, 90, 65, 8); fill_stroke((0.2, 0.6, 0.9), lw=4); circle(-125, -185, 14, (1, 0.85, 0.2), OUTL, 3)
        rrect(-60, -205, 60, 55, 6); fill_stroke((0.95, 0.35, 0.35), lw=4); txt("ABC", -30, -178, 18, (1, 1, 1))
        circle(70, -180, 30, (1, 0.6, 0.2), OUTL, 4); line([(48, -198), (92, -162)], 3, OUTL)
        rrect(120, -230, 70, 80, 6); fill_stroke((0.55, 0.8, 0.45), lw=4)
        line([(-150, -150), (-150, -330)], 8, (0.55, 0.38, 0.22))
        ctx.save(); ctx.translate(-150, -380); ctx.rotate(-0.05)
        rrect(-130, -55, 260, 110, 10); fill_stroke((1, 0.92, 0.35), lw=6)
        txt("YARD SALE", 0, -14, 44, (0.85, 0.15, 0.2)); txt("EVERYTHING $1-$20", 0, 30, 22, NAVY); ctx.restore()
    elif item.startswith("bike_tag:") or item in ("bike_bow",):         # the shop bike with a price tag / gift bow
        ctx.save(); ctx.scale(0.95, 0.95); draw_bike_color((0.15, 0.75, 0.75), tt); ctx.restore()
        if item == "bike_bow":
            for s_ in (-1, 1):
                ctx.new_path(); ctx.move_to(100, -250); ctx.curve_to(100 + s_ * 90, -330, 100 + s_ * 110, -200, 100, -250); fill_stroke((0.95, 0.2, 0.3), lw=5)
            circle(100, -250, 18, (0.95, 0.2, 0.3), OUTL, 4)
            line([(92, -240), (70, -180)], 12, OUTL); line([(92, -240), (70, -180)], 7, (0.95, 0.2, 0.3))
            line([(108, -240), (132, -182)], 12, OUTL); line([(108, -240), (132, -182)], 7, (0.95, 0.2, 0.3))
        else:
            tg_ = item.split(":", 1)[1]
            line([(104, -268), (150, -330)], 3, OUTL)
            ctx.save(); ctx.translate(170, -360); ctx.rotate(0.18)
            rrect(-70, -36, 140, 72, 12); fill_stroke((1, 0.97, 0.85), lw=5); circle(-50, 0, 7, (1, 1, 1), OUTL, 3)
            txt(tg_, 10, 2, 40, (0.85, 0.15, 0.2)); ctx.restore()
    elif item == "teddy":
        tb = (0.72, 0.5, 0.3)
        for s_ in (-1, 1): circle(s_ * 26, -108, 14, tb, OUTL, 3)
        ellipse(0, -40, 32, 38, tb, OUTL, 4); circle(0, -92, 30, tb, OUTL, 4)
        ellipse(0, -84, 13, 10, (0.92, 0.8, 0.62)); circle(0, -88, 4, OUTL)
        circle(-10, -98, 3.5, OUTL); circle(10, -98, 3.5, OUTL)
        ctx.new_path(); ctx.move_to(-14, -66); ctx.line_to(0, -58); ctx.line_to(14, -66); ctx.line_to(14, -54); ctx.line_to(0, -60); ctx.line_to(-14, -54); ctx.close_path()
        col((0.3, 0.55, 0.95)); ctx.fill()
    elif item == "big_check":
        ctx.save(); ctx.rotate(-0.05)
        rrect(-150, -20, 300, 150, 8); fill_stroke((0.94, 0.98, 0.92), (0.15, 0.4, 0.2), 6)
        rrect(-140, -10, 280, 130, 4); col((0.15, 0.4, 0.2)); ctx.set_line_width(2); ctx.stroke()
        txt("PAY TO: SUNNY HILLS SCHOOL", 0, 14, 17, (0.15, 0.4, 0.2))
        txt("$100,000", 0, 58, 50, (0.1, 0.3, 0.15))
        txt("FOR: A NEW PLAYGROUND", 0, 100, 16, (0.15, 0.4, 0.2))
        ctx.restore()
    elif item == "lemonade":
        rrect(-20, -72, 40, 64, 6); fill_stroke((0.88, 0.96, 1.0), lw=4)
        ctx.new_path(); ctx.rectangle(-16, -52, 32, 42); col((1, 0.88, 0.25)); ctx.fill()
        line([(6, -50), (16, -100)], 6, (1, 0.35, 0.45))
        ctx.new_path(); ctx.arc(-14, -70, 14, math.pi * 0.5, math.pi * 1.5); fill_stroke((1, 0.95, 0.4), (0.85, 0.7, 0.1), 3)
    elif item in ("smartphone", "phone_call"):
        ctx.save(); ctx.rotate(-0.12)
        rrect(-30, -112, 60, 108, 10); fill_stroke((0.15, 0.15, 0.2), lw=4)
        rrect(-24, -104, 48, 90, 6); col((0.55, 0.8, 1.0) if item == "smartphone" else (0.95, 0.9, 0.8)); ctx.fill()
        if item == "phone_call":
            circle(0, -66, 18, (1, 0.84, 0.72), OUTL, 2.5)
            ctx.new_path(); ctx.arc(0, -70, 19, math.pi * 1.05, math.pi * 1.95); col((0.85, 0.85, 0.88)); ctx.set_line_width(6); ctx.stroke()
            circle(-6, -68, 2.5, OUTL); circle(6, -68, 2.5, OUTL); arc_line(0, -62, 6, 0.3, math.pi - 0.3, 2, OUTL)
            ctx.new_path(); ctx.rectangle(-16, -46, 32, 22); col((0.3, 0.45, 0.7)); ctx.fill()
            circle(14, -26, 5, (0.9, 0.25, 0.25))
        else:
            for k_ in range(3):
                for j_ in range(3): rrect(-18 + j_ * 13, -96 + k_ * 16, 10, 10, 3); col((1, 1, 1), 0.85); ctx.fill()
        ctx.restore()
    elif item in ("ball", "soccer_ball"):
        rot_ = tt * 8
        circle(0, -30, 30, (1, 1, 1), OUTL, 4)
        ctx.save(); ctx.translate(0, -30); ctx.rotate(rot_)
        ctx.new_path()
        for k_ in range(5): ctx.line_to(math.cos(k_ * 1.2566) * 11, math.sin(k_ * 1.2566) * 11)
        ctx.close_path(); col(OUTL); ctx.fill()
        for k_ in range(5):
            a_ = k_ * 1.2566; ctx.new_path(); ctx.arc(math.cos(a_) * 27, math.sin(a_) * 27, 7, 0, 2 * math.pi); col(OUTL); ctx.fill()
        ctx.restore()
    elif item == "soccer_goal":
        for k_ in range(9): line([(-150 + k_ * 37.5, -300), (-120 + k_ * 34, -20)], 2, (0.85, 0.85, 0.85))
        for k_ in range(7): line([(-150, -300 + k_ * 45), (150, -300 + k_ * 45)], 2, (0.85, 0.85, 0.85))
        line([(-150, 0), (-150, -300), (150, -300), (150, 0)], 14, OUTL); line([(-150, 0), (-150, -300), (150, -300), (150, 0)], 8, (1, 1, 1))
    elif item in ("sandcastle", "sandcastle_big", "sandcastle_broken"):
        sand, dk = (0.93, 0.78, 0.5), (0.78, 0.6, 0.35)
        if item == "sandcastle_broken":
            for (dx, dy, rx, ry) in ((-90, -20, 80, 30), (20, -28, 90, 40), (110, -18, 60, 26), (-20, -60, 50, 30), (60, -70, 30, 22)):
                ellipse(dx, dy, rx, ry, sand, OUTL, 4)
            for (dx, dy) in ((-60, -30), (40, -50), (100, -20)): circle(dx, dy, 5, dk)
            ctx.save(); ctx.translate(150, -40); ctx.rotate(1.2); line([(0, 0), (0, -70)], 4, (0.4, 0.3, 0.2))
            ctx.new_path(); ctx.move_to(0, -70); ctx.line_to(36, -58); ctx.line_to(0, -46); ctx.close_path(); col((0.95, 0.3, 0.35)); ctx.fill(); ctx.restore()
        else:
            big = item == "sandcastle_big"; sc_ = 1.35 if big else 1.0
            ctx.save(); ctx.scale(sc_, sc_)
            rrect(-150, -90, 300, 90, 6); fill_stroke(sand, lw=4)
            for k_ in range(6): ctx.rectangle(-150 + k_ * 56, -110, 30, 22); fill_stroke(sand, lw=3)
            for tx_, th_ in ((-110, 150), (110, 150), (0, 210)):
                rrect(tx_ - 38, -th_, 76, th_ - 80, 6); fill_stroke(sand, lw=4)
                for k_ in range(3): ctx.rectangle(tx_ - 38 + k_ * 28, -th_ - 18, 18, 20); fill_stroke(sand, lw=3)
                rrect(tx_ - 12, -th_ + 30, 24, 34, 12); col(dk); ctx.fill()
            rrect(-28, -64, 56, 64, 28); col(dk); ctx.fill()
            line([(0, -228), (0, -300)], 4, (0.4, 0.3, 0.2))
            ctx.new_path(); ctx.move_to(0, -300); ctx.line_to(46, -286); ctx.line_to(0, -272); ctx.close_path(); col((0.95, 0.3, 0.35)); ctx.fill()
            if big:
                for (sx_, sy_, c_) in ((-120, -40, (1, 0.6, 0.65)), (-60, -30, (1, 1, 1)), (60, -30, (1, 0.8, 0.5)), (120, -40, (0.7, 0.85, 1)), (0, -150, (1, 0.6, 0.65))):
                    ctx.new_path(); ctx.arc(sx_, sy_, 12, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(c_, lw=3)
                line([(110, -150), (110, -200)], 3, (0.4, 0.3, 0.2))
                ctx.new_path(); ctx.move_to(110, -200); ctx.line_to(140, -192); ctx.line_to(110, -184); ctx.close_path(); col((0.3, 0.6, 0.95)); ctx.fill()
            ctx.restore()
    elif item == "beach_ball":
        rot_ = tt * 10
        ctx.save(); ctx.translate(0, -40); ctx.rotate(rot_)
        for k_, c_ in enumerate(((0.95, 0.3, 0.35), (1, 1, 1), (0.3, 0.6, 0.95), (1, 1, 1), (1, 0.85, 0.2), (1, 1, 1))):
            ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, 40, k_ * math.pi / 3, (k_ + 1) * math.pi / 3); ctx.close_path(); col(c_); ctx.fill()
        circle(0, 0, 40, None, OUTL, 4); circle(0, 0, 8, (1, 1, 1), OUTL, 3)
        ctx.restore()
    elif item == "ribbon":
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(s_ * 8, -40); ctx.line_to(s_ * 26, 10); ctx.line_to(s_ * 14, 0); ctx.line_to(s_ * 4, 14); ctx.close_path(); fill_stroke((0.25, 0.45, 0.9), lw=3)
        ctx.new_path()
        for k_ in range(16):
            a_ = k_ / 16 * 2 * math.pi; r_ = 40 if k_ % 2 else 32
            ctx.line_to(math.cos(a_) * r_, -60 + math.sin(a_) * r_)
        ctx.close_path(); fill_stroke((0.3, 0.55, 0.95), lw=3)
        circle(0, -60, 22, (1, 0.85, 0.25), OUTL, 3); txt("1", 0, -60, 26, OUTL)
    elif item == "umbrella":
        line([(0, 0), (0, -270)], 7, (0.35, 0.25, 0.2))
        arc_line(-16, 0, 16, 0, math.pi, 7, (0.35, 0.25, 0.2))
        ctx.new_path(); ctx.arc(0, -270, 155, math.pi, 2 * math.pi)
        ctx.line_to(155, -270)
        for k_ in range(5):
            cx_ = 155 - 31 - k_ * 62; ctx.arc_negative(cx_, -270, 31, 0, math.pi)
        ctx.close_path(); fill_stroke((0.95, 0.35, 0.5), lw=6)
        for k_ in (-93, -31, 31, 93):
            ctx.new_path(); ctx.move_to(0, -425); ctx.curve_to(k_ * 0.5, -400, k_ * 0.9, -330, k_, -270); col(OUTL); ctx.set_line_width(3); ctx.stroke()
        circle(0, -428, 9, (0.35, 0.25, 0.2), OUTL, 3)
    elif item == "umbrella_closed":
        ctx.save(); ctx.rotate(0.35)
        line([(0, 10), (0, -190)], 6, (0.35, 0.25, 0.2))
        ctx.new_path(); ctx.move_to(0, -200); ctx.line_to(26, -60); ctx.line_to(-26, -60); ctx.close_path(); fill_stroke((0.95, 0.35, 0.5), lw=5)
        arc_line(-14, 10, 14, 0, math.pi, 6, (0.35, 0.25, 0.2))
        ctx.restore()
    elif item == "bus_stop":
        line([(0, 0), (0, -560)], 14, (0.5, 0.52, 0.58))
        rrect(-90, -640, 180, 110, 16); fill_stroke((0.2, 0.5, 0.9), lw=6)
        txt("BUS", 0, -606, 46, (1, 1, 1)); txt("STOP", 0, -556, 34, (1, 1, 1))
    elif item == "kite":
        kite_shape(-10, -75, 0.9, -0.15, tt)
    elif item in ("tree_kite", "tree"):
        round_tree(0, 0, 1.8, (0.32, 0.66, 0.32))
        if item == "tree_kite": kite_shape(70, -600, 1.0, 0.5, tt, stuck=True)
    elif item == "translate_phone":
        ctx.save(); ctx.rotate(-0.1)
        rrect(-34, -120, 68, 118, 10); fill_stroke((0.15, 0.15, 0.2), lw=4); rrect(-28, -112, 56, 96, 6); col((1, 1, 1)); ctx.fill()
        txt("AMIGO", 0, -88, 17, (0.2, 0.45, 0.9)); line([(-16, -72), (16, -72)], 2, (0.6, 0.6, 0.6)); txt("FRIEND", 0, -54, 15, NAVY)
        ctx.restore()
    elif item == "lost_poster":
        ctx.save(); ctx.rotate(-0.08)
        rrect(-70, -170, 140, 160, 6); fill_stroke((1, 1, 0.96), lw=5)
        txt("LOST DOG", 0, -150, 26, (0.85, 0.15, 0.2))
        ellipse(8, -100, 34, 20, (0.93, 0.74, 0.45), OUTL, 3); circle(-30, -112, 17, (0.93, 0.74, 0.45), OUTL, 3); circle(-36, -114, 3, OUTL)
        ellipse(-18, -122, 8, 12, (0.6, 0.38, 0.2), OUTL, 2)
        txt("REWARD $100", 0, -55, 20, (0.15, 0.45, 0.2)); txt("Call Joe", 0, -30, 17, NAVY)
        ctx.restore()
    elif item == "money":
        ctx.save(); ctx.rotate(-0.2); rrect(-36, -40, 72, 40, 4); fill_stroke((0.55, 0.85, 0.55), lw=4); txt("$", 0, -20, 28, (0.15, 0.45, 0.2)); ctx.restore()
    elif item in ("paper", "paper_soggy"):
        ctx.save(); ctx.rotate(-0.2)
        ctx.new_path(); ctx.move_to(-34, -80); ctx.line_to(34, -80); ctx.line_to(34, -6)
        if item == "paper_soggy":
            for k_ in range(5): ctx.line_to(34 - k_ * 14, -6 + (8 if k_ % 2 else -4))
        else: ctx.line_to(-34, -6)
        ctx.close_path(); fill_stroke((1, 1, 0.97) if item == "paper" else (0.92, 0.95, 0.88), lw=4)
        for k_ in range(4): line([(-24, -66 + k_ * 14), (22, -66 + k_ * 14)], 3, (0.55, 0.65, 0.9))
        if item == "paper_soggy":
            for (dx, dy) in ((-14, -30), (10, -50), (20, -18)): ellipse(dx, dy, 6, 9, (0.6, 0.8, 1.0), a=0.8)
        ctx.restore()
    elif item == "coconut":
        circle(0, -30, 36, (0.55, 0.35, 0.18), OUTL, 4)
        for (dx, dy) in ((-12, -40), (4, -46), (14, -32)): circle(dx, dy, 4, (0.3, 0.18, 0.08))
        line([(10, -60), (26, -100)], 7, (1, 0.35, 0.5)); line([(26, -100), (40, -104)], 7, (1, 0.35, 0.5))
    elif item == "ball":
        circle(0, -22, 30, (0.95, 0.3, 0.35), OUTL, 4)
        arc_line(0, -22, 30, math.pi * 0.15, math.pi * 0.85, 6, (1, 1, 1))
    elif item == "snowball":
        circle(0, -10, 26, (1, 1, 1), (0.55, 0.65, 0.85), 4)
    ctx.restore()

def emo_at(who, tt):
    e, since = "normal", 0
    for (a, v) in emos[who]:
        if tt >= a: e, since = v, a
    return e, since

def zoom_at(tt):
    cur = zooms[0][1:]
    for z in zooms[1:]:
        if tt >= z[0]:
            k = 1.0 if z[0] in CUTS else ease((tt - z[0]) / 0.8); cur = tuple(lerp(p, q, k) for p, q in zip(cur, z[1:]))
    return cur

def scene_at(tt):
    s = scenes[0][1]
    for (a, b) in scenes:
        if tt >= a: s = b
    return s

for ln in lines:
    hop = SR // FPS; c = ln["clip"]; n = len(c) // hop + 1
    env = np.nan_to_num(np.array([np.sqrt(np.mean(c[i * hop:(i + 1) * hop] ** 2) + 1e-9) if len(c[i * hop:(i + 1) * hop]) else 0.0 for i in range(n)]))
    ln["env"] = np.clip(env / (env.max() + 1e-9) * 1.3, 0, 1)

def speaking(who, tt):
    for ln in lines:
        if ln["who"] == who and ln["t0"] <= tt < ln["t1"]:
            return ln["env"][min(int((tt - ln["t0"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

if "--export" in sys.argv:
    import json
    exp = dict(fps=FPS, dur=DUR,
               lines=[dict(t0=l["t0"], t1=l["t1"], who=l["who"], kind=l["kind"], emo=l["emo"], env=[float(v) for v in l["env"]]) for l in lines],
               emos={k: sorted(v, key=lambda e: e[0]) for k, v in emos.items()}, props=props, zooms=zooms, scenes=scenes,
               moves=moves, focus=sorted(focus, key=lambda e: e[0]), sfx=sfx,
               cast={k: dict(x=v["x"], facing=v.get("facing", 1)) for k, v in CAST.items()},
               cast3d=getattr(ep, "CAST3D", {}), finish_x=getattr(ep, "FINISH_X", 3450), world=getattr(ep, "WORLD3D", "field"), faces={k: sorted(v) for k, v in faces.items()},
               gate_x=getattr(ep, "GATE_X", 1560))
    json.dump(exp, open(sys.argv[sys.argv.index("--export") + 1], "w"))
    print("exported timeline"); sys.exit(0)

# ------------------------------------------------------------------ audio
N = int((DUR + 0.5) * SR); audio = np.zeros(N)
def add(sig, at, vol=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: audio[i:j] += sig[:j - i] * vol

def bell(f, length=1.0, decay=0.35, vol=0.05):
    tt = np.arange(int(length * SR)) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / 0.08) + 0.2 * np.sin(2 * np.pi * f * 2 * tt)
    return s * np.exp(-tt / decay) * np.minimum(1, tt / 0.003) * vol

for ln in lines: add(ln["clip"], ln["t0"])
# cozy winter music: bell melody + soft bass + sleigh shimmer
mel = [0, 4, 7, 9, 7, 4, 2, 4, 0, 4, 7, 12, 9, 7, 4, 2]
bass = [0, 0, -3, -3, -7, -7, -5, -5]
beat = 0.3; k = 0; tm = 0.0
stop = end_t or DUR
rng = np.random.default_rng(3)
def mode_at(lst, tt):
    m_ = lst[0][1]
    for (a_, v_) in lst:
        if tt >= a_: m_ = v_
    return m_
KEYS = [0, 5, -3, 2]
MVOL = 0.75 if LANDSCAPE else 1.0
while tm < stop:
    md = mode_at(musics, tm)
    tr = KEYS[sum(1 for (a_, _) in chapters if a_ <= tm) % 4]
    if md == "normal":
        if k % 2 == 0: add(bell(523.25 * 2 ** ((mel[(k // 2) % 16] + tr) / 12), 0.9, 0.3, 0.035 * MVOL), tm)
        if k % 4 == 0: add(bell(130.8 * 2 ** ((bass[(k // 4) % 8] + tr) / 12), 1.4, 0.6, 0.06 * MVOL), tm)
        nl = int(0.06 * SR); sh = rng.normal(0, 1, nl); sh = np.diff(sh, prepend=0) * np.exp(-np.arange(nl) / SR / 0.02)
        add(sh, tm, (0.012 if k % 2 else 0.02) * MVOL)
    elif md == "comedy":
        def pluck_(f, dur=0.25, dec=0.07, vol=0.05):
            t_ = np.arange(int(dur * SR)) / SR
            return (np.sin(2 * np.pi * f * t_) + 0.4 * np.sin(4 * np.pi * f * t_) + 0.15 * np.sin(6 * np.pi * f * t_)) * np.exp(-t_ / dec) * np.minimum(1, t_ / 0.003) * vol
        prog = [0, 0, 5, 5, 7, 7, 0, 0]; root = 130.8 * 2 ** (prog[(k // 8) % 8] / 12)
        if k % 2 == 0: add(pluck_(root / 2 if k % 4 == 0 else root * 0.75, 0.3, 0.1, 0.11), tm)
        else:
            for m_ in (1.25, 1.5, 2.0): add(pluck_(root * m_ * 2, 0.15, 0.04, 0.025), tm)
        cm = [0, 4, 7, 4, 9, 7, 4, 2, 0, 2, 4, 7, 12, 9, 7, 4]
        if k % 2 == 0 and (k // 2) % 8 not in (3, 7): add(pluck_(root * 4 * 2 ** (cm[(k // 2) % 16] / 12), 0.2, 0.05, 0.03), tm)
        nl = int(0.03 * SR); add(rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.006), tm, 0.02)
    elif md == "battle":
        if k % 2 == 0:
            tt_ = np.arange(int(0.3 * SR)) / SR
            add(np.sin(2 * np.pi * (45 + 90 * np.exp(-tt_ / 0.03)) * tt_) * np.exp(-tt_ / 0.12) * 0.45, tm)
        if k % 4 == 2:
            nl = int(0.18 * SR); add(rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.05) * 0.18, tm)
        if k % 8 in (5, 7):
            tt_ = np.arange(int(0.25 * SR)) / SR; add(np.sin(2 * np.pi * 110 * tt_) * np.exp(-tt_ / 0.08) * 0.2, tm)
        bl = [41.2, 41.2, 49.0, 36.7][(k // 8) % 4]
        if k % 2 == 0:
            tt_ = np.arange(int(0.28 * SR)) / SR; add(np.tanh(np.sin(2 * np.pi * bl * tt_) * 3) * np.exp(-tt_ / 0.2) * 0.12, tm)
        if k % 16 == 0: add(bell(bl * 4, 4.0, 1.5, 0.04), tm); add(bell(bl * 6, 4.0, 1.5, 0.025), tm)
    elif md == "tense":
        nl = int(0.03 * SR); tick = rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.004)
        add(tick, tm, 0.10 if k % 2 == 0 else 0.05)
        if k % 4 == 0:
            tt_ = np.arange(int(0.35 * SR)) / SR
            add(np.sin(2 * np.pi * 55 * tt_ * (1 - tt_ * 0.6)) * np.exp(-tt_ / 0.12) * 0.35, tm)
        if k % 16 == 0: add(bell(146.8 * 2 ** ([0, -2, 1, -1][(k // 16) % 4] / 12), 4.5, 1.6, 0.05), tm)
    elif md == "warm":
        def wpl_(f, dur=0.9, dec=0.35, vol=0.05):
            t_ = np.arange(int(dur * SR)) / SR
            return (np.sin(2 * np.pi * f * t_) + 0.3 * np.sin(4 * np.pi * f * t_)) * np.exp(-t_ / dec) * np.minimum(1, t_ / 0.004) * vol
        prog = [0, 7, 9, 5]; root = 196.0 * 2 ** (prog[(k // 8) % 4] / 12)
        arp = [1, 1.25 if prog[(k // 8) % 4] != 9 else 1.2, 1.5, 2, 1.5, 1.25 if prog[(k // 8) % 4] != 9 else 1.2, 1.5, 2]
        add(wpl_(root * arp[k % 8], 0.9, 0.3, 0.035 * MVOL), tm)
        if k % 8 == 0: add(wpl_(root / 2, 2.4, 0.9, 0.07 * MVOL), tm)
        if k % 16 == 4: add(bell(root * 4, 1.2, 0.5, 0.012 * MVOL), tm)
    elif md == "dance":
        st_ = k % 8
        if st_ in (0, 3, 5):
            tt_ = np.arange(int(0.25 * SR)) / SR; add(np.sin(2 * np.pi * (48 + 110 * np.exp(-tt_ / 0.025)) * tt_) * np.exp(-tt_ / 0.11) * 0.5, tm)
        if st_ in (2, 6):
            nl = int(0.2 * SR); sn = rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.06); tt_ = np.arange(nl) / SR
            add(sn * 0.2 + np.sin(2 * np.pi * 190 * tt_) * np.exp(-tt_ / 0.04) * 0.15, tm)
        nl = int(0.04 * SR); hh_ = np.diff(rng.normal(0, 1, nl), prepend=0) * np.exp(-np.arange(nl) / SR / 0.01)
        add(hh_, tm, 0.03); add(hh_, tm + beat / 2, 0.015)
        bl_ = [55.0, 55.0, 65.4, 49.0][(k // 8) % 4] * (2 if st_ in (3, 7) else 1)
        if st_ in (0, 3, 4, 7):
            tt_ = np.arange(int(0.26 * SR)) / SR; add(np.tanh(np.sin(2 * np.pi * bl_ * tt_) * 2.5) * np.exp(-tt_ / 0.15) * 0.13, tm)
        if st_ == 4 and (k // 8) % 2 == 1:
            tt_ = np.arange(int(0.18 * SR)) / SR; add(np.sin(2 * np.pi * (900 - 2500 * tt_) * tt_) * np.exp(-tt_ / 0.06) * 0.05, tm)   # scratch-ish
    elif md == "spooky":
        if k % 4 == 0: add(bell(110 * 2 ** ([0, 1, -2, -1][(k // 4) % 4] / 12), 2.0, 0.9, 0.06), tm)
        if k % 8 == 6: add(bell(880 * 2 ** ([0, 3, 6][(k // 8) % 3] / 12), 1.0, 0.5, 0.018), tm)
    k += 1; tm += beat
for i_, (a_, md) in enumerate(weathers):
    if md == "rain":
        b_ = weathers[i_ + 1][0] if i_ + 1 < len(weathers) else stop
        nl = int((b_ - a_) * SR)
        rn = np.diff(rng.normal(0, 1, nl), prepend=0) * 0.5 + np.convolve(rng.normal(0, 1, nl), np.ones(6) / 6, "same")
        rn *= np.minimum(1, np.arange(nl) / SR / 0.8) * np.minimum(1, (nl - np.arange(nl)) / SR / 0.8)
        add(rn, a_, 0.06)
        for _ in range(int((b_ - a_) * 6)):
            st_ = a_ + rng.uniform(0, b_ - a_); dl = int(0.02 * SR)
            add(rng.normal(0, 1, dl) * np.exp(-np.arange(dl) / SR / 0.004), st_, 0.08)
    if md != "blizzard": continue
    b_ = weathers[i_ + 1][0] if i_ + 1 < len(weathers) else stop
    nl = int((b_ - a_) * SR)
    wn = np.convolve(rng.normal(0, 1, nl), np.ones(300) / 300, "same") * 6
    wn *= (0.6 + 0.4 * np.sin(np.arange(nl) / SR * 1.3)) * np.minimum(1, np.arange(nl) / SR / 1.0) * np.minimum(1, (nl - np.arange(nl)) / SR / 1.0)
    add(wn, a_, 0.25)
for (st, kind) in sfx:
    if kind == "crash":
        nl = int(0.5 * SR); add(rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.08) * 0.35, st)
        for i, f in enumerate((2637, 3136, 2349, 3520, 2794)): add(bell(f, 0.5, 0.15, 0.05), st + 0.05 + i * 0.06)
    if kind in ("punch", "punch_big"):
        big_ = kind == "punch_big"
        nl = int(0.12 * SR); wh = np.convolve(rng.normal(0, 1, nl), np.ones(10) / 10, "same") * np.sin(np.linspace(0, np.pi, nl))
        add(wh, st - 0.1, 0.35)
        tt_ = np.arange(int(0.35 * SR)) / SR
        add(np.sin(2 * np.pi * (60 + 120 * np.exp(-tt_ / 0.02)) * tt_) * np.exp(-tt_ / (0.12 if big_ else 0.07)), st, 0.9 if big_ else 0.7)
        cl = int(0.05 * SR); add(rng.normal(0, 1, cl) * np.exp(-np.arange(cl) / SR / 0.008), st, 0.45)
    if kind == "snap":
        for q_ in range(2):
            cl = int(0.03 * SR); add(np.diff(rng.normal(0, 1, cl), prepend=0) * np.exp(-np.arange(cl) / SR / 0.006), st + q_ * 0.05, 0.5)
    if kind == "thunder":
        nl = int(2.2 * SR); tt_ = np.arange(nl) / SR
        rum = np.convolve(rng.normal(0, 1, nl), np.ones(120) / 120, "same") * 9
        add(rum * np.exp(-tt_ / 0.8) * np.minimum(1, tt_ / 0.03) * 0.35, st)
        cl = int(0.12 * SR); add(rng.normal(0, 1, cl) * np.exp(-np.arange(cl) / SR / 0.03) * 0.5, st)
    if kind == "quack":
        for q_ in range(3):
            tt_ = np.arange(int(0.22 * SR)) / SR
            f_ = 620 - 260 * tt_ / 0.22
            sw = np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 1300 * tt_))
            add(sw * np.minimum(1, tt_ / 0.01) * np.exp(-tt_ / 0.12) * 0.16, st + q_ * 0.32)
    if kind == "boom":
        tt_ = np.arange(int(1.2 * SR)) / SR
        add(np.sin(2 * np.pi * (40 + 80 * np.exp(-tt_ / 0.08)) * tt_) * np.exp(-tt_ / 0.35) * 0.7, st)
        add(rng.normal(0, 1, len(tt_)) * np.exp(-tt_ / 0.05) * 0.2, st)
    if kind == "rewind":
        tt_ = np.arange(int(0.9 * SR)) / SR
        f_ = 1400 * np.exp(-tt_ * 2.2) + 200
        add(np.sin(2 * np.pi * np.cumsum(f_) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * tt_))) * 0.1, st)
        add(np.convolve(rng.normal(0, 1, len(tt_)), np.ones(12) / 12, "same") * np.sin(np.pi * tt_ / 0.9) * 0.25, st)
    if kind == "applause":
        nl = int(3.2 * SR); clap = np.zeros(nl)
        for _ in range(900):
            i0 = int(rng.uniform(0, nl - 800)); clap[i0:i0 + 600] += rng.normal(0, 1, 600) * np.exp(-np.arange(600) / 90) * rng.uniform(0.3, 1)
        clap *= np.minimum(1, np.arange(nl) / SR / 0.4) * np.minimum(1, (nl - np.arange(nl)) / SR / 1.0)
        add(np.diff(clap, prepend=0) * 0.05, st)
    if kind == "ring":
        for i, f in enumerate([1318.5, 1568, 1318.5, 1568, 1318.5, 1568, 2093, 1568] * 2):
            add(bell(f, 0.18, 0.06, 0.07), st + i * 0.12)
    if kind == "scream":                    # long shrill wail (SCP-096 style)
        tt_ = np.arange(int(1.6 * SR)) / SR
        fr = 620 + 520 * np.minimum(1, tt_ / 0.5) + 45 * np.sin(2 * np.pi * 7 * tt_)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
        nz = np.diff(rng.normal(0, 1, len(tt_)), prepend=0) * 0.6
        env = np.minimum(1, tt_ / 0.05) * np.minimum(1, (1.6 - tt_) / 0.4)
        add((sig * 0.6 + nz) * env * 0.09, st)
    if kind == "clang":       # metal hit: inharmonic partials + click
        tt_ = np.arange(int(0.9 * SR)) / SR
        sig = sum(np.sin(2 * np.pi * f_ * tt_) * np.exp(-tt_ / d_) * g_ for f_, d_, g_ in ((523, 0.35, 1), (1187, 0.22, 0.7), (1931, 0.15, 0.5), (2788, 0.08, 0.4), (3610, 0.05, 0.3)))
        add(sig * 0.12 + np.convolve(rng.normal(0, 1, len(tt_)), np.ones(3) / 3, "same") * np.exp(-tt_ / 0.01) * 0.5, st)
    if kind == "roar":        # big monster roar: low saw + filtered noise, tremolo
        tt_ = np.arange(int(1.5 * SR)) / SR
        f_ = 72 + 18 * np.sin(tt_ * 5) - 20 * tt_
        saw = 2 * ((np.cumsum(f_) / SR) % 1) - 1
        nz = np.convolve(rng.normal(0, 1, len(tt_)), np.ones(40) / 40, "same") * 4
        env = np.minimum(1, tt_ / 0.12) * np.minimum(1, (1.5 - tt_) / 0.5) * (0.75 + 0.25 * np.sin(tt_ * 2 * np.pi * 11))
        add(np.tanh((saw * 0.7 + nz) * 1.8) * env * 0.3, st)
    if kind == "hooves":                   # a galloping horse coming closer (~2.6 s)
        for k_ in range(18):
            t0_ = k_ * 0.145 + (0.05 if k_ % 3 == 1 else 0.0); v_ = 0.25 + 0.75 * k_ / 17
            tt_ = np.arange(int(0.09 * SR)) / SR
            sig = (np.sin(2 * np.pi * (95 - 300 * tt_) * tt_) * 0.8 + rng.normal(0, 1, len(tt_)) * 0.35) * np.exp(-tt_ / 0.022)
            add(sig * 0.5 * v_, st + t0_)
    if kind == "growl":
        tt_ = np.arange(int(1.0 * SR)) / SR
        add(np.sin(2 * np.pi * (55 + 25 * np.sin(tt_ * 9)) * tt_) * (0.5 + 0.5 * np.sin(tt_ * 23)) * np.exp(-tt_ / 0.6) * 0.35, st)
    if kind == "splat":
        nl = int(0.25 * SR); add(np.convolve(rng.normal(0, 1, nl), np.ones(20) / 20, "same") * np.exp(-np.arange(nl) / SR / 0.05) * 0.8, st)
    if kind == "creak":
        tt_ = np.arange(int(0.9 * SR)) / SR
        f_ = 180 + 120 * np.sin(tt_ * 7) + 60 * tt_
        add(np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)) * (0.5 + 0.5 * np.sin(tt_ * 90)) * np.exp(-tt_ / 0.5) * 0.05, st)
    if kind == "laugh":
        for i in range(14):
            f0 = rng.uniform(300, 520); tt_ = np.arange(int(0.11 * SR)) / SR
            add(np.sin(2 * np.pi * f0 * tt_) * np.sin(np.pi * tt_ / 0.11) * 0.05, st + i * 0.12 + rng.uniform(0, 0.04))
    if kind in ("silbon", "silbon_far"):                     # do-re-mi-fa-sol-la-si, a breathy human whistle with glides
        far_ = kind == "silbon_far"; notes_ = [1047, 1175, 1319, 1397, 1568, 1760, 1976]; nd_ = 0.27
        nl = int((len(notes_) * nd_ + 0.5) * SR); tt_ = np.arange(nl) / SR
        idx_ = np.minimum(len(notes_) - 1, (tt_ / nd_).astype(int)); fr_ = np.array(notes_, float)[idx_]
        fr_ = np.convolve(fr_, np.ones(int(0.04 * SR)) / int(0.04 * SR), "same"); fr_[-int(0.5 * SR):] *= np.linspace(1, 0.94, int(0.5 * SR))
        fr_ *= 1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt_)
        ph_ = 2 * np.pi * np.cumsum(fr_) / SR
        env_ = np.minimum(1, tt_ / 0.05) * np.minimum(1, (tt_[-1] - tt_) / 0.35) * (0.75 + 0.25 * np.abs(np.sin(np.pi * tt_ / nd_)))
        wv_ = np.sin(ph_) + 0.08 * np.sin(2 * ph_) + 0.05 * rng.normal(0, 1, nl) * np.sin(ph_)
        wv_ *= env_
        if far_:
            wv_ = np.convolve(wv_, np.ones(8) / 8, "same") * 0.45
            for dl_, g_ in ((0.17, 0.35), (0.34, 0.18), (0.52, 0.09)): add(wv_ * g_, st + dl_, 0.1)
        add(wv_, st, 0.1 if far_ else 0.16)
    if kind == "wail":                                           # ghostly woman's wail: a gliding "aaay" with vibrato
        nl = int(2.4 * SR); tt_ = np.arange(nl) / SR
        f0 = 520 + 260 * np.sin(np.pi * np.minimum(1, tt_ / 1.6)) - 120 * np.maximum(0, tt_ - 1.6); f0 = f0 * (1 + 0.025 * np.sin(2 * np.pi * 6 * tt_))
        ph_ = 2 * np.pi * np.cumsum(f0) / SR
        wv_ = sum(np.sin(ph_ * h) * a for h, a in ((1, 1.0), (2, 0.5), (3, 0.35), (4, 0.15), (5, 0.08)))
        env_ = np.minimum(1, tt_ / 0.25) * np.minimum(1, (tt_[-1] - tt_) / 0.6)
        wv_ = wv_ * env_ + rng.normal(0, 1, nl) * 0.04 * env_
        for dl_, g_ in ((0.0, 1.0), (0.21, 0.4), (0.43, 0.2)): add(wv_ * g_, st + dl_, 0.07)
    if kind == "splash":
        nl = int(0.9 * SR); tt_ = np.arange(nl) / SR; nz_ = rng.normal(0, 1, nl)
        nz_ = np.convolve(nz_, np.ones(6) / 6, "same"); add(nz_ * np.exp(-tt_ / 0.25) * 0.5, st)
        for i in range(10):
            dl = int(0.03 * SR); x_ = np.arange(dl) / SR; add(np.sin(2 * np.pi * rng.uniform(500, 1400) * x_) * np.exp(-x_ / 0.01) * 0.15, st + rng.uniform(0.1, 0.8))
    if kind == "bones":                                          # dry bones rattling in a sack
        for i in range(16):
            dl = int(0.025 * SR); t0_ = st + rng.uniform(0, 0.7); f_ = rng.uniform(700, 1600); x_ = np.arange(dl) / SR
            add(np.sin(2 * np.pi * f_ * x_) * np.exp(-x_ / 0.006) * 0.25 + rng.normal(0, 1, dl) * np.exp(-x_ / 0.003) * 0.12, t0_)
    if kind == "hiss":                                           # reptile hiss
        nl = int(0.8 * SR); tt_ = np.arange(nl) / SR; nz_ = np.diff(rng.normal(0, 1, nl + 1))
        add(nz_ * np.minimum(1, tt_ / 0.05) * np.exp(-np.maximum(0, tt_ - 0.4) / 0.15) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * tt_)) * 0.18, st)
    if kind == "whistle":
        tt_ = np.arange(int(0.7 * SR)) / SR
        add(np.sin(2 * np.pi * 2900 * tt_ + 6 * np.sin(2 * np.pi * 35 * tt_)) * np.minimum(1, tt_ / 0.02) * np.exp(-np.maximum(0, tt_ - 0.5) / 0.05) * 0.12, st)
    if kind == "thud":
        tt_ = np.arange(int(0.4 * SR)) / SR
        add(np.sin(2 * np.pi * 70 * tt_ * (1 - tt_)) * np.exp(-tt_ / 0.08) * 0.6, st)
        add(rng.normal(0, 1, len(tt_)) * np.exp(-tt_ / 0.03) * 0.15, st)
    if kind == "beep":
        tt_ = np.arange(int(0.25 * SR)) / SR; add(np.sin(2 * np.pi * 880 * tt_) * np.exp(-tt_ / 0.15) * 0.15, st)
    if kind == "beep_go":
        tt_ = np.arange(int(0.6 * SR)) / SR; add(np.sin(2 * np.pi * 1320 * tt_) * np.exp(-tt_ / 0.3) * 0.18, st)
    if kind == "glitch":                   # digital stutter (blocky game lag)
        for k_ in range(9):
            tt_ = np.arange(int(0.06 * SR)) / SR; fq_ = rng.choice([180, 330, 660, 990, 1500])
            add(np.sign(np.sin(2 * np.pi * fq_ * tt_)) * 0.07 + rng.normal(0, 1, len(tt_)) * 0.03, st + k_ * 0.065)
    if kind == "click":
        tt_ = np.arange(int(0.05 * SR)) / SR; add(np.sin(2 * np.pi * 2400 * tt_) * np.exp(-tt_ / 0.008) * 0.25, st)
    if kind == "buzz":
        tt_ = np.arange(int(0.45 * SR)) / SR
        add(np.sign(np.sin(2 * np.pi * 110 * tt_)) * np.exp(-tt_ / 0.25) * 0.10, st)
    if kind == "fireworks":                # New Year: rising whistles, bangs and crackle, ~3 s
        for k_, (t_, f_) in enumerate(((0.0, 900), (0.55, 1100), (1.1, 800), (1.6, 1000))):
            tt_ = np.arange(int(0.45 * SR)) / SR; ph_ = 2 * np.pi * np.cumsum(f_ + 900 * tt_ / 0.45) / SR
            add(np.sin(ph_) * np.minimum(1, tt_ / 0.05) * 0.035, st + t_)
            tb_ = np.arange(int(0.6 * SR)) / SR; add(rng.normal(0, 1, len(tb_)) * np.exp(-tb_ / 0.09) * 0.16 + np.sin(2 * np.pi * 60 * tb_) * np.exp(-tb_ / 0.12) * 0.2, st + t_ + 0.45)
            for c_ in range(14):
                tc_ = np.arange(int(0.02 * SR)) / SR; add(rng.normal(0, 1, len(tc_)) * np.exp(-tc_ / 0.004) * 0.07, st + t_ + 0.6 + rng.uniform(0, 0.7))
    if kind == "cricket":                  # awkward silence: chirp chirp
        for k_ in range(3):
            tt_ = np.arange(int(0.12 * SR)) / SR
            add(np.sin(2 * np.pi * 4300 * tt_) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 40 * tt_))) * np.exp(-tt_ / 0.08) * 0.06, st + k_ * 0.38)
    if kind == "bark":                     # small dog: woof woof
        for k_ in range(2):
            tt_ = np.arange(int(0.16 * SR)) / SR; f_ = 620 - 900 * tt_
            sig = (np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)) * 0.5 + rng.normal(0, 1, len(tt_)) * 0.5) * np.exp(-tt_ / 0.05) * np.minimum(1, tt_ / 0.01)
            add(sig * 0.12, st + k_ * 0.24)
    if kind in ("shrink", "grow"):         # cartoon slide whistle down / up, ~0.7 s
        tt_ = np.arange(int(0.7 * SR)) / SR; k_ = tt_ / 0.7
        f_ = (1400 - 1000 * k_ ** 0.8) if kind == "shrink" else (420 + 1100 * k_ ** 1.2)
        ph_ = 2 * np.pi * np.cumsum(f_ * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt_))) / SR
        add(np.sin(ph_) * np.minimum(1, tt_ / 0.03) * np.minimum(1, (0.7 - tt_) / 0.08) * 0.09, st)
    if kind == "liebell":                  # big golden bell over a liar's head: DING-DONG
        add(bell(784, 1.6, 0.7, 0.10), st); add(bell(587.3, 1.8, 0.8, 0.10), st + 0.28)
    if kind == "bell":
        add(bell(1318.5, 1.0, 0.35, 0.07), st); add(bell(1568, 1.0, 0.35, 0.06), st + 0.12)
    if kind == "schoolbell":                # electric school bell, ~2.2 s
        tt_ = np.arange(int(2.2 * SR)) / SR
        sig = (np.sin(2 * np.pi * 1046 * tt_) + 0.5 * np.sin(2 * np.pi * 2093 * tt_) + 0.3 * np.sin(2 * np.pi * 1568 * tt_))
        sig *= (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 24 * tt_))) * np.minimum(1, tt_ / 0.03) * np.minimum(1, (2.2 - tt_) / 0.15)
        add(sig * 0.05, st)
    if kind == "doorbell":
        add(bell(659.25, 1.2, 0.5, 0.12), st); add(bell(523.25, 1.5, 0.6, 0.12), st + 0.45)
    if kind == "whoosh":
        nl = int(0.35 * SR); xw = np.convolve(rng.normal(0, 1, nl), np.ones(25) / 25, "same")
        add(xw * np.sin(np.linspace(0, np.pi, nl)) * 0.5, st)
    if kind in ("musicbox", "musicbox_short"):     # "Twinkle, Twinkle, Little Star" (public domain) on a tiny comb
        seq = [(0, 1), (0, 1), (7, 1), (7, 1), (9, 1), (9, 1), (7, 2), (5, 1), (5, 1), (4, 1), (4, 1), (2, 1), (2, 1), (0, 2)]
        if kind == "musicbox_short": seq = seq[:7]
        tq = 0.0
        for (semi, ln_) in seq:
            add(bell(1046.5 * 2 ** (semi / 12), 1.3, 0.55, 0.06), st + tq); add(bell(2093 * 2 ** (semi / 12), 0.6, 0.2, 0.012), st + tq)
            tq += 0.34 * ln_
    if kind == "munch":
        for q_ in range(5):
            nl = int(0.07 * SR); add(np.convolve(rng.normal(0, 1, nl), np.ones(4) / 4, "same") * np.exp(-np.arange(nl) / SR / 0.02), st + q_ * 0.16, 0.35)
    if kind == "magic":
        for i, semi in enumerate([0, 4, 7, 12, 16, 19, 24]):
            add(bell(783.99 * 2 ** (semi / 12), 1.2, 0.4, 0.06), st + i * 0.07)
for f0 in fades:
    nl = int(0.8 * SR); x = np.convolve(rng.normal(0, 1, nl), np.ones(40) / 40, "same")
    add(x * np.sin(np.linspace(0, np.pi, nl)) * 0.3, f0)
for ln in lines:
    if ln["kind"] == "say": add(bell(1400, 0.15, 0.03, 0.05), ln["t0"] - 0.05)
for (a, b, x0, x1) in [m for w_, mv in moves.items() if CAST.get(w_, {}).get("kind") != "object" for m in mv]:
    for st in np.arange(a, b, 0.27):
        nl = int(0.08 * SR); add(np.convolve(rng.normal(0, 1, nl), np.ones(8) / 8, "same") * np.exp(-np.arange(nl) / SR / 0.025), st, 0.15)
if hope_t:
    for i, semi in enumerate([0, 4, 7, 12]):
        add(bell(261.63 * 2 ** (semi / 12), 2.5, 0.9, 0.08), hope_t + i * 0.09)
for row_ in spins:
    t0_, d_, p0_, pend = spin_params(row_)
    last = math.floor(p0_ + 0.5)
    for k_ in range(1, int(d_ * 500) + 1):
        tt_ = t0_ + k_ / 500
        cur = math.floor(spin_pos(row_, tt_) + 0.5)
        if cur != last:
            nl = int(0.025 * SR); add(rng.normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.004), tt_, 0.18)
            add(bell(2400, 0.05, 0.01, 0.05), tt_); last = cur
    te_ = t0_ + d_
    tt_ = np.arange(int(1.0 * SR)) / SR
    add(np.sin(2 * np.pi * (45 + 90 * np.exp(-tt_ / 0.06)) * tt_) * np.exp(-tt_ / 0.3) * 0.6, te_)
    for i_, f_ in enumerate((784, 988, 1175)): add(bell(f_, 1.0, 0.35, 0.07), te_ + i_ * 0.05)
audio = np.tanh(audio * 1.1) * 0.9
with wave.open(OUT + ".wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((audio * 32767).astype(np.int16).tobytes())
if chapters:
    with open(OUT + ".chapters.txt", "w") as cf:
        for i_, (a_, title_) in enumerate(chapters):
            a_ = 0 if i_ == 0 else a_
            cf.write(f"{int(a_ // 60)}:{int(a_ % 60):02d} {title_}\n")
if "--audio" in sys.argv:
    print("audio done"); sys.exit(0)

# ------------------------------------------------------------------ drawing helpers
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)

def col(c, a=1.0): ctx.set_source_rgba(*c, a)
def circle(x, y, r, fill=None, stroke=None, lw=6, a=1.0):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill: col(fill, a); ctx.fill_preserve() if stroke else ctx.fill()
    if stroke: col(stroke, a); ctx.set_line_width(lw); ctx.stroke()
def ellipse(x, y, rx, ry, fill=None, stroke=None, lw=5, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    if fill: col(fill, a); ctx.fill_preserve() if stroke else ctx.fill()
    if stroke: col(stroke, a); ctx.set_line_width(lw); ctx.stroke()
def line(pts, lw=6, c=OUTL, a=1.0):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    col(c, a); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
def limb(pts, lw, c):
    line(pts, lw + 10, OUTL); line(pts, lw, c)
def rrect(x, y, w, h, r):
    r = min(r, w / 2, h / 2); ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
def fill_stroke(fill, stroke=OUTL, lw=6):
    col(fill); ctx.fill_preserve(); col(stroke); ctx.set_line_width(lw); ctx.stroke()
def arc_line(x, y, r, a0, a1, lw=6, c=OUTL):
    ctx.new_path(); ctx.arc(x, y, r, a0, a1); col(c); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
def star(x, y, r, c, a=1.0, rot=0):
    ctx.new_path()
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.35; ang = rot + i * math.pi / 4
        ctx.line_to(x + math.cos(ang) * rr, y + math.sin(ang) * rr)
    ctx.close_path(); col(c, a); ctx.fill()

def txt(s, cx_, cy_, size, rgb=(1, 1, 1), stroke=0, scol=NAVY, alpha=1.0, anchor="c"):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    x0 = cx_ - tw / 2 - xb if anchor == "c" else cx_ - tw - xb if anchor == "r" else cx_ - xb
    ctx.new_path(); ctx.move_to(x0, cy_ - th / 2 - yb); ctx.text_path(s)
    if stroke: col(scol, alpha); ctx.set_line_width(stroke); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    col(rgb, alpha); ctx.fill()
def text_w(s, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    return ctx.text_extents(s)[4]

# ------------------------------------------------------------------ backgrounds
random.seed(5)
STARS = [(random.uniform(0, W), random.uniform(300, 1100), random.uniform(2, 5), random.uniform(0, 6)) for _ in range(60)]
FLAKES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(40, 110), random.uniform(3, 8), random.uniform(0, 6)) for _ in range(80)]
CLOUDS = [(150, 620, 1.0), (650, 520, 0.8), (1000, 820, 0.9)]

def cloud(x, y, s, a=1.0):
    for dx, dy, r in ((0, 0, 60), (55, -25, 55), (110, 0, 58), (50, 20, 55)):
        circle(x + dx * s, y + dy * s, r * s, (1, 1, 1), a=a)

def pine(x, y, s, night):
    g = (0.12, 0.42, 0.3) if not night else (0.08, 0.25, 0.22)
    ctx.rectangle(x - 14 * s, y - 40 * s, 28 * s, 50 * s); fill_stroke((0.45, 0.28, 0.15), lw=4)
    for i, (w_, h_) in enumerate(((150, 150), (120, 130), (90, 110))):
        yy = y - 40 * s - i * 90 * s
        ctx.new_path(); ctx.move_to(x - w_ * s, yy); ctx.line_to(x, yy - h_ * s * 1.3); ctx.line_to(x + w_ * s, yy); ctx.close_path()
        fill_stroke(g, lw=5)
        ctx.new_path(); ctx.move_to(x - w_ * s * 0.35, yy - h_ * s * 0.85); ctx.line_to(x, yy - h_ * s * 1.3); ctx.line_to(x + w_ * s * 0.35, yy - h_ * s * 0.85)
        ctx.curve_to(x + 10, yy - h_ * s * 0.7, x - 10, yy - h_ * s * 0.9, x - w_ * s * 0.35, yy - h_ * s * 0.85); col((1, 1, 1)); ctx.fill()

def house(night, tt, x0=60):
    y0, w_, h_ = 1000, 380, 330
    ctx.rectangle(x0, y0, w_, h_); fill_stroke((0.96, 0.62, 0.48) if not night else (0.55, 0.35, 0.35), lw=6)
    ctx.new_path(); ctx.move_to(x0 - 40, y0 + 10); ctx.line_to(x0 + w_ / 2, y0 - 190); ctx.line_to(x0 + w_ + 40, y0 + 10); ctx.close_path()
    fill_stroke((0.75, 0.2, 0.25) if not night else (0.45, 0.12, 0.18), lw=6)
    ctx.new_path(); ctx.move_to(x0 - 40, y0 + 10); ctx.line_to(x0 + w_ / 2, y0 - 190); ctx.line_to(x0 + w_ + 40, y0 + 10)
    ctx.line_to(x0 + w_ + 10, y0 - 10); ctx.line_to(x0 + w_ / 2, y0 - 160); ctx.line_to(x0 - 10, y0 - 10); ctx.close_path(); col((1, 1, 1)); ctx.fill()
    for wx in (x0 + 40, x0 + 230):
        if night:
            g = cairo.RadialGradient(wx + 55, y0 + 110, 10, wx + 55, y0 + 110, 160)
            g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.5); g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
            ctx.set_source(g); ctx.arc(wx + 55, y0 + 110, 160, 0, 2 * math.pi); ctx.fill()
        rrect(wx, y0 + 50, 110, 110, 10); fill_stroke((1, 0.86, 0.45) if night else (0.7, 0.88, 1), lw=6)
        line([(wx + 55, y0 + 50), (wx + 55, y0 + 160)], 5); line([(wx, y0 + 105), (wx + 110, y0 + 105)], 5)
    rrect(x0 + 150, y0 + 180, 80, 150, 12); fill_stroke((0.45, 0.25, 0.15), lw=6)
    circle(x0 + 212, y0 + 260, 7, (1, 0.8, 0.3))
    if night:  # string lights
        cols = [(1, 0.25, 0.3), (0.3, 0.9, 0.4), (1, 0.85, 0.2), (0.3, 0.6, 1)]
        for i in range(12):
            k = i / 11; lx = lerp(x0 - 30, x0 + w_ / 2, k * 2) if k <= 0.5 else lerp(x0 + w_ / 2, x0 + w_ + 30, (k - 0.5) * 2)
            ly = lerp(y0 + 5, y0 - 185, k * 2) if k <= 0.5 else lerp(y0 - 185, y0 + 5, (k - 0.5) * 2)
            on = (int(tt * 3) + i) % 3 != 0
            c = cols[i % 4]
            if on: circle(lx, ly + 12, 22, c, a=0.3)
            circle(lx, ly + 12, 9, c if on else tuple(v * 0.4 for v in c))

def room_plant(tt):
    tx = 1000
    ctx.new_path(); ctx.move_to(tx - 70, 1270); ctx.line_to(tx + 70, 1270); ctx.line_to(tx + 52, 1380); ctx.line_to(tx - 52, 1380); ctx.close_path()
    fill_stroke((0.85, 0.45, 0.3), lw=5); rrect(tx - 80, 1256, 160, 26, 8); fill_stroke((0.75, 0.38, 0.25), lw=4)
    for k_, (a_, l_) in enumerate(((-1.2, 230), (-0.7, 280), (-0.2, 300), (0.3, 270), (0.8, 220), (-1.6, 170), (1.3, 180))):
        sw_ = math.sin(tt * 1.2 + k_) * 0.03
        ctx.save(); ctx.translate(tx, 1262); ctx.rotate(a_ * 0.75 + sw_)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-40, -l_ * 0.4, -30, -l_ * 0.8, 0, -l_); ctx.curve_to(30, -l_ * 0.8, 40, -l_ * 0.4, 0, 0)
        fill_stroke((0.25, 0.6, 0.32) if k_ % 2 else (0.3, 0.68, 0.38), lw=4); line([(0, -10), (0, -l_ + 20)], 3, (0.2, 0.45, 0.25))
        ctx.restore()
    lx = 830                                   # floor lamp
    line([(lx, 1380), (lx, 980)], 10, (0.3, 0.25, 0.22)); ellipse(lx, 1380, 50, 12, (0.3, 0.25, 0.22))
    ctx.new_path(); ctx.move_to(lx - 70, 1000); ctx.line_to(lx + 70, 1000); ctx.line_to(lx + 45, 900); ctx.line_to(lx - 45, 900); ctx.close_path()
    fill_stroke((1, 0.9, 0.6), lw=5)
    g_ = cairo.RadialGradient(lx, 960, 20, lx, 960, 220); g_.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.25); g_.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(g_); ctx.arc(lx, 960, 220, 0, 2 * math.pi); ctx.fill()

def draw_room(tt, night=False):
    g = cairo.LinearGradient(0, 300, 0, 1400); g.add_color_stop_rgb(0, 0.98, 0.88, 0.72); g.add_color_stop_rgb(1, 0.95, 0.8, 0.62)
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    for i in range(-480, W + 500, 110): ctx.rectangle(i, 0, 8, 1380); col((0.93, 0.78, 0.6)); ctx.fill()
    # window with falling snow
    wx, wy, ww, wh = 380, 600, 320, 330
    ctx.save(); rrect(wx, wy, ww, wh, 12); ctx.clip()
    if night:                                 # clear night sky, no snow
        ctx.rectangle(wx, wy, ww, wh); col((0.07, 0.09, 0.24)); ctx.fill()
        for (sx_, sy_, r_, ph_) in STARS[:14]: circle(wx + sx_ * ww / W, wy + (sy_ - 300) * wh / 800, r_ * 0.7, (1, 1, 0.9), a=0.6 + 0.4 * math.sin(tt * 2 + ph_))
        circle(wx + ww * 0.72, wy + wh * 0.28, 38, (1, 0.97, 0.85)); circle(wx + ww * 0.72 + 16, wy + wh * 0.28 - 10, 34, (0.07, 0.09, 0.24))
    elif getattr(ep, "ROOM_SNOW", True):
        ctx.rectangle(wx, wy, ww, wh); col((0.12, 0.16, 0.38)); ctx.fill()
        for (fx_, fy_, sp, r, ph) in FLAKES[:30]:
            circle(wx + fx_ * ww / W, wy + (fy_ + sp * tt) % wh, r * 0.7, (1, 1, 1))
        ctx.rectangle(wx, wy + wh - 50, ww, 50); col((0.85, 0.9, 1)); ctx.fill()
    else:                                     # sunny morning outside, no snow
        ctx.rectangle(wx, wy, ww, wh); col((0.62, 0.84, 1.0)); ctx.fill()
        circle(wx + ww * 0.75, wy + wh * 0.3, 40, (1, 0.9, 0.4)); cloud(wx + 40, wy + 90, 0.5)
        ctx.rectangle(wx, wy + wh - 70, ww, 70); col((0.45, 0.75, 0.4)); ctx.fill()
    ctx.restore()
    rrect(wx, wy, ww, wh, 12); col(OUTL); ctx.set_line_width(12); ctx.stroke()
    line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 8); line([(wx, wy + wh / 2), (wx + ww, wy + wh / 2)], 8)
    for s_ in (-1, 1):
        cx_ = wx - 40 if s_ < 0 else wx + ww + 40
        ctx.new_path(); ctx.move_to(cx_ - 45, wy - 40); ctx.line_to(cx_ + 45, wy - 40)
        ctx.curve_to(cx_ + 20, wy + 150, cx_ + 50, wy + 300, cx_ + 40, wy + wh + 40); ctx.line_to(cx_ - 40, wy + wh + 40)
        ctx.curve_to(cx_ - 50, wy + 300, cx_ - 20, wy + 150, cx_ - 45, wy - 40); fill_stroke((0.8, 0.2, 0.25), lw=5)
    rrect(wx - 110, wy - 55, ww + 220, 22, 10); fill_stroke((0.55, 0.32, 0.18), lw=4)
    # floor + rug
    ctx.rectangle(-500, 1380, W + 1000, H); col((0.66, 0.42, 0.26)); ctx.fill()
    for i in range(-500, W + 500, 150): line([(i, 1380), (i - 60, H + 400)], 4, (0.56, 0.34, 0.2))
    line([(-500, 1380), (W + 500, 1380)], 10, (0.45, 0.28, 0.16))
    ellipse(560, 1590, 470, 80, (0.75, 0.25, 0.3), (0.55, 0.15, 0.2), 6); ellipse(560, 1590, 400, 60, None, (1, 0.85, 0.4), 4)
    # fireplace
    rrect(-60, 1020, 300, 360, 10); fill_stroke((0.7, 0.32, 0.25), lw=6)
    for r_ in range(1040, 1380, 40):
        for c_ in range(-60 + (20 if (r_ // 40) % 2 else 0), 240, 80): ctx.rectangle(c_, r_, 76, 36); col((0.78, 0.38, 0.3)); ctx.fill()
    rrect(-80, 1000, 340, 40, 10); fill_stroke((0.5, 0.3, 0.2), lw=5)
    rrect(10, 1150, 160, 230, 70); fill_stroke((0.15, 0.1, 0.1), lw=5)
    for i, (dx, h_) in enumerate(((60, 120), (90, 160), (125, 110))):
        f = 1 + 0.15 * math.sin(tt * 14 + i * 2)
        ctx.new_path(); ctx.move_to(dx - 30, 1370); ctx.curve_to(dx - 30, 1370 - h_ * f * 0.6, dx, 1370 - h_ * f, dx, 1370 - h_ * f)
        ctx.curve_to(dx, 1370 - h_ * f, dx + 30, 1370 - h_ * f * 0.6, dx + 30, 1370); ctx.close_path(); col((1, 0.55, 0.15)); ctx.fill()
        ellipse(dx, 1345, 14, 30 * f, (1, 0.9, 0.4))
    if not getattr(ep, "ROOM_XMAS", True):    # all-year room: plant + floor lamp instead of the tree and stockings
        room_plant(tt)
    else:
        for i, c in enumerate(((0.9, 0.2, 0.25), (0.2, 0.6, 0.35))):
            sx_ = 40 + i * 110
            ctx.new_path(); ctx.move_to(sx_, 1040); ctx.line_to(sx_ + 45, 1040); ctx.line_to(sx_ + 45, 1110); ctx.line_to(sx_ + 70, 1130)
            ctx.line_to(sx_ + 55, 1160); ctx.line_to(sx_, 1130); ctx.close_path(); fill_stroke(c, lw=4)
            rrect(sx_ - 4, 1036, 53, 22, 6); fill_stroke((1, 1, 1), lw=4)
        # christmas tree
        tx = 990
        ctx.rectangle(tx - 25, 1300, 50, 80); fill_stroke((0.45, 0.28, 0.15), lw=4)
        for i, (w_, y_) in enumerate(((210, 1320), (170, 1170), (125, 1030))):
            ctx.new_path(); ctx.move_to(tx - w_, y_); ctx.line_to(tx, y_ - 230); ctx.line_to(tx + w_, y_); ctx.close_path(); fill_stroke((0.12, 0.5, 0.3), lw=5)
        cols = [(1, 0.25, 0.3), (1, 0.85, 0.2), (0.3, 0.6, 1), (0.9, 0.4, 0.9)]
        for i, (dx, dy) in enumerate(((-120, 1280), (-40, 1250), (60, 1290), (130, 1270), (-80, 1130), (20, 1110), (90, 1140), (-40, 990), (40, 980), (0, 900))):
            c = cols[i % 4]; on = (int(tt * 3) + i) % 3 != 0
            if on: circle(tx + dx, dy, 24, c, a=0.3)
            circle(tx + dx, dy, 13, c if on else tuple(v * 0.5 for v in c), OUTL, 3)
        star(tx, 800, 50, (1, 0.85, 0.2), 1.0, -math.pi / 2); star(tx, 800, 50, (1, 0.85, 0.2), 0.4, tt)
        for (gx, c) in ((860, (0.3, 0.6, 1)), (1080, (0.95, 0.4, 0.6))):
            rrect(gx - 45, 1300, 90, 80, 6); fill_stroke(c, lw=4); ctx.rectangle(gx - 7, 1300, 14, 80); col((1, 1, 1)); ctx.fill()
    if LANDSCAPE:
        rrect(1230, 900, 230, 480, 8); fill_stroke((0.55, 0.32, 0.18), lw=6)
        for r_ in range(4):
            yy = 960 + r_ * 110
            ctx.rectangle(1240, yy + 70, 210, 12); col((0.4, 0.22, 0.12)); ctx.fill()
            for b_ in range(6):
                c = [(0.9, 0.3, 0.3), (0.3, 0.6, 0.9), (0.95, 0.8, 0.3), (0.4, 0.75, 0.45)][(b_ + r_) % 4]
                ctx.rectangle(1250 + b_ * 32, yy + 70 - (60 + (b_ * 7) % 15), 26, 60 + (b_ * 7) % 15); fill_stroke(c, lw=2)
    # picture frame
    rrect(780, 560, 150, 120, 6); fill_stroke((1, 0.95, 0.85), (0.55, 0.32, 0.18), 10)
    ellipse(830, 640, 30, 18, (0.4, 0.75, 0.4)); circle(890, 600, 14, (1, 0.8, 0.3))

def draw_rink(tt):
    g = cairo.LinearGradient(0, 300, 0, 1300); g.add_color_stop_rgb(0, 0.05, 0.07, 0.2); g.add_color_stop_rgb(1, 0.22, 0.25, 0.5)
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    for (sx, sy, r, ph) in STARS: star(sx, sy, r * (1.6 + 0.6 * math.sin(tt * 3 + ph)), (1, 1, 0.85), 0.9)
    circle(140, 760, 55, (1, 0.97, 0.82)); circle(165, 748, 48, (0.12, 0.15, 0.35))
    # big christmas tree behind the rink
    tx = 940
    for i, (w_, y_) in enumerate(((230, 1250), (185, 1090), (135, 940))):
        ctx.new_path(); ctx.move_to(tx - w_, y_); ctx.line_to(tx, y_ - 250); ctx.line_to(tx + w_, y_); ctx.close_path(); fill_stroke((0.1, 0.42, 0.28), lw=5)
    cols = [(1, 0.25, 0.3), (1, 0.85, 0.2), (0.3, 0.6, 1), (0.9, 0.4, 0.9)]
    for i in range(16):
        dx = ((i * 73) % 300) - 150; dy = 1220 - (i * 37) % 420
        c = cols[i % 4]; on = (int(tt * 3) + i) % 3 != 0
        if on: circle(tx + dx * (1 - (1220 - dy) / 600), dy, 22, c, a=0.3)
        circle(tx + dx * (1 - (1220 - dy) / 600), dy, 11, c if on else tuple(v * 0.5 for v in c))
    star(tx, 700, 55, (1, 0.85, 0.2), 1.0, -math.pi / 2)
    # light strings
    for k_ in range(2):
        y0 = 760 + k_ * 70
        for i in range(14):
            px = -40 + i * 90; py = y0 + math.sin(i / 13 * math.pi) * 60
            c = cols[(i + k_) % 4]; on = (int(tt * 4) + i + k_) % 2 == 0
            if on: circle(px, py, 18, c, a=0.35)
            circle(px, py, 8, c if on else tuple(v * 0.5 for v in c))
    # boards
    for i in range(-2, 14):
        ctx.rectangle(i * 100, 1230, 100, 110); col((0.95, 0.95, 1.0) if i % 2 else (0.85, 0.2, 0.3)); ctx.fill()
    line([(-500, 1230), (W + 500, 1230)], 10); line([(-500, 1340), (W + 500, 1340)], 6)
    # ice
    g2 = cairo.LinearGradient(0, 1340, 0, H); g2.add_color_stop_rgb(0, 0.75, 0.88, 1.0); g2.add_color_stop_rgb(1, 0.9, 0.97, 1.0)
    ctx.rectangle(-500, 1340, W + 1000, H + 500); ctx.set_source(g2); ctx.fill()
    for (sx, sy, rx) in ((200, 1720, 160), (760, 1650, 200), (500, 1860, 240)):
        ellipse(sx, sy, rx, 12, (1, 1, 1), a=0.6)
    for i in range(5): line([(100 + i * 230, 1700 + (i % 2) * 80), (220 + i * 230, 1690 + (i % 2) * 80)], 3, (1, 1, 1), 0.7)

def snow_window(wx, wy, ww, wh, tt, moon=True):
    ctx.save(); rrect(wx, wy, ww, wh, 12); ctx.clip()
    ctx.rectangle(wx, wy, ww, wh); col((0.12, 0.16, 0.38)); ctx.fill()
    if moon: circle(wx + ww * 0.72, wy + wh * 0.28, 34, (1, 0.97, 0.82))
    for (fx_, fy_, sp, r, ph) in FLAKES[:30]:
        circle(wx + (fx_ % W) * ww / W, wy + (fy_ + sp * tt) % wh, r * 0.7, (1, 1, 1))
    ctx.rectangle(wx, wy + wh - 40, ww, 40); col((0.85, 0.9, 1)); ctx.fill()
    ctx.restore()
    rrect(wx, wy, ww, wh, 12); col(OUTL); ctx.set_line_width(12); ctx.stroke()
    line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 8); line([(wx, wy + wh / 2), (wx + ww, wy + wh / 2)], 8)

def lamp(x, y, tt, c=(1, 0.85, 0.5)):
    line([(x, -500), (x, y)], 4, (0.15, 0.1, 0.1))
    g = cairo.RadialGradient(x, y + 40, 10, x, y + 40, 260)
    g.add_color_stop_rgba(0, *c, 0.45); g.add_color_stop_rgba(1, *c, 0)
    ctx.set_source(g); ctx.arc(x, y + 40, 260, 0, 2 * math.pi); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 50, y + 40); ctx.line_to(x - 20, y); ctx.line_to(x + 20, y); ctx.line_to(x + 50, y + 40); ctx.close_path()
    fill_stroke((0.2, 0.35, 0.3), lw=4); circle(x, y + 46, 12, (1, 0.95, 0.7))

def draw_shop(tt):
    g = cairo.LinearGradient(0, 400, 0, 1500); g.add_color_stop_rgb(0, 0.3, 0.18, 0.15); g.add_color_stop_rgb(1, 0.45, 0.28, 0.2)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    for i in range(-600, W + 600, 90): line([(i, 0), (i, 1500)], 3, (0.25, 0.15, 0.12))
    rrect(330, 680, 460, 95, 14); fill_stroke((0.15, 0.09, 0.08), (0.85, 0.65, 0.25), 6)
    txt("FROST & CO.", 560, 728, 56, (1, 0.85, 0.35))
    tints = [(0.75, 0.88, 1.0), (1, 0.85, 0.9), (0.85, 1, 0.85), (1, 0.95, 0.75)]
    for row, sy in enumerate((900, 1060, 1220)):
        for i, gx in enumerate(range(-560, W + 560, 120)):
            if 300 < gx < 820 and row == 0: continue
            tint = tints[(i + row) % 4]
            glow = 0.5 + 0.5 * math.sin(tt * 2 + i * 1.7 + row)
            if (i + row) % 5 == 0: circle(gx, sy - 40, 55, (1, 0.9, 0.5), a=0.25 * glow)
            rrect(gx - 26, sy - 14, 52, 16, 5); fill_stroke((0.45, 0.28, 0.15), lw=3)
            circle(gx, sy - 42, 32, tint, (0.6, 0.7, 0.9), 3)
            for j in range(4):
                a_ = tt * 1.2 + j * 1.6 + i
                circle(gx + math.cos(a_) * 18, sy - 46 + math.sin(a_ * 1.3) * 15, 2.5, (1, 1, 1))
        ctx.rectangle(-600, sy, W + 1200, 18); fill_stroke((0.55, 0.35, 0.2), lw=4)
    lamp(150, 560, tt); lamp(970, 560, tt)
    if LANDSCAPE: lamp(-250, 560, tt); lamp(1380, 560, tt)
    ctx.rectangle(-600, 1500, W + 1200, H + 600); col((0.4, 0.24, 0.16)); ctx.fill()
    for i in range(-600, W + 600, 140): line([(i, 1500), (i - 50, H + 500)], 4, (0.32, 0.19, 0.12))
    rrect(980, 1270, 520, 240, 10); fill_stroke((0.5, 0.3, 0.18), lw=6)
    rrect(960, 1250, 560, 34, 10); fill_stroke((0.62, 0.4, 0.24), lw=5)
    rrect(1030, 1180, 90, 70, 10); fill_stroke((0.85, 0.7, 0.3), lw=4)

def draw_bikeshop(tt):
    """Small-town bike shop: brick wall, bikes hanging on hooks, a sign, a counter with a cash register."""
    ctx.rectangle(-600, -600, W + 1200, H + 1200); col((0.93, 0.86, 0.74)); ctx.fill()
    for row, yy in enumerate(range(0, 1500, 60)):                       # brick pattern
        off = 0 if row % 2 == 0 else 55
        for xx in range(-660 + off, W + 600, 110):
            rrect(xx + 4, yy + 4, 102, 52, 6); col((0.86, 0.55, 0.42) if (xx // 110 + row) % 3 else (0.8, 0.5, 0.38)); ctx.fill()
    rrect(300, 740, 520, 110, 16); fill_stroke((0.18, 0.42, 0.62), (1, 1, 1), 7)
    txt("OLIVER'S BIKES", 560, 797, 58, (1, 0.9, 0.35), 5, (0.1, 0.2, 0.35))
    for k_ in range(-4, 9):                                              # bikes hanging on the wall
        bx_ = 140 + k_ * 300
        if 250 < bx_ < 870: continue
        line([(bx_, 820), (bx_, 870)], 6, (0.35, 0.35, 0.4))
        ctx.save(); ctx.translate(bx_, 1130); ctx.scale(0.55, 0.55)
        tints = [(0.2, 0.55, 0.9), (0.2, 0.7, 0.35), (1, 0.6, 0.15), (0.6, 0.3, 0.8)]
        draw_bike_color(tints[k_ % 4], tt); ctx.restore()
    rrect(330, 900, 460, 300, 10); fill_stroke((0.75, 0.9, 1.0), (1, 1, 1), 12)   # shop window
    for wx_ in (560,): line([(wx_, 900), (wx_, 1200)], 10, (1, 1, 1))
    ctx.new_path(); ctx.move_to(360, 940); ctx.line_to(420, 940); ctx.line_to(360, 1020); ctx.close_path(); col((1, 1, 1), 0.5); ctx.fill()
    txt("OPEN", 445, 1140, 40, (0.9, 0.2, 0.2), 4, (1, 1, 1))
    ctx.rectangle(-600, 1480, W + 1200, H + 600); col((0.55, 0.38, 0.26)); ctx.fill()
    for i in range(-600, W + 600, 160): line([(i, 1480), (i - 60, H + 500)], 4, (0.45, 0.3, 0.2))
    ctx.rectangle(-600, 1470, W + 1200, 18); col((0.4, 0.27, 0.18)); ctx.fill()
    rrect(1020, 1240, 560, 250, 10); fill_stroke((0.2, 0.45, 0.65), lw=6)   # counter
    rrect(1000, 1220, 600, 34, 10); fill_stroke((0.78, 0.58, 0.38), lw=5)
    rrect(1250, 1130, 150, 90, 10); fill_stroke((0.55, 0.58, 0.62), lw=5); rrect(1270, 1145, 110, 35, 5); fill_stroke((0.25, 0.6, 0.35), lw=3)
    txt("$", 1325, 1163, 26, (0.9, 1, 0.9))

def draw_bike_color(c, tt):
    """A plain bike in any colour, ground line at y=0 (for the bike shop wall)."""
    grey = (0.6, 0.62, 0.68)
    for cx_ in (-140, 150):
        circle(cx_, -85, 85, None, OUTL, 13); circle(cx_, -85, 75, None, grey, 3); circle(cx_, -85, 11, grey, OUTL, 3)
    rh, fh, bb, st, hd = (-140, -85), (150, -85), (-10, -80), (-60, -230), (110, -215)
    for a_, b_ in ((rh, bb), (rh, st), (bb, st), (st, hd), (bb, hd), (hd, fh)): line([a_, b_], 24, OUTL); line([a_, b_], 16, c)
    line([(hd[0] - 4, hd[1]), (hd[0] - 14, hd[1] - 60)], 12, OUTL); line([(hd[0] - 40, hd[1] - 62), (hd[0] + 20, hd[1] - 58)], 12, OUTL)
    ellipse(st[0] - 6, st[1] - 14, 42, 13, (0.2, 0.2, 0.25), OUTL, 4)

def draw_bedroom(tt):
    g = cairo.LinearGradient(0, 400, 0, 1450); g.add_color_stop_rgb(0, 0.16, 0.18, 0.36); g.add_color_stop_rgb(1, 0.24, 0.26, 0.48)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    for i in range(-600, W + 600, 120): ctx.rectangle(i, 0, 10, 1450); col((0.2, 0.22, 0.42)); ctx.fill()
    snow_window(330, 640, 340, 330, tt)
    rrect(-200, 700, 220, 300, 10); fill_stroke((0.95, 0.5, 0.3), lw=6)
    ctx.new_path(); ctx.move_to(-90, 760); ctx.line_to(-50, 900); ctx.line_to(-130, 900); ctx.close_path(); fill_stroke((1, 1, 1), lw=4)
    txt("SPACE", -90, 950, 34, (1, 1, 1))
    g2 = cairo.RadialGradient(820, 1170, 10, 820, 1170, 300)
    g2.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35); g2.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.set_source(g2); ctx.arc(820, 1170, 300, 0, 2 * math.pi); ctx.fill()
    ctx.rectangle(-600, 1450, W + 1200, H + 600); col((0.32, 0.28, 0.48)); ctx.fill()
    line([(-600, 1450), (W + 600, 1450)], 8, (0.2, 0.17, 0.32))
    rrect(740, 1260, 160, 190, 8); fill_stroke((0.6, 0.38, 0.22), lw=5)
    rrect(770, 1210, 100, 50, 8); fill_stroke((0.12, 0.12, 0.15), lw=4); txt("12:00", 820, 1236, 30, (1, 0.25, 0.25))
    ctx.new_path(); ctx.move_to(790, 1120); ctx.line_to(850, 1120); ctx.line_to(870, 1180); ctx.line_to(770, 1180); ctx.close_path(); fill_stroke((1, 0.9, 0.55), lw=4)
    rrect(960, 1180, 560, 120, 20); fill_stroke((0.55, 0.32, 0.2), lw=6)
    rrect(940, 1290, 600, 140, 16); fill_stroke((0.3, 0.5, 0.95), lw=6)
    for i in range(5): star(1010 + i * 110, 1360, 16, (1, 0.9, 0.4))
    rrect(980, 1230, 160, 70, 30); fill_stroke((1, 1, 1), lw=5)
    for lx in (950, 1520): line([(lx, 1430), (lx, 1470)], 14, (0.45, 0.25, 0.15))

def draw_globe_view(tt, tiny):
    ctx.rectangle(-600, -600, W + 1200, H + 1200); col((0.04, 0.04, 0.1)); ctx.fill()
    cx_, cy_, R = 560, 1170, 440
    g = cairo.RadialGradient(cx_, cy_, 100, cx_, cy_, 900); g.add_color_stop_rgba(0, 0.4, 0.5, 0.9, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(cx_, cy_, 900, 0, 2 * math.pi); ctx.fill()
    rrect(cx_ - 320, cy_ + R - 40, 640, 150, 30); fill_stroke((0.5, 0.3, 0.15), lw=8)
    ctx.save(); ctx.new_path(); ctx.arc(cx_, cy_, R, 0, 2 * math.pi); ctx.clip()
    g2 = cairo.LinearGradient(0, cy_ - R, 0, cy_ + R); g2.add_color_stop_rgb(0, 0.08, 0.1, 0.3); g2.add_color_stop_rgb(1, 0.3, 0.35, 0.62)
    ctx.rectangle(cx_ - R, cy_ - R, 2 * R, 2 * R); ctx.set_source(g2); ctx.fill()
    for (sx, sy, r, ph) in STARS[:25]: star(cx_ - R + (sx % (2 * R)), cy_ - R + (sy % R), r, (1, 1, 0.85), 0.8)
    ellipse(cx_, cy_ + R - 60, R + 60, 200, (0.9, 0.93, 1.0))
    for i, (hx_, hw, hh, c) in enumerate(((-300, 120, 120, (0.9, 0.5, 0.4)), (-150, 110, 150, (0.5, 0.6, 0.9)), (0, 150, 190, (0.95, 0.75, 0.4)), (170, 110, 130, (0.6, 0.85, 0.6)), (300, 100, 110, (0.9, 0.55, 0.7)))):
        bx_, by_ = cx_ + hx_, cy_ + 170
        ctx.rectangle(bx_ - hw / 2, by_ - hh, hw, hh); fill_stroke(c, lw=4)
        ctx.new_path(); ctx.move_to(bx_ - hw / 2 - 12, by_ - hh); ctx.line_to(bx_, by_ - hh - 60); ctx.line_to(bx_ + hw / 2 + 12, by_ - hh); ctx.close_path(); fill_stroke((1, 1, 1), lw=4)
        wsz = 56 if (tiny and hx_ == 0) else 26
        ctx.rectangle(bx_ - wsz / 2, by_ - hh + 30, wsz, wsz * (1.1 if wsz > 30 else 1)); fill_stroke((1, 0.85, 0.45), lw=3)
    if tiny:
        tx_, ty_ = cx_, cy_ + 170 - 190 + 30 + 58
        circle(tx_, ty_ - 6, 16, (0.62, 0.42, 0.3), OUTL, 3)
        ctx.new_path(); ctx.arc(tx_, ty_ - 12, 17, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke((0.2, 0.65, 0.4), lw=3)
        circle(tx_ - 5, ty_ - 4, 2.5, OUTL); circle(tx_ + 5, ty_ - 4, 2.5, OUTL)
        if (tt % 1.2) < 0.6: line([(tx_ + 18, ty_ + 14), (tx_ + 26, ty_ - 4)], 4, (1, 0.6, 0.15))
    for i in range(70):
        a_ = tt * 0.6 + i * 0.37; rr = (i * 53) % R
        circle(cx_ + math.cos(a_ + i) * rr * 0.9, cy_ - R + ((i * 97 + tt * (30 + i % 20)) % (2 * R)), 3 + i % 4, (1, 1, 1), a=0.9)
    ctx.restore()
    circle(cx_, cy_, R, None, (0.75, 0.85, 1.0), 10)
    arc_line(cx_ - 120, cy_ - 140, 280, math.pi * 1.1, math.pi * 1.45, 16, (1, 1, 1))

def draw_class_flat(tt):
    ctx.rectangle(-700, -700, W + 1400, H + 1400); col((0.96, 0.9, 0.78)); ctx.fill()
    for i in range(-700, W + 700, 46): ctx.rectangle(i, 0, 18, 1120); col((0.93, 0.86, 0.73)); ctx.fill()
    ctx.rectangle(-700, 1120, W + 1400, 200); col((0.47, 0.64, 0.57)); ctx.fill()
    line([(-700, 1120), (W + 700, 1120)], 7, TO); ctx.rectangle(-700, 1112, W + 1400, 10); col((0.8, 0.6, 0.38)); ctx.fill()
    # world map
    ctx.new_path(); ctx.rectangle(-160, 380, 420, 270); t_fill((1, 1, 1), 6)
    ctx.new_path(); ctx.rectangle(-140, 398, 380, 234); col((0.62, 0.82, 0.95)); ctx.fill()
    for (cx_, cy_, rx, ry) in ((-60, 470, 70, 42), (10, 560, 32, 50), (130, 460, 60, 35), (160, 540, 38, 46), (200, 600, 26, 18)):
        ctx.new_path(); ctx.save(); ctx.translate(cx_, cy_); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); t_fill((0.5, 0.78, 0.45), 4)
    # alphabet poster
    ctx.new_path(); ctx.rectangle(400, 340, 270, 330); t_fill((1, 0.93, 0.6), 6)
    rows_ = ["ABCDEF", "GHIJKL", "MNOPQR", "STUVWX", "YZ !?"]
    cols_ = [(0.85, 0.25, 0.2), (0.2, 0.45, 0.85), (0.3, 0.6, 0.3), (0.85, 0.5, 0.15), (0.55, 0.3, 0.7)]
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(46)
    for i_, r_ in enumerate(rows_):
        w_ = ctx.text_extents(r_)[4]; ctx.move_to(535 - w_ / 2, 400 + i_ * 60); ctx.text_path(r_); col(cols_[i_]); ctx.fill()
    # window with trees
    ctx.new_path(); ctx.rectangle(820, 330, 330, 470); t_fill((1, 1, 1), 6)
    ctx.save(); ctx.new_path(); ctx.rectangle(838, 348, 294, 434); ctx.clip()
    col((0.65, 0.86, 0.97)); ctx.paint()
    for (cx_, cy_, r_) in ((900, 560, 120), (1060, 470, 110), (980, 700, 90)): circle(cx_, cy_, r_, (0.45, 0.72, 0.38), TO, 5)
    ctx.restore()
    line([(985, 348), (985, 782)], 10, (1, 1, 1)); line([(838, 565), (1132, 565)], 10, (1, 1, 1))
    ctx.new_path(); ctx.rectangle(805, 800, 360, 26); t_fill((1, 1, 1), 5)
    # clock
    circle(330, 240, 50, (1, 1, 1), TO, 7); line([(330, 240), (330, 205)], 6, TO); line([(330, 240), (356, 250)], 6, TO)
    # floor
    ctx.rectangle(-700, 1320, W + 1400, H + 1400); col((0.79, 0.57, 0.36)); ctx.fill()
    line([(-700, 1320), (W + 700, 1320)], 7, TO)
    for i in range(-700, W + 700, 150): line([(i, 1320), (i - 140 + (i - 540) * 0.35, H + 600)], 4, (0.68, 0.47, 0.28))

def draw_classroom_c(tt, door_open=False):
    ctx.rectangle(-600, -600, W + 1200, H + 1200); col((0.98, 0.9, 0.74)); ctx.fill()
    for i in range(-600, W + 600, 70): ctx.rectangle(i, 0, 30, 1080); col((0.96, 0.87, 0.7)); ctx.fill()
    ctx.rectangle(-600, 1080, W + 1200, 300); col((0.55, 0.75, 0.68)); ctx.fill()
    line([(-600, 1080), (W + 600, 1080)], 8, (0.45, 0.62, 0.55))
    # window with summer trees
    rrect(-30, 560, 220, 380, 10); fill_stroke((0.6, 0.85, 1.0), lw=10)
    circle(60, 800, 90, (0.35, 0.7, 0.35)); circle(140, 700, 60, (0.4, 0.75, 0.4))
    circle(20, 630, 28, (1, 0.9, 0.4))
    line([(80, 560), (80, 940)], 8); line([(-30, 750), (190, 750)], 8)
    # chalkboard
    ctx.save(); ctx.translate(90, 0)
    rrect(150, 590, 640, 360, 12); fill_stroke((0.2, 0.38, 0.3), (0.5, 0.32, 0.18), 18)
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for (txt_, y_, sz) in (("HOMEWORK DUE", 690, 54), ("TODAY!", 760, 60)):
        ctx.set_font_size(sz); w_ = ctx.text_extents(txt_)[4]; ctx.move_to(470 - w_ / 2, y_); ctx.text_path(txt_); col((0.95, 0.95, 0.9)); ctx.fill()
    ctx.set_font_size(42); ctx.move_to(200, 880); ctx.text_path("7 x 8 = ?"); col((0.95, 0.95, 0.9)); ctx.fill()
    ctx.new_path(); ctx.move_to(560, 900); ctx.line_to(640, 820); ctx.line_to(720, 900); ctx.close_path(); col((0.95, 0.95, 0.9)); ctx.set_line_width(5); ctx.stroke()
    rrect(420, 950, 120, 14, 4); fill_stroke((0.6, 0.4, 0.2), lw=3)
    circle(470, 470, 52, (1, 1, 1), OUTL, 7); line([(470, 470), (470, 435)], 6); line([(470, 470), (495, 482)], 6)
    ctx.restore()
    # door (right)
    dx0, dy0 = 905, 820
    rrect(dx0 - 10, dy0 - 10, 220, 570, 6); fill_stroke((0.55, 0.36, 0.2), lw=6)
    if door_open:
        ctx.rectangle(dx0, dy0, 200, 560); col((0.25, 0.2, 0.18)); ctx.fill()
        ctx.new_path(); ctx.move_to(dx0, dy0); ctx.line_to(dx0 + 70, dy0 - 30); ctx.line_to(dx0 + 70, dy0 + 600); ctx.line_to(dx0, dy0 + 560); ctx.close_path()
        fill_stroke((0.78, 0.52, 0.3), lw=5)
    else:
        rrect(dx0, dy0, 200, 560, 4); fill_stroke((0.78, 0.52, 0.3), lw=5)
        rrect(dx0 + 40, dy0 + 50, 120, 140, 6); fill_stroke((0.7, 0.88, 1.0), lw=5)
        circle(dx0 + 30, dy0 + 300, 12, (1, 0.85, 0.3), OUTL, 3)
    # floor
    ctx.rectangle(-600, 1380, W + 1200, H + 1200); col((0.82, 0.6, 0.38)); ctx.fill()
    for i in range(-600, W + 600, 120): line([(i, 1380), (i - 80, H + 400)], 4, (0.72, 0.5, 0.3))
    line([(-600, 1380), (W + 600, 1380)], 8, (0.6, 0.4, 0.22))

def round_tree(x, y, s, c=(0.3, 0.68, 0.32)):
    ctx.rectangle(x - 18 * s, y - 160 * s, 36 * s, 165 * s); fill_stroke((0.5, 0.32, 0.18), lw=5)
    for dx, dy, r in ((0, -230, 95), (-70, -180, 70), (70, -175, 72), (0, -150, 80)):
        circle(x + dx * s, y + dy * s, r * s, c, OUTL, 5)
    for dx, dy, r in ((0, -230, 95), (-70, -180, 70), (70, -175, 72), (0, -150, 80)):
        circle(x + dx * s, y + dy * s, r * s - 3, c)

def draw_field(tt):
    g = cairo.LinearGradient(0, 300, 0, 1200); g.add_color_stop_rgb(0, 0.4, 0.72, 1.0); g.add_color_stop_rgb(1, 0.82, 0.94, 1.0)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.translate(180, 620); ctx.rotate(tt * 0.3)
    for i in range(12):
        ctx.rotate(math.pi / 6); line([(85, 0), (118, 0)], 9, (1, 0.85, 0.3))
    ctx.restore(); circle(180, 620, 62, (1, 0.88, 0.3), (1, 0.7, 0.2), 6)
    for (cx_, cy_, s_) in CLOUDS: cloud((cx_ + tt * 12 * s_) % (W + 300) - 200, cy_ + 40, s_ * 0.9)
    for i, x in enumerate(range(-560, W + 600, 150)): circle(x, 1150 + (i % 2) * 18, 105, (0.35, 0.62, 0.35))
    ctx.rectangle(-600, 1110, W + 1200, 70); col((0.75, 0.75, 0.8)); ctx.fill()
    for i in range(-600, W + 600, 60): line([(i, 1110), (i, 1180)], 4, (0.6, 0.6, 0.65))
    line([(-600, 1110), (W + 600, 1110)], 5, (0.6, 0.6, 0.65))
    ctx.rectangle(-600, 1180, W + 1200, H + 1200); col((0.4, 0.75, 0.35)); ctx.fill()
    for i in range(-600, W + 600, 180): ctx.rectangle(i, 1180, 90, H + 1200); col((0.45, 0.8, 0.4)); ctx.fill()
    line([(-600, 1300), (W + 600, 1300)], 8, (1, 1, 1), 0.85)
    ctx.new_path(); ctx.save(); ctx.translate(400, 1720); ctx.scale(260, 90); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((1, 1, 1), 0.85); ctx.set_line_width(8); ctx.stroke()

def draw_park(tt, cart=False, rain=False):
    g = cairo.LinearGradient(0, 300, 0, 1250)
    if rain: g.add_color_stop_rgb(0, 0.45, 0.5, 0.6); g.add_color_stop_rgb(1, 0.68, 0.72, 0.8)
    else: g.add_color_stop_rgb(0, 0.4, 0.72, 1.0); g.add_color_stop_rgb(1, 0.82, 0.94, 1.0)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    if not rain:
        ctx.save(); ctx.translate(880, 640); ctx.rotate(tt * 0.3)
        for i in range(12):
            ctx.rotate(math.pi / 6); line([(95, 0), (130, 0)], 10, (1, 0.85, 0.3))
        ctx.restore(); circle(880, 640, 70, (1, 0.88, 0.3), (1, 0.7, 0.2), 6)
        for (cx_, cy_, s_) in CLOUDS: cloud((cx_ + tt * 12 * s_) % (W + 300) - 200, cy_ + 60, s_)
    else:
        for (cx_, cy_, s_) in ((-60, 560, 1.4), (300, 620, 1.2), (650, 540, 1.5), (980, 620, 1.3), (180, 760, 1.0), (820, 760, 1.1)):
            for dx, dy, r in ((0, 0, 60), (55, -25, 55), (110, 0, 58), (50, 20, 55)):
                circle(cx_ + dx * s_ + math.sin(tt * 0.2) * 10, cy_ + dy * s_, r * s_, (0.55, 0.58, 0.65))
    for i, x in enumerate(range(-560, W + 600, 170)):
        circle(x, 1170 + (i % 2) * 20, 120, (0.35, 0.62, 0.35))
    ctx.rectangle(-600, 1180, W + 1200, H + 1200); col((0.45, 0.78, 0.38)); ctx.fill()
    for i in range(-600, W + 600, 160): ctx.rectangle(i, 1180, 80, 1200); col((0.48, 0.81, 0.4)); ctx.fill()
    ctx.new_path(); ctx.move_to(300, 1180); ctx.curve_to(420, 1350, 200, 1500, 380, H + 400); ctx.line_to(820, H + 400)
    ctx.curve_to(640, 1500, 760, 1350, 520, 1180); ctx.close_path(); col((0.93, 0.85, 0.65)); ctx.fill()
    round_tree(-60, 1260, 1.1); round_tree(1100, 1240, 1.0, (0.35, 0.7, 0.36))
    # slide
    ctx.save(); ctx.translate(620, 0)
    line([(240, 1260), (240, 1000)], 12, (0.9, 0.3, 0.3)); line([(320, 1260), (320, 1000)], 12, (0.9, 0.3, 0.3))
    for k_ in range(6): line([(240, 1240 - k_ * 45), (320, 1240 - k_ * 45)], 7, (0.9, 0.3, 0.3))
    ctx.new_path(); ctx.move_to(240, 1000); ctx.curve_to(150, 1050, 120, 1220, 40, 1260); col((1, 0.8, 0.2)); ctx.set_line_width(26); ctx.stroke()
    ctx.restore()
    # bench
    for k_ in range(3): rrect(60, 1225 + k_ * 22, 260, 16, 5); fill_stroke((0.7, 0.45, 0.25), lw=4)
    line([(85, 1290), (85, 1330)], 10, (0.35, 0.35, 0.4)); line([(295, 1290), (295, 1330)], 10, (0.35, 0.35, 0.4))
    for (fx_, fy_, c_) in ((470, 1600, (1, 0.4, 0.5)), (140, 1700, (1, 0.85, 0.3)), (900, 1660, (0.8, 0.5, 1)), (720, 1820, (1, 0.5, 0.3))):
        for a_ in range(5): circle(fx_ + math.cos(a_ * 1.26) * 12, fy_ + math.sin(a_ * 1.26) * 12, 9, c_)
        circle(fx_, fy_, 7, (1, 0.9, 0.3))
    if cart:
        cx0 = 900
        line([(cx0, 1060), (cx0, 960)], 8, (0.5, 0.5, 0.55))
        ctx.new_path(); ctx.move_to(cx0 - 140, 990); ctx.line_to(cx0, 900); ctx.line_to(cx0 + 140, 990); ctx.close_path(); fill_stroke((1, 0.5, 0.65), lw=5)
        for k_ in range(-2, 3): line([(cx0, 900), (cx0 + k_ * 56, 990)], 4, (1, 1, 1))
        rrect(cx0 - 120, 1060, 240, 160, 14); fill_stroke((1, 1, 1), (0.9, 0.4, 0.55), 6)
        txt("ICE CREAM", cx0, 1110, 40, (0.9, 0.3, 0.5))
        for k_, c_ in enumerate(((1, 0.6, 0.7), (0.55, 0.35, 0.2), (0.6, 0.9, 0.6))): circle(cx0 - 60 + k_ * 60, 1170, 22, c_, OUTL, 3)
        for wx in (cx0 - 80, cx0 + 80): circle(wx, 1235, 26, (0.3, 0.3, 0.35), OUTL, 4)

def draw_stage(tt):                      # school talent show: red curtains, banner, spotlights, wooden stage, audience heads
    g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, 0.16, 0.1, 0.28); g.add_color_stop_rgb(1, 0.3, 0.18, 0.42)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    for k_ in range(-3, 10): line([(k_ * 160, 300), (k_ * 160, 1400)], 3, (0.24, 0.15, 0.36))                  # back wall panels
    rrect(170, 520, 740, 150, 20); fill_stroke((0.2, 0.35, 0.85), lw=6)                                         # banner
    txt("TALENT SHOW", 540, 595, 86, (1, 0.85, 0.25))
    for k_ in range(9): star(210 + k_ * 83, 540 + (k_ % 2) * 110, 9, (1, 1, 0.8))
    for side in (-1, 1):                                                                                          # curtains
        x0 = -600 if side < 0 else W - 90
        for k_ in range(7):
            cx_ = (x0 + k_ * 100) if side < 0 else (x0 + 600 - k_ * 100)
            g = cairo.LinearGradient(cx_ - 50, 0, cx_ + 50, 0); g.add_color_stop_rgb(0, 0.55, 0.05, 0.1); g.add_color_stop_rgb(0.5, 0.88, 0.15, 0.2); g.add_color_stop_rgb(1, 0.5, 0.04, 0.08)
            ctx.rectangle(cx_ - 52, 280, 104, 1120); ctx.set_source(g); ctx.fill()
        line([(x0 if side < 0 else x0 + 690, 280), (x0 + 690 if side < 0 else x0, 280)], 4, OUTL)
    ctx.new_path(); ctx.move_to(-600, 260); ctx.line_to(W + 600, 260); ctx.line_to(W + 600, 400)
    for k_ in range(30): ctx.line_to(W + 600 - (k_ + 0.5) * (W + 1200) / 30, 450 if k_ % 2 == 0 else 400)
    ctx.line_to(-600, 400); ctx.close_path(); fill_stroke((0.78, 0.1, 0.16), lw=5)                                # valance
    for k_ in range(-12, 48): line([(k_ * 36, 404), (k_ * 36, 430)], 6, (1, 0.8, 0.25))
    for (lx_, a_) in ((160, 0.25), (920, -0.25)):                                                                 # spotlight beams
        ph_ = math.sin(tt * 0.7 + lx_) * 0.06
        ctx.new_path(); ctx.move_to(lx_ - 20, 250); ctx.line_to(lx_ + 20, 250)
        ctx.line_to(540 + math.tan(a_ + ph_) * 0 + 260 + ph_ * 900, 1560); ctx.line_to(540 - 260 + ph_ * 900, 1560); ctx.close_path()
        g = cairo.LinearGradient(0, 250, 0, 1560); g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.3); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0.06); ctx.set_source(g); ctx.fill()
    ctx.rectangle(-600, 1380, W + 1200, 260); g = cairo.LinearGradient(0, 1380, 0, 1640); g.add_color_stop_rgb(0, 0.62, 0.4, 0.22); g.add_color_stop_rgb(1, 0.8, 0.55, 0.3); ctx.set_source(g); ctx.fill()
    for k_ in range(-10, 20): line([(540 + k_ * 70, 1380), (540 + k_ * 140, 1640)], 2.5, (0.5, 0.32, 0.18))   # planks
    ellipse(540, 1565, 330, 55, (1, 0.97, 0.8), a=0.25)                                                          # light pool
    ctx.rectangle(-600, 1640, W + 1200, 40); col((0.3, 0.18, 0.1)); ctx.fill()
    for k_ in range(-4, 16): circle(k_ * 90 + 20, 1660, 9, (1, 0.9, 0.5), OUTL, 2)                              # footlights
    ctx.rectangle(-600, 1680, W + 1200, H); col((0.1, 0.07, 0.16)); ctx.fill()
    rnd_ = random.Random(3)
    for row, (y_, n_) in enumerate(((1800, 9), (1900, 10))):                                                      # audience heads
        for k_ in range(n_):
            hx_ = -60 + k_ * (1200 / n_) + (50 if row else 0) + rnd_.uniform(-20, 20); bob_ = math.sin(tt * 3 + k_ * 1.7) * 4
            circle(hx_, y_ + bob_, 62, (0.05, 0.04, 0.1)); ctx.rectangle(hx_ - 80, y_ + 40 + bob_, 160, 200); col((0.05, 0.04, 0.1)); ctx.fill()

def draw_yard(tt):                       # suburban front yard: the neighbour's house with a big window (track "winbroken")
    g = cairo.LinearGradient(0, 300, 0, 1250); g.add_color_stop_rgb(0, 0.42, 0.72, 1.0); g.add_color_stop_rgb(1, 0.84, 0.94, 1.0)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    for (cx_, cy_, s_) in CLOUDS: cloud((cx_ + tt * 10 * s_) % (W + 300) - 200, cy_ + 40, s_)
    for i, x in enumerate(range(-560, 500, 150)): circle(x, 1120 + (i % 2) * 24, 110, (0.35, 0.62, 0.35))
    # the house (right side)
    ctx.rectangle(430, 760, 900, 440); col((0.95, 0.88, 0.72)); ctx.fill()
    for yy in range(780, 1200, 34): line([(430, yy), (1330, yy)], 2.5, (0.82, 0.74, 0.58))
    ctx.new_path(); ctx.move_to(380, 770); ctx.line_to(860, 470); ctx.line_to(1340, 770); ctx.close_path(); fill_stroke((0.72, 0.3, 0.26), lw=6)
    for k_ in range(6): line([(420 + k_ * 20, 760 - k_ * 12.5), (1300 - k_ * 20, 760 - k_ * 12.5)], 2, (0.6, 0.24, 0.2))
    ctx.rectangle(430, 760, 900, 440); col(OUTL); ctx.set_line_width(6); ctx.stroke()
    # door + porch
    rrect(900, 900, 150, 290, 10); fill_stroke((0.35, 0.55, 0.75), lw=5); circle(1025, 1050, 9, (1, 0.85, 0.3), OUTL, 3)
    rrect(870, 1185, 210, 30, 6); fill_stroke((0.75, 0.72, 0.68), lw=4)
    # the big front window
    wx0, wy0, ww, wh = 520, 850, 300, 230; bk = track_at("winbroken", tt, 0.0)
    rrect(wx0 - 16, wy0 - 16, ww + 32, wh + 32, 8); fill_stroke((1, 1, 1), lw=5)
    ctx.rectangle(wx0, wy0, ww, wh); g2 = cairo.LinearGradient(wx0, wy0, wx0 + ww, wy0 + wh); g2.add_color_stop_rgb(0, 0.7, 0.88, 1.0); g2.add_color_stop_rgb(1, 0.5, 0.72, 0.92)
    ctx.set_source(g2); ctx.fill()
    line([(wx0 + ww / 2, wy0), (wx0 + ww / 2, wy0 + wh)], 10, (1, 1, 1)); line([(wx0, wy0 + wh / 2), (wx0 + ww, wy0 + wh / 2)], 10, (1, 1, 1))
    if bk < 0.5:
        for k_ in range(2): line([(wx0 + 30 + k_ * 160, wy0 + 90), (wx0 + 90 + k_ * 160, wy0 + 20)], 8, (1, 1, 1), 0.55)
    else:                                  # smashed pane: hole + cracks + shards on the sill
        hx, hy = wx0 + 80, wy0 + 60
        ctx.new_path()
        for q in range(14):
            a_ = q / 14 * 2 * math.pi; r_ = 34 + (16 if q % 2 else 0)
            (ctx.move_to if q == 0 else ctx.line_to)(hx + math.cos(a_) * r_, hy + math.sin(a_) * r_)
        ctx.close_path(); col((0.12, 0.14, 0.2)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(3); ctx.stroke()
        rnd = random.Random(7)
        for q in range(11):
            a_ = q / 11 * 2 * math.pi + rnd.uniform(-0.2, 0.2); L_ = rnd.uniform(60, 130)
            mx_, my_ = hx + math.cos(a_) * L_ * 0.5 + rnd.uniform(-8, 8), hy + math.sin(a_) * L_ * 0.5
            ex_, ey_ = hx + math.cos(a_) * L_, hy + math.sin(a_) * L_
            ctx.save(); ctx.rectangle(wx0, wy0, ww / 2 - 5, wh / 2 - 5); ctx.clip(); line([(hx + math.cos(a_) * 40, hy + math.sin(a_) * 40), (mx_, my_), (ex_, ey_)], 3, (1, 1, 1), 0.9); ctx.restore()
        for q in range(7):
            sx_ = wx0 + 20 + q * 40; ctx.new_path(); ctx.move_to(sx_, wy0 + wh + 16); ctx.line_to(sx_ + 10, wy0 + wh + 2); ctx.line_to(sx_ + 18, wy0 + wh + 16); ctx.close_path()
            col((0.75, 0.9, 1.0)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(2); ctx.stroke()
    rrect(wx0 - 26, wy0 + wh + 14, ww + 52, 18, 5); fill_stroke((1, 1, 1), lw=4)
    for k_ in range(5): circle(wx0 - 10 + k_ * 80, wy0 + wh + 40, 26, (0.35, 0.65, 0.35))                       # flower box
    for k_ in range(5): circle(wx0 - 10 + k_ * 80, wy0 + wh + 26, 8, ((1, 0.4, 0.5), (1, 0.85, 0.3))[k_ % 2])
    # lawn, fence, sidewalk, mailbox
    ctx.rectangle(-600, 1195, W + 1200, H + 1200); col((0.45, 0.78, 0.38)); ctx.fill()
    for i in range(-600, W + 600, 160): ctx.rectangle(i, 1195, 80, 300); col((0.48, 0.81, 0.4)); ctx.fill()
    for fx_ in range(-560, 420, 56):
        ctx.new_path(); ctx.move_to(fx_, 1250); ctx.line_to(fx_, 1110); ctx.line_to(fx_ + 20, 1090); ctx.line_to(fx_ + 40, 1110); ctx.line_to(fx_ + 40, 1250); ctx.close_path(); fill_stroke((1, 1, 1), lw=3)
    line([(-560, 1140), (420, 1140)], 10, (1, 1, 1)); line([(-560, 1210), (420, 1210)], 10, (1, 1, 1))
    ctx.rectangle(-600, 1500, W + 1200, 200); col((0.82, 0.8, 0.76)); ctx.fill()
    for k_ in range(-600, W + 600, 180): line([(k_, 1500), (k_, 1700)], 3, (0.7, 0.68, 0.64))
    ctx.rectangle(-600, 1700, W + 1200, H); col((0.45, 0.78, 0.38)); ctx.fill()
    line([(1180, 1330), (1180, 1180)], 10, (0.45, 0.32, 0.2)); rrect(1130, 1130, 110, 60, 20); fill_stroke((0.3, 0.45, 0.8), lw=4)
    round_tree(-40, 1260, 1.15)

def draw_forest(tt, night=False):
    g = cairo.LinearGradient(0, 300, 0, 1250)
    if night: g.add_color_stop_rgb(0, 0.04, 0.06, 0.16); g.add_color_stop_rgb(1, 0.12, 0.16, 0.3)
    else: g.add_color_stop_rgb(0, 0.5, 0.75, 0.95); g.add_color_stop_rgb(1, 0.85, 0.92, 0.85)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    if night:
        for (sx, sy, r, ph) in STARS: star(sx, sy, r * (1.4 + 0.5 * math.sin(tt * 3 + ph)), (1, 1, 0.85), 0.9)
        circle(860, 620, 55, (1, 0.97, 0.82))
    for i, x in enumerate(range(-600, W + 650, 130)):
        h_ = 420 + (i * 97) % 160
        ctx.new_path(); ctx.move_to(x - 90, 1220); ctx.line_to(x, 1220 - h_); ctx.line_to(x + 90, 1220); ctx.close_path()
        col((0.12, 0.3, 0.22) if not night else (0.05, 0.1, 0.1)); ctx.fill()
    gr = (0.35, 0.6, 0.3) if not night else (0.12, 0.2, 0.16)
    ctx.rectangle(-600, 1200, W + 1200, H + 1200); col(gr); ctx.fill()
    ctx.new_path(); ctx.move_to(380, 1200); ctx.curve_to(300, 1400, 520, 1550, 300, H + 400); ctx.line_to(800, H + 400)
    ctx.curve_to(900, 1550, 650, 1400, 620, 1200); ctx.close_path(); col((0.6, 0.45, 0.3) if not night else (0.25, 0.2, 0.18)); ctx.fill()
    tc = (0.25, 0.55, 0.28) if not night else (0.1, 0.2, 0.14)
    round_tree(-40, 1300, 1.25, tc); round_tree(1080, 1280, 1.2, tc); round_tree(220, 1190, 0.8, tc); round_tree(880, 1180, 0.75, tc)
    line([(150, 1420), (150, 1300)], 10, (0.45, 0.3, 0.15)); rrect(80, 1270, 160, 50, 6); fill_stroke((0.7, 0.5, 0.3), lw=4)
    txt("TRAIL", 150, 1295, 30, (0.25, 0.15, 0.05))
    for (mx, my) in ((700, 1480), (760, 1500), (980, 1650)):
        ctx.new_path(); ctx.arc(mx, my, 22, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke((0.9, 0.25, 0.2), lw=3)
        rrect(mx - 7, my, 14, 18, 4); fill_stroke((1, 0.95, 0.85), lw=3); circle(mx - 8, my - 10, 4, (1, 1, 1))
    if night:
        ctx.set_source_rgba(0.02, 0.03, 0.12, 0.35); ctx.paint()
        for i in range(14):
            fx_ = (i * 173 + tt * 20 * (1 + i % 3)) % W; fy_ = 900 + (i * 211) % 700 + math.sin(tt * 2 + i) * 30
            if math.sin(tt * 3 + i * 1.7) > 0: circle(fx_, fy_, 6, (1, 1, 0.5), a=0.9); circle(fx_, fy_, 16, (1, 1, 0.5), a=0.25)

def palm(x, y, s, tt, lean=1):
    pts = []
    for i in range(9):
        k = i / 8; pts.append((x + lean * math.sin(k * 1.3) * 90 * s, y - k * 520 * s))
    for i in range(len(pts) - 1):
        line([pts[i], pts[i + 1]], 46 * s, OUTL); line([pts[i], pts[i + 1]], 36 * s, (0.62, 0.42, 0.24))
        line([(pts[i][0] - 16 * s, pts[i][1] - 4), (pts[i][0] + 16 * s, pts[i][1] - 10)], 4, (0.45, 0.3, 0.16))
    tx, ty = pts[-1]
    sway = math.sin(tt * 1.5) * 0.06
    for j, ang in enumerate((-2.7, -2.1, -1.5, -0.9, -0.35, 0.2)):
        a_ = ang + sway; L = 230 * s
        ex_, ey_ = tx + math.cos(a_) * L, ty + math.sin(a_) * L * 0.6 + 60 * s
        mx, my = tx + math.cos(a_) * L * 0.5, ty + math.sin(a_) * L * 0.6 - 60 * s
        ctx.new_path(); ctx.move_to(tx, ty); ctx.curve_to(mx, my - 30 * s, ex_, ey_ - 30 * s, ex_, ey_)
        ctx.curve_to(ex_ - 10, ey_ + 10, mx, my + 40 * s, tx, ty + 10)
        fill_stroke((0.2, 0.62, 0.3) if j % 2 else (0.15, 0.52, 0.26), lw=5)
    for (dx, dy) in ((-22, 26), (14, 34), (-2, 46)): circle(tx + dx * s, ty + dy * s, 20 * s, (0.5, 0.32, 0.15), OUTL, 4)

def draw_island(tt, sc):
    g = cairo.LinearGradient(0, 300, 0, 1150); g.add_color_stop_rgb(0, 0.35, 0.7, 1.0); g.add_color_stop_rgb(1, 0.75, 0.92, 1.0)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.translate(880, 640); ctx.rotate(tt * 0.3)
    for i in range(12):
        ctx.rotate(math.pi / 6); line([(95, 0), (135, 0)], 10, (1, 0.8, 0.25))
    ctx.restore(); circle(880, 640, 75, (1, 0.86, 0.3), (1, 0.65, 0.15), 6)
    for (cx_, cy_, s_) in CLOUDS: cloud((cx_ + tt * 10 * s_) % (W + 400) - 250, cy_ + 120, s_ * 0.9)
    # sea
    g2 = cairo.LinearGradient(0, 1100, 0, 1380); g2.add_color_stop_rgb(0, 0.1, 0.55, 0.85); g2.add_color_stop_rgb(1, 0.25, 0.8, 0.9)
    ctx.rectangle(-600, 1100, W + 1200, 400); ctx.set_source(g2); ctx.fill()
    ellipse(120, 1110, 160, 40, (0.2, 0.5, 0.35))
    for row in range(4):
        y_ = 1140 + row * 55
        ctx.new_path()
        for x_ in range(-600, W + 620, 20):
            yy = y_ + math.sin(x_ * 0.03 + tt * 2 + row) * 6
            ctx.line_to(x_, yy)
        col((1, 1, 1), 0.5 - row * 0.08); ctx.set_line_width(4); ctx.stroke()
    # sand + wet edge
    ctx.new_path(); ctx.move_to(-600, 1370)
    for x_ in range(-600, W + 620, 30): ctx.line_to(x_, 1360 + math.sin(x_ * 0.008 + tt * 0.8) * 14)
    ctx.line_to(W + 600, 4000); ctx.line_to(-600, 4000); ctx.close_path(); col((0.98, 0.86, 0.6)); ctx.fill()
    ctx.new_path(); ctx.move_to(-600, 1365)
    for x_ in range(-600, W + 620, 30): ctx.line_to(x_, 1360 + math.sin(x_ * 0.008 + tt * 0.8) * 14)
    col((1, 1, 1), 0.8); ctx.set_line_width(10); ctx.stroke()
    for (sx, sy) in ((180, 1700), (700, 1820), (420, 1630), (980, 1690)):
        ellipse(sx, sy, 60, 10, (0.92, 0.78, 0.52))
    for (sx, sy, c) in ((260, 1760, (1, 0.6, 0.65)), (830, 1640, (1, 0.9, 0.95))):
        ctx.new_path(); ctx.arc(sx, sy, 16, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(c, lw=3)
    if sc == "beach":                      # summer beach: umbrella + towel instead of the wreck
        line([(930, 1470), (980, 1150)], 10, (0.45, 0.3, 0.2))
        ctx.new_path(); ctx.move_to(800, 1190); ctx.curve_to(860, 1060, 1100, 1060, 1160, 1150); ctx.close_path(); fill_stroke((1, 1, 1), lw=5)
        for k_, c_ in enumerate(((0.95, 0.3, 0.35), (0.3, 0.6, 0.95), (0.95, 0.3, 0.35))):
            ctx.save(); ctx.new_path(); ctx.move_to(800, 1190); ctx.curve_to(860, 1060, 1100, 1060, 1160, 1150); ctx.close_path(); ctx.clip()
            ctx.new_path(); ctx.move_to(980, 1060); ctx.line_to(820 + k_ * 130, 1200); ctx.line_to(880 + k_ * 130, 1200); ctx.close_path(); col(c_); ctx.fill(); ctx.restore()
        ctx.save(); ctx.translate(140, 1500); ctx.rotate(-0.08)
        rrect(-110, -26, 220, 52, 8); fill_stroke((1, 0.85, 0.3), lw=4)
        for k_ in range(4): ctx.rectangle(-110 + k_ * 55 + 10, -26, 22, 52); col((0.95, 0.45, 0.3)); ctx.fill()
        ctx.restore()
        palm(80, 1420, 1.0, tt, 1)
        return
    # wrecked boat
    ctx.save(); ctx.translate(990, 1450); ctx.rotate(0.18)
    ctx.new_path(); ctx.move_to(-170, -40); ctx.line_to(170, -40); ctx.line_to(120, 40); ctx.line_to(-120, 40); ctx.close_path()
    fill_stroke((0.62, 0.38, 0.22), lw=6)
    line([(-150, -12), (150, -12)], 4, (0.45, 0.26, 0.14))
    line([(20, -40), (40, -230)], 10); line([(20, -40), (40, -230)], 6, (0.6, 0.4, 0.22))
    ctx.new_path(); ctx.move_to(42, -220); ctx.line_to(150, -120); ctx.line_to(40, -110); ctx.close_path(); fill_stroke((0.95, 0.95, 0.92), lw=4)
    ctx.new_path(); ctx.move_to(-60, 40); ctx.line_to(-40, 0); ctx.line_to(-20, 40); ctx.close_path(); col((0.25, 0.15, 0.1)); ctx.fill()
    ctx.restore()
    palm(80, 1420, 1.0, tt, 1); palm(1040, 1330, 0.75, tt, -1)

def track_at(name, tt, default=0.0):
    v = default
    for (a_, d_, to_) in tracks.get(name, []):
        if tt >= a_ + d_: v = to_
        elif tt >= a_:
            k_ = (tt - a_) / d_; v = v + (to_ - v) * (k_ * k_ * (3 - 2 * k_)); break
    return v

def draw_space(tt, planet=True):
    ctx.rectangle(-800, -800, W + 1600, H + 1600); col((0.08, 0.09, 0.2)); ctx.fill()
    rng_ = random.Random(11)
    for _ in range(160):
        sx, sy, r_ = rng_.uniform(-300, W + 300), rng_.uniform(-300, H + 300), rng_.uniform(1.5, 4)
        circle(sx, sy, r_ * (0.8 + 0.3 * math.sin(tt * 2 + sx)), (1, 1, 1), a=0.8)
    if not planet: return
    pc = getattr(ep, "PLANET_COLOR", (0.35, 0.55, 0.95)); px, py, pr = getattr(ep, "PLANET_AT", (540, 760, 300))
    g = cairo.RadialGradient(px, py, pr * 0.9, px, py, pr * 1.25)
    g.add_color_stop_rgba(0, *pc, 0.45); g.add_color_stop_rgba(1, *pc, 0); ctx.set_source(g); ctx.arc(px, py, pr * 1.25, 0, 2 * math.pi); ctx.fill()
    circle(px, py, pr, pc, TOUT, 8)
    ctx.save(); ctx.new_path(); ctx.arc(px, py, pr - 4, 0, 2 * math.pi); ctx.clip()
    for k_ in range(11):
        yy = py - pr + 40 + k_ * 52; ctx.new_path()
        for xx in range(int(px - pr), int(px + pr) + 20, 20): ctx.line_to(xx, yy + math.sin(xx * 0.03 + tt * 0.8 + k_) * 7)
        col((1, 1, 1), 0.3); ctx.set_line_width(5); ctx.stroke()
    circle(px - 90, py + 60, 70, tuple(v * 0.8 for v in pc), a=0.7)
    ctx.new_path(); ctx.save(); ctx.translate(px + 150, py - 120); ctx.scale(60, 34); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col(tuple(v * 0.75 for v in pc), 0.8); ctx.fill()
    ctx.restore()
    d_ = track_at("days", tt)
    if d_ > 0:
        rrect(60, 1385, 520, 100, 30); col((0.1, 0.1, 0.2), 0.85); ctx.fill_preserve(); col((1, 0.75, 0.4)); ctx.set_line_width(5); ctx.stroke()
        txt(f"{int(d_)} {getattr(ep, 'DAYS_UNIT', 'EARTH DAYS')}", 320, 1435, 46, (1, 1, 1))
    p_ = track_at("spin", tt)
    if p_ > 0:
        ctx.new_path(); ctx.arc(px, py, pr + 26, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p_); col((1, 0.5, 0.25)); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def draw_orbit(tt):
    draw_space(tt, planet=False)
    cx_, cy_ = 540, 920
    g = cairo.RadialGradient(cx_, cy_, 20, cx_, cy_, 170); g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.8); g.add_color_stop_rgba(1, 1, 0.7, 0.2, 0)
    ctx.set_source(g); ctx.arc(cx_, cy_, 170, 0, 2 * math.pi); ctx.fill()
    circle(cx_, cy_, 62, (1, 0.82, 0.25), TOUT, 6); txt("SUN", cx_, cy_ + 100, 34, (1, 0.9, 0.5), 6, TOUT)
    ORB = getattr(ep, "ORBIT", {}); er_ = ORB.get("earth_r", 140); pr_ = ORB.get("r", 400); pc_ = ORB.get("color", (0.35, 0.55, 0.95))
    for (r_, lw) in ((er_, 3), (pr_, 3)):
        ctx.new_path(); ctx.arc(cx_, cy_, r_, 0, 2 * math.pi); col((1, 1, 1), 0.35); ctx.set_line_width(lw); ctx.set_dash([12, 12]); ctx.stroke(); ctx.set_dash([])
    ea = track_at("earth", tt) * 2 * math.pi - math.pi / 2
    ex_, ey_ = cx_ + math.cos(ea) * er_, cy_ + math.sin(ea) * er_
    circle(ex_, ey_, 22, (0.3, 0.6, 1.0), TOUT, 5); circle(ex_ - 6, ey_ - 4, 8, (0.35, 0.75, 0.4))
    na_p = track_at("nep", tt); na = na_p * 2 * math.pi - math.pi / 2
    if na_p > 0:
        ctx.new_path(); ctx.arc(cx_, cy_, pr_, -math.pi / 2, na); col(tuple(min(1, v * 1.25) for v in pc_), 0.9); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    nx_, ny_ = cx_ + math.cos(na) * pr_, cy_ + math.sin(na) * pr_
    circle(nx_, ny_, 40, pc_, TOUT, 6)
    for k_ in range(3): line([(nx_ - 30, ny_ - 15 + k_ * 14), (nx_ + 30, ny_ - 15 + k_ * 14)], 3, (1, 1, 1), 0.4)
    txt("EARTH", ex_, ey_ - 46, 28, (0.6, 0.85, 1), 5, TOUT)
    txt(ORB.get("name", "NEPTUNE"), nx_, ny_ - 66, 32, (0.6, 0.85, 1), 6, TOUT)
    yrs = track_at("years", tt)
    if yrs > 0:
        rrect(60, 1385, 440, 100, 30); col((0.1, 0.1, 0.2), 0.85); ctx.fill_preserve(); col((0.6, 0.8, 1)); ctx.set_line_width(5); ctx.stroke()
        txt(f"{int(yrs)} {ORB.get('unit', 'EARTH YEARS')}", 280, 1435, 48, (1, 1, 1))

def draw_town_old(tt):
    g = cairo.LinearGradient(0, 300, 0, 1200); g.add_color_stop_rgb(0, 0.5, 0.75, 0.95); g.add_color_stop_rgb(1, 0.82, 0.92, 1.0)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    circle(170, 560, 80, (1, 0.93, 0.6), a=0.95)
    for (cx_, cy_, s_) in ((420, 700, 0.9), (860, 560, 1.0)): cloud(cx_ + math.sin(tt * 0.3) * 20, cy_, s_)
    # cathedral spire
    ctx.new_path(); ctx.rectangle(720, 620, 160, 620); tf((0.85, 0.62, 0.55))
    ctx.new_path(); ctx.move_to(720, 620); ctx.line_to(800, 330); ctx.line_to(880, 620); ctx.close_path(); tf((0.78, 0.55, 0.48))
    for k_ in range(4): ctx.new_path(); ctx.rectangle(752, 680 + k_ * 130, 36, 80); tf((0.35, 0.3, 0.35), 5)
    circle(800, 470, 18, (0.35, 0.3, 0.35), TOUT, 4)
    # half-timbered houses
    houses = [(-120, 260, 420, (0.96, 0.9, 0.75), (0.75, 0.25, 0.2)), (150, 230, 360, (0.98, 0.86, 0.7), (0.6, 0.3, 0.2)),
              (390, 260, 460, (0.94, 0.88, 0.78), (0.8, 0.35, 0.25)), (930, 260, 400, (0.97, 0.9, 0.72), (0.7, 0.28, 0.22))]
    for (hx, hw, hh, wc, rc) in houses:
        top = 1240 - hh
        ctx.new_path(); ctx.rectangle(hx, top, hw, hh); tf(wc)
        ctx.new_path(); ctx.move_to(hx - 20, top); ctx.line_to(hx + hw / 2, top - 150); ctx.line_to(hx + hw + 20, top); ctx.close_path(); tf(rc)
        for k_ in range(3): line([(hx, top + 40 + k_ * hh / 3), (hx + hw, top + 40 + k_ * hh / 3)], 10, (0.45, 0.28, 0.16))
        line([(hx + hw / 2, top), (hx + hw / 2, top + hh)], 10, (0.45, 0.28, 0.16)); line([(hx, top + 20), (hx + hw / 2, top + hh / 2)], 8, (0.45, 0.28, 0.16))
        for wx in (hx + 40, hx + hw - 100):
            ctx.new_path(); ctx.rectangle(wx, top + 70, 60, 70); tf((0.55, 0.75, 0.9), 5)
    # cobblestone square
    ctx.rectangle(-800, 1240, W + 1600, H + 1600); col((0.72, 0.68, 0.62)); ctx.fill()
    line([(-800, 1240), (W + 800, 1240)], 7, TOUT)
    for r_ in range(10):
        yy = 1280 + r_ * 70
        for c_ in range(-10, 16):
            xx = c_ * 110 + (55 if r_ % 2 else 0)
            ctx.new_path(); ctx.save(); ctx.translate(xx, yy); ctx.scale(48, 26); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0.62, 0.58, 0.53)); ctx.fill()
    if track_at("stage", tt) > 0.5:
        for row_, y0_ in enumerate((760, 860)):
            ctx.new_path(); ctx.move_to(-100, y0_)
            for xx in range(-100, W + 120, 40): ctx.line_to(xx, y0_ + math.sin(xx / (W + 200) * math.pi) * 60)
            col(TOUT); ctx.set_line_width(4); ctx.stroke()
            for k_ in range(14):
                fx_ = -60 + k_ * 85; fy_ = y0_ + math.sin((fx_ + 20) / (W + 200) * math.pi) * 60
                ctx.new_path(); ctx.move_to(fx_, fy_); ctx.line_to(fx_ + 44, fy_ + 2); ctx.line_to(fx_ + 22, fy_ + 50); ctx.close_path()
                col([(0.9, 0.3, 0.3), (1, 0.85, 0.3), (0.3, 0.6, 0.9), (0.4, 0.75, 0.4)][(k_ + row_) % 4]); ctx.fill()
        for k_ in range(9):
            ph_ = (tt * 0.35 + k_ * 0.37) % 1
            nx_, ny_ = 80 + (k_ * 131) % 920 + math.sin(tt * 2 + k_) * 25, 1150 - ph_ * 650
            al_ = min(1, (1 - ph_) * 3)
            circle(nx_, ny_, 16, (0.2, 0.15, 0.3), a=al_); line([(nx_ + 14, ny_), (nx_ + 14, ny_ - 60)], 6, (0.2, 0.15, 0.3), al_)
            if k_ % 2: line([(nx_ + 14, ny_ - 60), (nx_ + 40, ny_ - 45)], 6, (0.2, 0.15, 0.3), al_)
        ctx.new_path(); ctx.rectangle(560, 1190, 520, 70); tf((0.6, 0.4, 0.22))
        for k_ in range(5): line([(580 + k_ * 120, 1260), (580 + k_ * 120, 1330)], 10, (0.45, 0.28, 0.15))
        for k_ in range(6):
            fx_ = 600 + k_ * 90
            ctx.new_path(); ctx.move_to(fx_, 1100); ctx.line_to(fx_ + 40, 1100); ctx.line_to(fx_ + 20, 1150); ctx.close_path()
            col([(0.9, 0.3, 0.3), (1, 0.85, 0.3), (0.3, 0.6, 0.9)][k_ % 3]); ctx.fill()
        line([(580, 1100), (1100, 1100)], 4, TOUT)

def mini_pup(x, y, c, tt, ph, sleep=False):
    ellipse(x, y - 30, 48, 30, c, OUTL, 4)
    circle(x - 40, y - 58, 30, c, OUTL, 4)
    ellipse(x - 30, y - 82, 12, 20, tuple(v * 0.7 for v in c), OUTL, 3)
    if sleep:
        arc_line(x - 48, y - 60, 7, 0.2, math.pi - 0.2, 3); txt("z", x - 10, y - 110 - (tt * 20 + ph) % 30, 26, (0.5, 0.55, 0.7))
    else:
        circle(x - 50, y - 62, 5, OUTL); circle(x - 34, y - 62, 5, OUTL); circle(x - 66, y - 52, 6, OUTL)
        line([(x + 46, y - 40), (x + 70, y - 70 + math.sin(tt * 14 + ph) * 12)], 8, OUTL)

def draw_shelter(tt):
    ctx.rectangle(-800, -800, W + 1600, H + 1600); col((0.82, 0.88, 0.92)); ctx.fill()
    ctx.rectangle(-800, 1080, W + 1600, 400); col((0.7, 0.8, 0.85)); ctx.fill()
    rrect(260, 430, 560, 110, 18); fill_stroke((1, 0.97, 0.88), lw=6)
    txt("HAPPY TAILS SHELTER", 540, 470, 44, (0.25, 0.45, 0.8)); txt("ADOPT, DON'T SHOP!", 540, 512, 28, (0.9, 0.3, 0.4))
    for (hx_, hy_) in ((200, 490), (880, 490)):
        ctx.new_path(); ctx.move_to(hx_, hy_ + 20); ctx.curve_to(hx_ - 34, hy_ - 8, hx_ - 20, hy_ - 36, hx_, hy_ - 14)
        ctx.curve_to(hx_ + 20, hy_ - 36, hx_ + 34, hy_ - 8, hx_, hy_ + 20); col((0.95, 0.35, 0.45)); ctx.fill()
    pups = [((0.95, 0.75, 0.45), False), ((0.4, 0.3, 0.25), True), ((1, 1, 1), False), ((0.85, 0.55, 0.3), False)]
    for i, kx in enumerate((-340, 30, 400, 770)):
        rrect(kx, 700, 300, 260, 8); fill_stroke((0.6, 0.66, 0.72), lw=6)
        rrect(kx + 10, 710, 280, 240, 6); col((0.9, 0.85, 0.75)); ctx.fill()
        if 0 <= i < len(pups): mini_pup(kx + 170, 945, pups[i][0], tt, i * 1.7, pups[i][1])
        for k_ in range(7): line([(kx + 20 + k_ * 43, 704), (kx + 20 + k_ * 43, 956)], 5, (0.55, 0.57, 0.62))
        rrect(kx + 90, 660, 120, 40, 8); fill_stroke((1, 1, 1), lw=3)
        txt(["MILO", "BEAN", "SNOW", "TACO"][i], kx + 150, 680, 24, NAVY)
    ctx.rectangle(-800, 1380, W + 1600, H + 1600); col((0.78, 0.74, 0.68)); ctx.fill()
    for i in range(-800, W + 800, 120): line([(i, 1380), (i - 60, H + 600)], 3, (0.7, 0.66, 0.6))
    line([(-800, 1380), (W + 800, 1380)], 6, (0.6, 0.56, 0.5))

def draw_street_day(tt):
    g = cairo.LinearGradient(0, 200, 0, 1250); g.add_color_stop_rgb(0, 0.42, 0.7, 1.0); g.add_color_stop_rgb(1, 0.82, 0.93, 1.0)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    circle(880, 560, 70, (1, 0.9, 0.35), (1, 0.75, 0.2), 6)
    for (cx_, cy_, s_) in CLOUDS: cloud((cx_ + tt * 10 * s_) % (W + 300) - 200, cy_ - 60, s_ * 0.8)
    walls = [(0.95, 0.78, 0.58), (0.7, 0.82, 0.95), (0.96, 0.87, 0.58), (0.76, 0.9, 0.72), (0.95, 0.72, 0.74)]
    roofs = [(0.72, 0.28, 0.24), (0.32, 0.38, 0.55), (0.52, 0.33, 0.24)]
    for i, hx in enumerate(range(-700, W + 700, 330)):
        hw = 290; hh = 330 + (i * 53) % 120; top = 1260 - hh
        ctx.rectangle(hx, top, hw, hh); fill_stroke(walls[i % 5], lw=5)
        ctx.new_path(); ctx.move_to(hx - 20, top); ctx.line_to(hx + hw / 2, top - 120); ctx.line_to(hx + hw + 20, top); ctx.close_path(); fill_stroke(roofs[i % 3], lw=5)
        for wy in range(top + 50, 1100, 110):
            for wx in (hx + 30, hx + 190):
                rrect(wx, wy, 70, 60, 6); fill_stroke((0.72, 0.88, 1.0), lw=4)
                line([(wx + 35, wy), (wx + 35, wy + 60)], 3); line([(wx, wy + 30), (wx + 70, wy + 30)], 3)
        rrect(hx + 115, 1140, 60, 120, 8); fill_stroke(roofs[(i + 1) % 3], lw=4); circle(hx + 162, 1200, 5, (1, 0.85, 0.3))
        circle(hx + 145, 1166, 22, None, (0.15, 0.5, 0.25), 9); circle(hx + 145, 1150, 7, (0.9, 0.15, 0.2))   # wreath
    for fx_ in range(-700, W + 700, 46):
        ctx.new_path(); ctx.move_to(fx_, 1265); ctx.line_to(fx_, 1195); ctx.line_to(fx_ + 11, 1182); ctx.line_to(fx_ + 22, 1195); ctx.line_to(fx_ + 22, 1265); ctx.close_path()
        fill_stroke((1, 1, 1), lw=3)
    ctx.rectangle(-700, 1215, W + 1400, 12); fill_stroke((1, 1, 1), lw=3)
    ctx.rectangle(-700, 1260, W + 1400, 360); col((0.8, 0.8, 0.82)); ctx.fill()
    for k_ in range(-700, W + 700, 160): line([(k_, 1260), (k_ - 40, 1620)], 3, (0.7, 0.7, 0.74))
    ctx.rectangle(-700, 1620, W + 1400, 26); col((0.9, 0.9, 0.92)); ctx.fill()
    ctx.rectangle(-700, 1646, W + 1400, 1200); col((0.36, 0.36, 0.4)); ctx.fill()
    for k_ in range(-700, W + 700, 220): ctx.rectangle(k_, 1820, 120, 14); col((1, 0.9, 0.4)); ctx.fill()
    for lx_ in (180, 940):
        line([(lx_, 1600), (lx_, 860)], 14, (0.25, 0.25, 0.3)); rrect(lx_ - 38, 830, 76, 44, 10); fill_stroke((0.25, 0.25, 0.3), lw=3)

def draw_museum(tt, open_=False):
    g = cairo.LinearGradient(0, 200, 0, 1400); g.add_color_stop_rgb(0, 0.07, 0.07, 0.15); g.add_color_stop_rgb(1, 0.15, 0.13, 0.23)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    for i in range(-700, W + 700, 140): line([(i, 0), (i, 1380)], 3, (0.11, 0.1, 0.19))
    # tall arched window with the full moon
    wx, wy, ww, wh = 400, 430, 280, 520
    ctx.new_path(); ctx.move_to(wx, wy + wh); ctx.line_to(wx, wy + ww / 2); ctx.arc(wx + ww / 2, wy + ww / 2, ww / 2, math.pi, 2 * math.pi); ctx.line_to(wx + ww, wy + wh); ctx.close_path()
    fill_stroke((0.14, 0.2, 0.42), lw=10)
    circle(wx + ww / 2, wy + 170, 56, (0.95, 0.95, 0.85))
    for (sx_, sy_) in ((wx + 50, wy + 300), (wx + 220, wy + 380), (wx + 90, wy + 430)): circle(sx_, sy_, 3, (1, 1, 1), a=0.7)
    line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 7, OUTL); line([(wx, wy + 300), (wx + ww, wy + 300)], 7, OUTL)
    ctx.new_path(); ctx.move_to(wx, wy + wh); ctx.line_to(wx + ww, wy + wh); ctx.line_to(wx + ww + 260, 1640); ctx.line_to(wx - 120, 1640); ctx.close_path()
    col((0.65, 0.75, 1.0), 0.09); ctx.fill()
    # columns
    for cx_ in (-260, 110, 970, 1340):
        ctx.rectangle(cx_ - 55, 380, 110, 1000); fill_stroke((0.3, 0.29, 0.4), lw=5)
        for f_ in (-30, 0, 30): line([(cx_ + f_, 400), (cx_ + f_, 1360)], 4, (0.24, 0.23, 0.33))
        rrect(cx_ - 75, 350, 150, 40, 6); fill_stroke((0.34, 0.33, 0.45), lw=5); rrect(cx_ - 75, 1340, 150, 44, 6); fill_stroke((0.34, 0.33, 0.45), lw=5)
    # exit sign (left) + exhibit plaques
    rrect(170, 600, 130, 56, 8); fill_stroke((0.15, 0.75, 0.35), (0.05, 0.3, 0.12), 4); txt("< EXIT", 235, 628, 28, (1, 1, 1))
    rrect(160, 880, 160, 56, 6); fill_stroke((0.75, 0.6, 0.3), lw=4); txt("ANCIENT", 240, 896, 18, OUTL); txt("GREECE", 240, 918, 20, OUTL)
    rrect(760, 700, 180, 56, 6); fill_stroke((0.75, 0.6, 0.3), lw=4); txt("ANCIENT", 850, 716, 18, OUTL); txt("EGYPT", 850, 738, 20, OUTL)
    # floor
    ctx.rectangle(-800, 1380, W + 1600, H); col((0.2, 0.18, 0.26)); ctx.fill()
    for r_, yy in enumerate(range(1380, H + 200, 90)):
        for k_, xx in enumerate(range(-800, W + 800, 180)):
            if (r_ + k_) % 2 == 0: ctx.rectangle(xx, yy, 180, 90); col((0.25, 0.23, 0.32)); ctx.fill()
    line([(-800, 1380), (W + 800, 1380)], 8, (0.12, 0.1, 0.16))
    # standing sarcophagus
    sx, top_, bot = 850, 800, 1500
    def coffin(fill, stroke=OUTL):
        ctx.new_path(); ctx.move_to(sx - 100, bot); ctx.line_to(sx - 135, top_ + 260); ctx.curve_to(sx - 150, top_ + 120, sx - 110, top_, sx, top_)
        ctx.curve_to(sx + 110, top_, sx + 150, top_ + 120, sx + 135, top_ + 260); ctx.line_to(sx + 100, bot); ctx.close_path(); fill_stroke(fill, stroke, 7)
    coffin((0.05, 0.03, 0.06))
    if open_:
        for k_ in range(3): line([(sx - 60 + k_ * 50, top_ + 150), (sx - 50 + k_ * 50 + math.sin(tt * 2 + k_) * 8, top_ + 330)], 12, (0.85, 0.8, 0.68))
        ctx.save(); ctx.translate(250, 40); ctx.rotate(0.12)
    coffin((0.86, 0.66, 0.22))
    for s_ in (-1, 1):
        ctx.new_path(); ctx.move_to(sx + s_ * 40, top_ + 70); ctx.curve_to(sx + s_ * 140, top_ + 140, sx + s_ * 135, top_ + 230, sx + s_ * 120, top_ + 300)
        ctx.line_to(sx + s_ * 70, top_ + 300); ctx.curve_to(sx + s_ * 80, top_ + 200, sx + s_ * 60, top_ + 120, sx + s_ * 20, top_ + 90); ctx.close_path()
        fill_stroke((0.15, 0.3, 0.7), lw=4)
        for q_ in range(4): line([(sx + s_ * (78 + q_ * 3), top_ + 150 + q_ * 38), (sx + s_ * (126 - q_ * 2), top_ + 150 + q_ * 38)], 6, (1, 0.85, 0.35))
    ellipse(sx, top_ + 160, 60, 76, (0.95, 0.78, 0.4), OUTL, 5)
    for s_ in (-1, 1): ellipse(sx + s_ * 24, top_ + 145, 14, 7, (0.1, 0.1, 0.15)); line([(sx + s_ * 38, top_ + 145), (sx + s_ * 56, top_ + 140)], 4, (0.1, 0.1, 0.15))
    rrect(sx - 10, top_ + 236, 20, 40, 6); fill_stroke((0.15, 0.3, 0.7), lw=3)
    for q_ in range(5):
        yy = top_ + 340 + q_ * 62; w_ = 112 - q_ * 5
        rrect(sx - w_, yy, w_ * 2, 40, 6); col((0.15, 0.3, 0.7) if q_ % 2 == 0 else (0.75, 0.55, 0.15)); ctx.fill()
        for k_ in range(4):
            hx_ = sx - w_ + 30 + k_ * (w_ * 2 - 60) / 3
            circle(hx_, yy + 20, 7, (1, 0.85, 0.35)) if (q_ + k_) % 2 else line([(hx_ - 8, yy + 12), (hx_ + 8, yy + 28)], 5, (1, 0.85, 0.35))
    if open_: ctx.restore()

def draw_library(tt):
    g = cairo.LinearGradient(0, 300, 0, 1400); g.add_color_stop_rgb(0, 0.9, 0.78, 0.6); g.add_color_stop_rgb(1, 0.84, 0.7, 0.52)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    rnd = random.Random(11)
    pal = [(0.75, 0.2, 0.2), (0.2, 0.45, 0.75), (0.25, 0.6, 0.35), (0.9, 0.7, 0.2), (0.5, 0.3, 0.6), (0.85, 0.45, 0.2), (0.3, 0.3, 0.35)]
    for sx_ in range(-650, W + 650, 310):
        rrect(sx_, 420, 280, 960, 6); fill_stroke((0.5, 0.3, 0.17), lw=6)
        rrect(sx_ + 14, 434, 252, 932, 4); col((0.32, 0.19, 0.1)); ctx.fill()
        for r_ in range(6):
            yy = 434 + (r_ + 1) * 155
            bx_ = sx_ + 18
            while bx_ < sx_ + 250:
                bw_ = rnd.randint(18, 34); bh_ = rnd.randint(95, 135)
                if bx_ + bw_ > sx_ + 262: break
                ctx.rectangle(bx_, yy - bh_, bw_, bh_); fill_stroke(rnd.choice(pal), lw=3)
                line([(bx_ + 4, yy - bh_ + 16), (bx_ + bw_ - 4, yy - bh_ + 16)], 3, (1, 0.85, 0.4))
                bx_ += bw_ + 2
            ctx.rectangle(sx_ + 10, yy, 260, 16); fill_stroke((0.58, 0.36, 0.2), lw=4)
    rrect(400, 470, 280, 70, 10); fill_stroke((0.2, 0.35, 0.3), (1, 0.85, 0.4), 5); txt("QUIET PLEASE", 540, 506, 34, (1, 0.92, 0.7))
    lamp(150, 560, tt); lamp(930, 560, tt)
    ctx.rectangle(-800, 1380, W + 1600, H); col((0.3, 0.45, 0.36)); ctx.fill()
    for i in range(-800, W + 800, 120): line([(i, 1380), (i - 50, H + 400)], 3, (0.26, 0.4, 0.32))
    line([(-800, 1380), (W + 800, 1380)], 10, (0.42, 0.26, 0.15))

FW_COLS = ((1, 0.35, 0.4), (0.4, 0.75, 1), (1, 0.85, 0.3), (0.5, 1, 0.55), (0.9, 0.5, 1), (1, 0.6, 0.25))
def draw_fireworks(tt):                    # New Year: bursts over the town (weather "fireworks")
    for i in range(int(tt / 0.42) - 6, int(tt / 0.42) + 1):
        if i < 0: continue
        r_ = random.Random(i * 7919); t0 = i * 0.42 + r_.uniform(0, 0.2); a_ = tt - t0
        if a_ < 0 or a_ > 2.3: continue
        bx, by = r_.uniform(80, 1000), r_.uniform(250, 720); c_ = FW_COLS[r_.randrange(len(FW_COLS))]; n_ = r_.choice((18, 24, 30)); R = r_.uniform(150, 240)
        if a_ < 0.4:                                      # rising rocket
            k_ = a_ / 0.4; yy = 1250 - (1250 - by) * (1 - (1 - k_) ** 2)
            line([(bx, yy), (bx, yy + 60)], 5, (1, 0.9, 0.7), a=0.8); circle(bx, yy, 6, (1, 1, 0.9))
            continue
        b_ = a_ - 0.4; k_ = 1 - math.exp(-b_ * 3.2); fade = max(0.0, 1 - b_ / 1.9)
        if b_ < 0.25:
            g_ = cairo.RadialGradient(bx, by, 5, bx, by, R * 1.4); g_.add_color_stop_rgba(0, c_[0], c_[1], c_[2], 0.35 * (1 - b_ / 0.25)); g_.add_color_stop_rgba(1, c_[0], c_[1], c_[2], 0)
            ctx.set_source(g_); ctx.arc(bx, by, R * 1.4, 0, 2 * math.pi); ctx.fill()
        for j in range(n_):
            an = j / n_ * 2 * math.pi + i; rr = R * k_
            px, py = bx + math.cos(an) * rr, by + math.sin(an) * rr + 60 * b_ * b_
            qx, qy = bx + math.cos(an) * rr * 0.72, by + math.sin(an) * rr * 0.72 + 50 * b_ * b_
            line([(qx, qy), (px, py)], 5, c_, a=fade * 0.8)
            if (j + int(tt * 20)) % 3: circle(px, py, 5.5, (1, 1, 0.95), a=fade)

def draw_street_night(tt):
    g = cairo.LinearGradient(0, 200, 0, 1250); g.add_color_stop_rgb(0, 0.03, 0.04, 0.1); g.add_color_stop_rgb(1, 0.1, 0.12, 0.22)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    for (sx, sy, r, ph) in STARS[:30]: circle(sx, sy - 100, r * 0.8, (0.9, 0.9, 1.0), a=0.5)
    circle(860, 560, 55, (0.95, 0.95, 0.85), a=0.9)
    g2 = cairo.RadialGradient(860, 560, 50, 860, 560, 200); g2.add_color_stop_rgba(0, 0.9, 0.9, 0.8, 0.25); g2.add_color_stop_rgba(1, 0.9, 0.9, 0.8, 0)
    ctx.set_source(g2); ctx.arc(860, 560, 200, 0, 2 * math.pi); ctx.fill()
    if mode_at(weathers, tt) == "fireworks": draw_fireworks(tt)
    # houses (silhouettes with lit windows)
    rnd = random.Random(4)
    for i, hx in enumerate(range(-700, W + 700, 330)):
        hw = 290; hh = 330 + (i * 53) % 120; top = 1260 - hh
        ctx.rectangle(hx, top, hw, hh); col((0.08, 0.09, 0.15)); ctx.fill()
        ctx.new_path(); ctx.move_to(hx - 20, top); ctx.line_to(hx + hw / 2, top - 120); ctx.line_to(hx + hw + 20, top); ctx.close_path(); col((0.06, 0.07, 0.12)); ctx.fill()
        for wy in range(top + 50, 1220, 110):
            for wx in (hx + 40, hx + 170):
                on = rnd.random() < 0.45
                ctx.rectangle(wx, wy, 70, 60); col((1, 0.8, 0.4) if on else (0.13, 0.14, 0.22), 0.9 if on else 1); ctx.fill()
                if on:
                    g3 = cairo.RadialGradient(wx + 35, wy + 30, 5, wx + 35, wy + 30, 90); g3.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.18); g3.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
                    ctx.set_source(g3); ctx.arc(wx + 35, wy + 30, 90, 0, 2 * math.pi); ctx.fill()
    # fence
    for fx_ in range(-700, W + 700, 46): ctx.rectangle(fx_, 1185, 22, 80); col((0.14, 0.13, 0.17)); ctx.fill()
    ctx.rectangle(-700, 1205, W + 1400, 12); col((0.14, 0.13, 0.17)); ctx.fill()
    # sidewalk, curb, road
    ctx.rectangle(-700, 1260, W + 1400, 360); col((0.2, 0.21, 0.27)); ctx.fill()
    for k_ in range(-700, W + 700, 160): line([(k_, 1260), (k_ - 40, 1620)], 3, (0.16, 0.17, 0.22))
    ctx.rectangle(-700, 1620, W + 1400, 26); col((0.3, 0.31, 0.37)); ctx.fill()
    ctx.rectangle(-700, 1646, W + 1400, 1200); col((0.1, 0.1, 0.13)); ctx.fill()
    for k_ in range(-700, W + 700, 220): ctx.rectangle(k_, 1820, 120, 14); col((0.85, 0.8, 0.5), 0.7); ctx.fill()
    for (px_, py_, rx_) in ((360, 1540, 90), (760, 1580, 120), (1000, 1720, 140), (160, 1760, 110)):
        ellipse(px_, py_, rx_, rx_ * 0.18, (0.25, 0.3, 0.45), a=0.7)
        ellipse(px_ - rx_ * 0.3, py_ - 3, rx_ * 0.3, 3, (0.8, 0.85, 1.0), a=0.35)
    # street lamps with light cones
    for lx_ in (180, 940):
        ctx.new_path(); ctx.move_to(lx_ - 30, 870); ctx.line_to(lx_ + 30, 870); ctx.line_to(lx_ + 230, 1620); ctx.line_to(lx_ - 230, 1620); ctx.close_path()
        g4 = cairo.LinearGradient(0, 870, 0, 1620); g4.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.28); g4.add_color_stop_rgba(1, 1, 0.85, 0.5, 0.05)
        ctx.set_source(g4); ctx.fill()
        ellipse(lx_, 1600, 230, 34, (1, 0.85, 0.5), a=0.12)
        line([(lx_, 1600), (lx_, 860)], 14, (0.08, 0.08, 0.1))
        rrect(lx_ - 38, 830, 76, 44, 10); col((0.08, 0.08, 0.1)); ctx.fill()
        circle(lx_, 868, 22, (1, 0.92, 0.65))
        g5 = cairo.RadialGradient(lx_, 868, 10, lx_, 868, 150); g5.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.5); g5.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        ctx.set_source(g5); ctx.arc(lx_, 868, 150, 0, 2 * math.pi); ctx.fill()

def slot_card(cx, cy, sc_, who, name, rc, center, landed, tt):
    cw, ch = 330 * sc_, 410 * sc_
    x0, y0 = cx - cw / 2, cy - ch / 2 - 20 * sc_
    rrect(x0 + 8, y0 + 10, cw, ch, 30 * sc_); col((0, 0, 0), 0.35); ctx.fill()
    rrect(x0, y0, cw, ch, 30 * sc_); col((0.13, 0.12, 0.2)); ctx.fill()
    ctx.save(); rrect(x0, y0, cw, ch, 30 * sc_); ctx.clip()
    g = cairo.RadialGradient(cx, cy - 20 * sc_, 10, cx, cy - 20 * sc_, 200 * sc_)
    g.add_color_stop_rgba(0, *rc, 0.55 if center else 0.25); g.add_color_stop_rgba(1, *rc, 0); ctx.set_source(g); ctx.paint()
    kd_ = CAST[who]["kind"]
    if kd_ == "kid":
        ctx.save(); ctx.translate(cx, cy - 30 * sc_); ctx.scale(0.95 * sc_, 0.95 * sc_); ctx.translate(0, -(GROUND - 372))
        kid(who, tt); ctx.restore()
    else:                     # realistic creatures: card_fit = (scale, focus x, focus y) in world coordinates
        fs_, fx_, fy_ = CAST[who].get("card_fit", (0.95, 0, GROUND - 372))
        ctx.save(); ctx.translate(cx, cy - 30 * sc_); ctx.scale(fs_ * sc_, fs_ * sc_); ctx.translate(-fx_, -fy_)
        {"lanky": lanky, "oldman": oldman, "doctor": doctor, "mimic": mimic, "silbon": silbon, "chupa": chupa, "wukong": warrior, "thor": warrior, "erlang": warrior, "hound": hound, "llorona": llorona, "cucuy": cucuy, "reptile": reptile, "guardian": guardian, "scarlet": scarlet, "meta": metanormal, "icon": scp_icon, "knight": knight, "horseman": horseman}[kd_](who, tt); ctx.restore()
    ctx.restore()
    pulse = 1 + (0.08 * math.sin(tt * 10) if landed else 0)
    rrect(x0, y0, cw, ch, 30 * sc_); col(rc if center else (0.35, 0.35, 0.45)); ctx.set_line_width((9 if center else 4) * pulse); ctx.stroke()
    lw_ = cw - 24 * sc_
    rrect(cx - lw_ / 2, y0 + ch - 64 * sc_, lw_, 52 * sc_, 12 * sc_); col((0.05, 0.05, 0.09), 0.92); ctx.fill_preserve()
    col(rc if center else (0.35, 0.35, 0.45)); ctx.set_line_width(3); ctx.stroke()
    fs_ = min(36 * sc_, 36 * sc_ * (lw_ - 16) / max(1, text_w(name, 36 * sc_)))
    txt(name, cx, y0 + ch - 38 * sc_, fs_, rc if center else (0.7, 0.7, 0.78))
    if not center:
        rrect(x0, y0, cw, ch, 30 * sc_); col((0.02, 0.02, 0.06), 0.45); ctx.fill()

def draw_slots(tt):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.04, 0.1); g.add_color_stop_rgb(1, 0.09, 0.05, 0.14)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    for row in SLOT_ROWS:
        rc = row["color"]; cy = row["y"]; name = row["name"]
        ctx.rectangle(-800, cy - 250, W + 1600, 495); col(tuple(v * 0.16 for v in rc)); ctx.fill()
        for yy in (cy - 250, cy + 245): line([(-800, yy), (W + 800, yy)], 6, rc)
        for k_ in range(12):
            on = (int(tt * 6) + k_) % 2 == 0
            circle(40 + k_ * 91, cy - 228, 6, rc if on else tuple(v * 0.4 for v in rc))
        ctx.new_path(); ctx.move_to(540 - 50, cy - 250); ctx.line_to(540 + 50, cy - 250); ctx.line_to(540 + 190, cy + 200); ctx.line_to(540 - 190, cy + 200); ctx.close_path()
        col(rc, 0.18); ctx.fill()
        w_ = text_w(row["label"], 58) + 90
        rrect(540 - w_ / 2, cy - 300, w_, 88, 14); col((0.04, 0.04, 0.08)); ctx.fill_preserve(); col(rc); ctx.set_line_width(6); ctx.stroke()
        txt(row["label"], 540, cy - 256, 58, rc)
        pos = spin_pos(name, tt); n_ = len(row["cards"])
        landed = name in spins and tt >= spins[name][0] + spins[name][1]
        base = int(math.floor(pos))
        order = sorted(range(base - 2, base + 4), key=lambda i: -abs(i - pos))
        for i in order:
            d = i - pos
            if abs(d) > 1.75: continue
            sc_ = 1.0 - 0.2 * min(1, abs(d))
            slot_card(540 + d * 375, cy + 10, sc_, row["cards"][i % n_], row["names"][i % n_], rc, abs(d) < 0.5, landed and abs(d) < 0.5, tt)
        if landed and tt - (spins[name][0] + spins[name][1]) < 0.5:
            k_ = (tt - (spins[name][0] + spins[name][1])) / 0.5
            ctx.rectangle(-800, cy - 250, W + 1600, 495); col((1, 1, 1), 0.35 * (1 - k_)); ctx.fill()

def year_at(tt):
    y_ = None
    for (a_, v_) in years:
        if tt >= a_: y_ = v_
    return y_

def draw_paper(tt):
    g = cairo.RadialGradient(540, 1100, 200, 540, 1100, 1400)
    g.add_color_stop_rgb(0, 0.99, 0.94, 0.82); g.add_color_stop_rgb(1, 0.86, 0.74, 0.55)
    ctx.rectangle(-700, -700, W + 1400, H + 1400); ctx.set_source(g); ctx.fill()
    rng_ = random.Random(3)
    for _ in range(140):
        circle(rng_.uniform(-300, W + 300), rng_.uniform(300, 1900), rng_.uniform(2, 6), (0.75, 0.6, 0.4), a=0.15)
    yr = year_at(tt)
    if yr:
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(330)
        w_ = ctx.text_extents(yr)[4]; ctx.move_to(540 - w_ / 2, 1020); ctx.text_path(yr); col((0.6, 0.42, 0.25), 0.16); ctx.fill()
    for k_ in range(3):
        ctx.new_path(); ctx.move_to(-700, 1400 + k_ * 6); ctx.line_to(W + 700, 1400 + k_ * 6); col((0.55, 0.4, 0.25), 0.25 - k_ * 0.07); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(-700, 1410, W + 1400, H + 1400); col((0.9, 0.8, 0.62)); ctx.fill()

def draw_lab(tt, dark):
    def c_(rgb): return tuple(v * 0.35 + (0.04 if i_ == 2 else 0) for i_, v in enumerate(rgb)) if dark else rgb
    ctx.rectangle(-700, -700, W + 1400, H + 1400); col(c_((0.55, 0.38, 0.24))); ctx.fill()
    for i in range(-700, W + 700, 90): line([(i, 0), (i, 1380)], 4, c_((0.45, 0.3, 0.18)))
    rrect(700, 420, 300, 360, 10); fill_stroke(c_((0.15, 0.2, 0.4)), lw=8)
    if dark:
        for (sx, sy) in ((760, 480), (900, 560), (820, 700), (950, 460)): star(sx, sy, 6, (1, 1, 0.8))
    line([(850, 420), (850, 780)], 7); line([(700, 600), (1000, 600)], 7)
    for r_, y_ in enumerate((520, 700, 880)):
        rrect(-60, y_, 540, 20, 4); fill_stroke(c_((0.45, 0.28, 0.15)), lw=4)
        for k_ in range(6):
            bc = [(0.3, 0.6, 0.9), (0.9, 0.35, 0.3), (0.4, 0.75, 0.4), (0.95, 0.75, 0.25), (0.7, 0.45, 0.85)][(k_ + r_) % 5]
            bx = -30 + k_ * 82; bh = 60 + (k_ * 13 + r_ * 7) % 40
            rrect(bx, y_ - bh, 40, bh, 8); fill_stroke(c_(bc), lw=3)
            rrect(bx + 12, y_ - bh - 16, 16, 18, 3); fill_stroke(c_((0.85, 0.85, 0.85)), lw=2)
    rrect(560, 1180, 520, 34, 6); fill_stroke(c_((0.5, 0.32, 0.18)), lw=5)
    for lx in (600, 1040): line([(lx, 1214), (lx, 1420)], 14, c_((0.35, 0.22, 0.12)))
    for k_ in range(4): line([(-700 + k_ * 3, 200 + k_ * 40), (W + 700, 260 + k_ * 30)], 2, c_((0.25, 0.2, 0.15)))
    ctx.rectangle(-700, 1400, W + 1400, H + 1400); col(c_((0.42, 0.28, 0.17))); ctx.fill()
    for i in range(-700, W + 700, 150): line([(i, 1400), (i - 90, H + 500)], 4, c_((0.34, 0.22, 0.13)))
    line([(-700, 1400), (W + 700, 1400)], 8, c_((0.3, 0.2, 0.12)))

def draw_facility(tt, breach):
    ctx.rectangle(-700, -700, W + 1400, H + 1400); col((0.47, 0.49, 0.53)); ctx.fill()
    for i in range(-700, W + 700, 180): line([(i, 0), (i, 1400)], 4, (0.4, 0.42, 0.46))
    for i in range(-700, W + 700, 180):
        for j in (300, 700, 1100): circle(i + 20, j, 5, (0.38, 0.4, 0.44))
    ctx.rectangle(-700, 1300, W + 1400, 60); col((0.95, 0.78, 0.1)); ctx.fill()                 # hazard band
    ctx.save(); ctx.rectangle(-700, 1300, W + 1400, 60); ctx.clip()
    for i in range(-760, W + 760, 70):
        ctx.new_path(); ctx.move_to(i, 1360); ctx.line_to(i + 35, 1360); ctx.line_to(i + 95, 1300); ctx.line_to(i + 60, 1300); ctx.close_path(); col((0.12, 0.12, 0.14)); ctx.fill()
    ctx.restore(); line([(-700, 1300), (W + 700, 1300)], 5); line([(-700, 1360), (W + 700, 1360)], 5)
    for (dx, label) in ((-40, "CELL 096"), (620, "CELL 682")):                                    # containment doors
        rrect(dx - 20, 520, 500, 780, 14); fill_stroke((0.33, 0.35, 0.39), lw=8)
        if breach:
            rrect(dx + 20, 560, 420, 740, 8); fill_stroke((0.07, 0.07, 0.09), lw=6)
            if dx > 0:
                for k_ in range(3): line([(dx + 120 + k_ * 70, 640), (dx + 200 + k_ * 70, 900)], 16, (0.55, 0.57, 0.6))
                ctx.save(); ctx.translate(dx + 470, 1295); ctx.rotate(0.35); rrect(-30, -700, 60, 700, 8); fill_stroke((0.6, 0.62, 0.66), lw=6); ctx.restore()
        else:
            for s_ in (0, 1):
                rrect(dx + 20 + s_ * 214, 560, 206, 740, 6); fill_stroke((0.62, 0.64, 0.68), lw=6)
                for q_ in range(4): line([(dx + 50 + s_ * 214, 640 + q_ * 170), (dx + 196 + s_ * 214, 640 + q_ * 170)], 6, (0.5, 0.52, 0.56))
        rrect(dx + 110, 440, 240, 64, 10); fill_stroke((0.15, 0.16, 0.18), lw=5)
        txt(label, dx + 230, 472, 40, (1, 0.3, 0.25) if breach else (0.9, 0.9, 0.85))
    for lx in (230, 880):                                                                        # alarm lights
        rrect(lx - 40, 250, 80, 50, 12); fill_stroke((0.25, 0.25, 0.28), lw=5)
        on_ = breach and int(tt * 3) % 2 == 0
        circle(lx, 245, 36, (1, 0.15, 0.1) if on_ else (0.45, 0.12, 0.1), OUTL, 5)
        if on_: circle(lx, 245, 120, (1, 0.1, 0.05), a=0.25)
    ctx.rectangle(-700, 1360, W + 1400, H + 1400); col((0.27, 0.28, 0.31)); ctx.fill()
    for i in range(-700, W + 700, 160): line([(i, 1360), (i - 120, H + 500)], 4, (0.22, 0.23, 0.26))
    if breach:
        ctx.set_source_rgba(1, 0.05, 0.05, 0.10 + 0.08 * (math.sin(tt * 6 * math.pi / 2) > 0)); ctx.paint()

def draw_bg(sc, tt):
    if sc == "shelter": draw_shelter(tt); return
    if sc == "street_night": draw_street_night(tt); return
    if sc == "street_day": draw_street_day(tt); return
    if sc == "yard": draw_yard(tt); return
    if sc == "stage": draw_stage(tt); return
    if sc == "bikeshop": draw_bikeshop(tt); return
    if sc in ("museum", "museum_open"): draw_museum(tt, sc == "museum_open"); return
    if sc == "library": draw_library(tt); return
    if sc in ("facility", "facility_breach"): draw_facility(tt, sc == "facility_breach"); return
    if sc in ("site", "site_breach"): draw_site(tt, sc == "site_breach"); return
    if sc in ("sectorc", "sectorc_breach"):
        draw_site(tt, sc.endswith("breach"), doors=(("C-07", 170, "closed"), ("106", 880, "goo" if sc.endswith("breach") else "closed")), sign="SECTOR C"); return
    if sc in ("snowsite", "snowsite_breach"): draw_snowsite(tt, sc == "snowsite_breach"); return
    if sc == "llanos": draw_llanos(tt); return
    if sc == "peak": draw_peak(tt); return
    if sc == "falls": draw_falls(tt); return
    if sc == "river": draw_river(tt); return
    if sc == "hollow": draw_hollow(tt); return
    if sc == "blocktown": draw_blocktown(tt); return
    if sc == "wheel": draw_wheel(tt); return
    if sc == "redrealm": draw_redrealm(tt); return
    if sc == "slots": draw_slots(tt); return
    if sc == "space": draw_space(tt); return
    if sc == "orbit": draw_orbit(tt); return
    if sc == "town_old": draw_town_old(tt); return
    if sc == "paper": draw_paper(tt); return
    if sc in ("lab", "lab_dark"): draw_lab(tt, sc == "lab_dark"); return
    if sc == "solid":       # plain colour + soft rays (avatars, thumbnails)
        ctx.rectangle(-2000, -2000, W + 4000, H + 4000); col(getattr(ep, "SOLID", (1.0, 0.8, 0.2))); ctx.fill()
        cx_, cy_ = getattr(ep, "RAYS_AT", (540, 900))
        for i in range(16):
            a_ = i / 16 * 2 * math.pi
            ctx.new_path(); ctx.move_to(cx_, cy_); ctx.arc(cx_, cy_, 3000, a_, a_ + math.pi / 16); ctx.close_path(); col((1, 1, 1), 0.12); ctx.fill()
        return
    if sc in ("living_room", "living_room_night"): draw_room(tt, sc == "living_room_night"); return
    if sc == "living_room_broken":
        draw_room(tt)
        for (sx, sy, r) in ((700, 1470, 26), (760, 1500, 18), (650, 1510, 20), (730, 1440, 14), (800, 1465, 16)):
            ctx.new_path(); ctx.move_to(sx - r, sy); ctx.line_to(sx, sy - r); ctx.line_to(sx + r * 0.8, sy + r * 0.3); ctx.close_path()
            fill_stroke((0.8, 0.92, 1.0), (0.4, 0.55, 0.75), 3)
        line([(690, 1480), (720, 1430)], 5, (0.3, 0.6, 0.3)); circle(722, 1425, 12, (0.95, 0.4, 0.5))
        return
    if sc == "shop": draw_shop(tt); return
    if sc.startswith("island") or sc == "beach": draw_island(tt, sc); return
    if sc == "class_flat": draw_class_flat(tt); return
    if sc.startswith("classroom"): draw_classroom_c(tt, sc.endswith("open")); return
    if sc == "field": draw_field(tt); return
    if sc.startswith("park"): draw_park(tt, cart=sc == "park_icecream", rain=sc == "park_rain"); return
    if sc.startswith("forest"): draw_forest(tt, night=sc.endswith("night")); return
    if sc == "bedroom": draw_bedroom(tt); return
    if sc.startswith("globe_view"): draw_globe_view(tt, sc.endswith("leo")); return
    if sc == "ice_rink": draw_rink(tt); return
    night = sc == "night"
    g = cairo.LinearGradient(0, 300, 0, 1300)
    if night: g.add_color_stop_rgb(0, 0.05, 0.07, 0.2); g.add_color_stop_rgb(1, 0.2, 0.24, 0.48)
    else: g.add_color_stop_rgb(0, 0.45, 0.75, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    if night:
        for (sx, sy, r, ph) in STARS: star(sx, sy, r * (1.6 + 0.6 * math.sin(tt * 3 + ph)), (1, 1, 0.85), 0.9)
        circle(900, 700, 60, (1, 0.97, 0.82)); circle(926, 687, 53, (0.12, 0.15, 0.33))
    else:
        ctx.save(); ctx.translate(900, 700); ctx.rotate(tt * 0.3)
        for i in range(12):
            ctx.rotate(math.pi / 6); line([(95, 0), (130, 0)], 10, (1, 0.85, 0.3))
        ctx.restore(); circle(900, 700, 70, (1, 0.88, 0.3), (1, 0.7, 0.2), 6)
        for (cx_, cy_, s) in CLOUDS: cloud((cx_ + tt * 12 * s) % (W + 300) - 200, cy_, s)
    hill = (0.88, 0.93, 1.0) if not night else (0.55, 0.6, 0.82)
    ellipse(250, 1330, 520, 160, hill); ellipse(900, 1310, 500, 180, hill)
    house(night, tt)
    if LANDSCAPE:
        house(night, tt, 1090); pine(-170, 1350, 0.9, night)
    if sc == "day_broken":
        cx_, cy_ = 155, 1100
        for ang in range(0, 360, 45):
            a_ = math.radians(ang + 10)
            line([(cx_, cy_), (cx_ + math.cos(a_) * 50, cy_ + math.sin(a_) * 50)], 4, (0.3, 0.3, 0.4))
        circle(cx_, cy_, 14, (0.2, 0.25, 0.35))
    pine(990, 1350, 1.05, night); pine(560, 1300, 0.6, night)
    snow = (0.97, 0.98, 1.0) if not night else (0.72, 0.78, 0.95)
    ctx.new_path(); ctx.move_to(-500, 1340)
    for x in range(-500, W + 520, 40): ctx.line_to(x, 1340 + math.sin(x * 0.01) * 18)
    ctx.line_to(W + 500, 4000); ctx.line_to(-500, 4000); ctx.close_path(); col(snow); ctx.fill()
    for (sx, sy) in ((150, 1700), (700, 1640), (950, 1800), (400, 1850)):
        ellipse(sx, sy, 120, 20, (0.85, 0.9, 1.0) if not night else (0.6, 0.66, 0.88))

def draw_confetti(tt):
    cols_ = [(0.95, 0.3, 0.35), (1, 0.82, 0.2), (0.3, 0.6, 0.95), (0.4, 0.8, 0.4), (0.85, 0.45, 0.9), (1, 0.55, 0.2)]
    for i in range(90):
        sp = 260 + (i % 7) * 40
        x_ = (i * 131.7 + math.sin(tt * 2 + i) * 40) % W; y_ = (i * 223.3 + tt * sp) % (H + 100) - 50
        ctx.save(); ctx.translate(x_, y_); ctx.rotate(tt * (2 + i % 4) + i)
        ctx.rectangle(-9, -5, 18, 10); col(cols_[i % 6]); ctx.fill(); ctx.restore()

def draw_rain(tt):
    ctx.set_source_rgba(0.22, 0.27, 0.38, 0.3); ctx.paint()
    for i in range(140):
        sp = 1500 + (i % 5) * 120
        x_ = (i * 97.3 + tt * 60) % (W + 80) - 40; y_ = (i * 211.7 + tt * sp) % (H + 120) - 60
        line([(x_, y_), (x_ - 10, y_ + 46)], 3, (0.85, 0.9, 1.0), 0.55)
    for i in range(10):
        k_ = (tt * 2.2 + i * 0.37) % 1
        cx_ = (i * 173) % W; cy_ = (900 + (i * 59) % 160) if LANDSCAPE else (1640 + (i * 59) % 260)
        ctx.new_path(); ctx.save(); ctx.translate(cx_, cy_); ctx.scale(10 + k_ * 40, 3 + k_ * 10); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        col((0.9, 0.95, 1.0), 0.6 * (1 - k_)); ctx.set_line_width(3); ctx.stroke()

def draw_flakes(tt, night, mode="normal"):
    if mode in ("none", "fireworks"): return
    if mode == "blizzard":
        ctx.set_source_rgba(0.55, 0.62, 0.78, 0.35); ctx.paint()
        for k_ in range(4):
            for (fx, fy, sp, r, ph) in FLAKES:
                y = (fy + k_ * 333 + sp * 5 * tt) % (H + 40) - 20; x = (fx + k_ * 211 + tt * 1100) % (W + 100) - 50
                line([(x, y), (x - 34 - k_ * 8, y - 12)], r * (1.2 + k_ * 0.4), (1, 1, 1), 0.85)
        ctx.set_source_rgba(0.92, 0.95, 1.0, 0.18 + 0.08 * math.sin(tt * 3)); ctx.paint()
        return
    for (fx, fy, sp, r, ph) in FLAKES:
        if mode == "up": y = (fy - sp * 1.5 * tt) % (H + 40) - 20
        else: y = (fy + sp * tt) % (H + 40) - 20
        x = fx + math.sin(tt * 1.2 + ph) * 25
        circle(x, y, r, (1, 1, 1), a=0.85 if night else 0.95)

# ------------------------------------------------------------------ characters
def eye(x, y, emo, blink, facing, size=1.0):
    if emo == "ko":
        line([(x - 14, y - 14), (x + 14, y + 14)], 6); line([(x + 14, y - 14), (x - 14, y + 14)], 6); return
    if emo == "hurt":
        line([(x - 16, y - 10), (x + 10, y), (x - 16, y + 10)] if facing > 0 else [(x + 16, y - 10), (x - 10, y), (x + 16, y + 10)], 6); return
    if emo in ("joy",):
        arc_line(x, y + 6, 18 * size, math.pi * 1.15, math.pi * 1.85, 7); return
    if blink:
        arc_line(x, y - 4, 18 * size, math.pi * 0.2, math.pi * 0.8, 6); return
    big = 1.25 if emo in ("shock", "scared") else 1.0
    ellipse(x, y, 22 * size * big, 27 * size * big, (1, 1, 1), OUTL, 4)
    ir = (10 if emo in ("shock", "scared") else 15) * size
    dy = 5 if emo == "sad" else 2
    circle(x + facing * 5, y + dy, ir, (0.25, 0.15, 0.1)); circle(x + facing * 5 - 5, y + dy - 7, 5 * size, (1, 1, 1))

def brows(x, y, emo, facing):
    for s in (-1, 1):
        bx = x + s * 38 + facing * 10
        if emo == "sad": line([(bx - 14, y - 40 - s * 6), (bx + 14, y - 40 + s * 6)], 6)
        elif emo == "angry": line([(bx - 18, y - 44 + s * 11), (bx + 18, y - 44 - s * 11)], 10)
        elif emo == "scared": line([(bx - 14, y - 50 - s * 9), (bx + 14, y - 50 + s * 9)], 6)
        elif emo == "hurt": line([(bx - 14, y - 40 - s * 8), (bx + 14, y - 40 + s * 8)], 7)
        elif emo in ("determined", "mean"): line([(bx - 14, y - 44 + s * 7), (bx + 14, y - 44 - s * 7)], 7)
        elif emo == "shock": line([(bx - 14, y - 56), (bx + 14, y - 56)], 6)
        else: arc_line(bx, y - 30, 16, math.pi * 1.25, math.pi * 1.75, 6)

def mouth_draw(x, y, emo, m, w=1.0):
    if m > 0.08:
        h_ = 8 + m * 30
        ctx.save(); ctx.translate(x, y); ctx.scale(w, 1)
        ctx.new_path(); ctx.move_to(-24, 0); ctx.curve_to(-24, h_ * 1.2, 24, h_ * 1.2, 24, 0); ctx.close_path()
        fill_stroke((0.55, 0.12, 0.18), lw=4)
        ellipse(0, h_ * 0.55, 12, h_ * 0.25, (1, 0.5, 0.55)); ctx.restore()
    elif emo == "shock": ellipse(x, y + 6, 12, 15, (0.55, 0.12, 0.18), OUTL, 4)
    elif emo == "scared": ellipse(x, y + 8, 16, 11, (0.55, 0.12, 0.18), OUTL, 4)
    elif emo in ("angry", "hurt"):
        rrect(x - 26, y - 6, 52, 22, 8); fill_stroke((1, 1, 1), lw=4)
        line([(x - 24, y + 5), (x + 24, y + 5)], 3)
        for k_ in (-12, 0, 12): line([(x + k_, y - 4), (x + k_, y + 14)], 2.5)
    elif emo == "ko":
        ctx.new_path(); ctx.move_to(x - 22, y + 6)
        for k_ in range(1, 6): ctx.line_to(x - 22 + k_ * 9, y + 6 + (6 if k_ % 2 else -4))
        col(OUTL); ctx.set_line_width(5); ctx.stroke()
    elif emo == "nervous":
        ctx.new_path(); ctx.move_to(x - 26, y + 4)
        for k_ in range(1, 7): ctx.line_to(x - 26 + k_ * 9, y + 4 + (5 if k_ % 2 else -3))
        col(OUTL); ctx.set_line_width(5); ctx.stroke()
    elif emo == "sad": arc_line(x, y + 22, 20, math.pi * 1.2, math.pi * 1.8, 6)
    elif emo == "mean":
        ctx.new_path(); ctx.move_to(x - 22, y + 4); ctx.curve_to(x - 5, y + 10, x + 10, y + 6, x + 24, y - 10)
        col(OUTL); ctx.set_line_width(6); ctx.stroke()
    else:
        ctx.new_path(); ctx.move_to(x - 22, y - 2); ctx.curve_to(x - 10, y + 18, x + 10, y + 18, x + 22, y - 2)
        if emo in ("joy", "happy", "determined"): ctx.close_path(); fill_stroke((0.55, 0.12, 0.18), lw=4)
        else: col(OUTL); ctx.set_line_width(6); ctx.stroke()

def kid(who, tt, xo=None):
    cfg = CAST[who]; lk = cfg["look"]
    x, walking = char_x(who, tt) if xo is None else (xo, 0)
    if x < -300 or x > W + 300: return None
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    facing = walking or cfg.get("facing", 1)
    dance = emo.startswith("dance"); reach = emo == "reach"
    bounce = abs(math.sin(tt * 9)) * -14 if walking else (abs(math.sin(tt * 9)) * -30 if dance else abs(math.sin(tt * 7)) * -45 if reach else 0)
    jump = 0
    for ln in lines:
        if ln["who"] == who and ln["emo"] in ("shock", "joy") and 0 <= tt - ln["t0"] < 0.4:
            jump = -math.sin((tt - ln["t0"]) / 0.4 * math.pi) * 55
    if emo == "land":
        k_ = min(1.0, (tt - since) / 0.35); jump = -1400 * (1 - k_) ** 2
        if k_ >= 1: jump = math.sin(min(1, (tt - since - 0.35) / 0.25) * math.pi) * 25     # knees bend on impact
    breath = math.sin(tt * 2.5 + len(who)) * 3
    base = GROUND + bounce + jump
    hip = base - 105
    ctx.save()
    sc = lk.get("scale", 1.0) * track_at("size_" + who, tt, 1.0); rowlift = lk.get("lift", 0)   # size_<who>: shrink / grow
    ctx.translate(0, -rowlift); ctx.translate(x, GROUND); ctx.scale(sc, sc)
    if dance: ctx.rotate(math.sin(tt * 9) * 0.1)
    if emo == "ko":
        ctx.translate(facing * 300, -70); ctx.rotate(-facing * 1.5708)
    elif emo == "headspin":                # breakdance: upside down on the head, spinning
        ctx.translate(0, -175); ctx.rotate(math.pi); ctx.translate(0, 362)
        ctx.scale(math.cos(tt * 16) * 0.85 + (0.15 if math.cos(tt * 16) >= 0 else -0.15), 1)
    elif emo in ("punch", "swing", "hit"):
        k_ = min(1.0, (tt - since) / 0.18)
        ctx.rotate({"punch": facing * 0.14, "swing": facing * 0.1, "hit": -facing * 0.25}[emo] * k_)
    ctx.translate(-x, -GROUND)
    # shadow
    ellipse(x, GROUND + 5, 95 * (1 + jump / 300), 18, (0.3, 0.35, 0.6), a=0.18)
    # legs + shoes
    for s in (-1, 1):
        lift = max(0, math.sin(tt * 9 + (0 if s < 0 else math.pi))) * (18 if walking else 36) if (walking or dance) else 0
        kx = 0
        if emo == "kick" and s == facing:
            kp = max(0.0, 1 - abs((tt - since) - 0.22) / 0.22); kx = facing * 75 * kp; lift += 50 * kp
        limb([(x + s * 30, hip), (x + s * 32 + kx, base - 25 - lift)], 30, lk["pants"])
        ellipse(x + s * 34 + facing * 8 + kx, base - 14 - lift, 38, 19, lk.get("shoes", (0.3, 0.25, 0.35)), OUTL, 5)
    # body
    top = hip - 175 + breath
    if lk.get("back_cape"):
        sw_ = math.sin(tt * 3) * 12
        ctx.new_path(); ctx.move_to(x - 70, top + 20); ctx.line_to(x + 70, top + 20)
        ctx.curve_to(x + 120, top + 120, x + 150 + sw_, hip + 40, x + 135 + sw_, base - 40)
        ctx.line_to(x - 135 + sw_, base - 40); ctx.curve_to(x - 150 + sw_, hip + 40, x - 120, top + 120, x - 70, top + 20); ctx.close_path()
        fill_stroke(lk["back_cape"], lw=6)
    rrect(x - 82, top, 164, hip - top + 18, 55); fill_stroke(lk["jacket"])
    if lk.get("camo"):
        ctx.save(); rrect(x - 82, top, 164, hip - top + 18, 55); ctx.clip()
        for k_, (dx, dy, rx, ry, c_) in enumerate(((-50, 30, 34, 20, 0), (30, 60, 40, 22, 1), (-20, 110, 36, 24, 2), (50, 150, 30, 20, 0),
                                                   (-55, 170, 32, 18, 1), (10, 10, 26, 16, 2), (40, 100, 22, 14, 2))):
            ellipse(x + dx, top + dy, rx, ry, lk["camo"][c_])
        ctx.restore(); rrect(x - 82, top, 164, hip - top + 18, 55); col(OUTL); ctx.set_line_width(6); ctx.stroke()
        rrect(x - facing * 50 - 22, top + 40, 44, 16, 3); fill_stroke((0.95, 0.95, 0.95), lw=2)
    if lk.get("emblem"):
        ex0, ey0 = x + facing * 6, top + 75
        circle(ex0, ey0, 34, lk.get("emblem_bg", (0.1, 0.1, 0.12)), OUTL, 4)
        if lk.get("emblem_kind") == "bolt":
            ctx.new_path(); ctx.move_to(ex0 + 6, ey0 - 26); ctx.line_to(ex0 - 14, ey0 + 4); ctx.line_to(ex0, ey0 + 4); ctx.line_to(ex0 - 6, ey0 + 26)
            ctx.line_to(ex0 + 14, ey0 - 4); ctx.line_to(ex0, ey0 - 4); ctx.close_path(); col(lk["emblem"]); ctx.fill()
        elif lk.get("emblem_kind") == "letter":
            txt(lk.get("emblem_text", "M"), ex0, ey0, 40, lk["emblem"])
        else:
            star(ex0, ey0, 26, lk["emblem"], 1.0, -math.pi / 2)
    line([(x + facing * 6, top + 30), (x + facing * 6, hip + 5)], 4, tuple(v * 0.7 for v in lk["jacket"]))
    if lk.get("patch"):
        rrect(x - facing * 45 - 18, top + 90, 36, 32, 6); fill_stroke(lk["patch"], lw=4)
        for i in range(3): line([(x - facing * 45 - 12 + i * 12, top + 92), (x - facing * 45 - 12 + i * 12, top + 120)], 2, OUTL)
    if lk.get("apron"):
        rrect(x - 62, top + 40, 124, hip - top - 10, 20); fill_stroke(lk["apron"], lw=4)
    if lk.get("chain"):
        for k_ in range(9):
            a_ = math.pi * (0.15 + k_ * 0.0875); circle(x + math.cos(a_) * 62, top + 10 + math.sin(a_) * 95, 9, (1, 0.8, 0.2), OUTL, 3)
        circle(x, top + 110, 20, (1, 0.8, 0.2), OUTL, 4)
    if lk.get("badge"):
        star(x + 40, top + 60, 18, (1, 0.85, 0.2)); circle(x + 40, top + 60, 18, None, OUTL, 3)
    if lk.get("tie"):
        ctx.new_path(); ctx.move_to(x - 12, top + 14); ctx.line_to(x + 12, top + 14); ctx.line_to(x + 16, top + 110)
        ctx.line_to(x, top + 130); ctx.line_to(x - 16, top + 110); ctx.close_path(); fill_stroke(lk["tie"], lw=4)
    ellipse(x, top + 8, 60, 18, lk.get("collar", tuple(min(1, v * 1.25) for v in lk["jacket"])), OUTL, 4)
    # arms
    sh = top + 45
    wave_a = math.sin(tt * 10) * 0.35
    if emo == "punch":
        k_ = min(1.0, (tt - since) / 0.12)
        arms = [(-0.7, 1.3), (facing * (0.6 + 1.0 * k_), -facing * 0.6 * (1 - k_))]
        if facing < 0: arms = [(facing * (0.6 + 1.0 * k_), -facing * 0.6 * (1 - k_)), (0.7, -1.3)]
    elif emo == "swing":
        k_ = min(1.0, (tt - since) / 0.22)
        arms = [(-0.5, 0.8), (facing * (2.9 - 1.6 * k_), 0)]
    elif emo == "hit":
        arms = [(-2.0 + math.sin(tt * 30) * 0.2, 0.6), (2.0 - math.sin(tt * 30) * 0.2, -0.6)]
    elif emo == "guard":
        arms = [(facing * 1.9, facing * 1.6), (facing * 2.1, facing * 1.4)]
    elif emo == "roar":
        arms = [(-2.7, 0.2), (2.7, -0.2)]
    elif emo == "scared":
        tr_ = math.sin(tt * 40) * 0.06
        arms = [(facing * 2.2 + tr_, facing * 1.5), (facing * 2.0 - tr_, facing * 1.7)]
    elif emo == "land":
        arms = [(-2.4, 0.4), (facing * 2.6, -facing * 0.2)] if (tt - since) < 0.35 else [(-1.0, 0.6), (facing * 1.3, -facing * 0.5)]
    elif emo == "ko":
        arms = [(-1.4, 0), (1.4, 0)]
    elif dance: arms = [(-2.3 - math.sin(tt * 9) * 0.6, 0.3), (2.3 - math.sin(tt * 9) * 0.6, -0.3)]
    elif reach: arms = [(-2.95, 0.05), (2.95, -0.05)]
    elif emo == "shock" and lk.get("desk"): arms = [(-2.2, 0.4), (2.2, -0.4)]
    elif emo == "shock": arms = [(-2.5, 0), (2.5, 0)]
    elif emo == "joy": arms = [(-2.6 + wave_a, 0), (2.6 - wave_a, 0)]
    elif emo == "wave" or (emo == "happy" and m > 0.08): arms = [(-0.35, 0), (facing * (2.5 + wave_a), 0)]
    elif emo == "determined": arms = [(-0.35, 0), (facing * 1.0, facing * 2.0)]
    elif emo == "sad": arms = [(-0.12, 0), (0.12, 0)]
    elif emo == "point": arms = [(-0.35, 0), (facing * 1.5, 0)]
    elif emo == "mean": arms = [(-0.9, 1.6), (facing * 1.5, 0)]
    elif emo == "throw": arms = [(-0.35, 0), (-facing * 2.7, 0)]
    elif emo == "sorry": arms = [(-0.35, 0), (facing * 2.4, facing * 1.5)]
    elif emo in ("down", "nervous"): arms = [(-0.12, 0), (0.12, 0)]
    elif emo == "facepalm": arms = [(-0.35, 0), (0.12, 0)]
    elif emo == "hands_hips": arms = [(-0.9, 1.6), (0.9, -1.6)]
    elif emo == "shake": arms = [(-0.35, 0), (facing * (1.25 + 0.3 * math.sin(tt * 28)), -facing * 0.7)]
    elif emo in ("hold", "hold_shock", "hold_sad"): arms = [(-0.35, 0), (facing * 1.25, -facing * 0.7)]
    elif emo == "cover": arms = [(-2.55, -0.55), (2.55, 0.55)]
    elif walking: arms = [(-0.3 - math.sin(tt * 9) * 0.35, 0), (0.3 - math.sin(tt * 9) * 0.35, 0)]
    else: arms = [(-0.3, 0.15), (0.3, -0.15)]
    hands = []
    for i, (a, bend) in enumerate(arms):
        sx = x + (-1 if i == 0 else 1) * 70
        al_ = lk.get("arm_len", 1.0)
        ex_, ey_ = sx + math.sin(a) * 70 * al_, sh + math.cos(a) * 70 * al_
        hx, hy = ex_ + math.sin(a + bend) * 60 * al_, ey_ + math.cos(a + bend) * 60 * al_
        limb([(sx, sh), (ex_, ey_), (hx, hy)], 30, lk["jacket"])
        circle(hx, hy, 22, lk.get("mittens", (0.95, 0.3, 0.35)), OUTL, 5)
        hands.append((hx, hy))
    item = prop_at(who, tt)
    OVER_HEAD = ("kite",)            # props held high are drawn after the head so the head doesn't hide them
    if item and item not in OVER_HEAD: draw_prop(item, hands[1][0], hands[1][1], tt)
    # head
    tilt = math.sin(tt * 1.7 + len(who)) * 0.04 + (m * 0.05 * math.sin(tt * 12))
    hyc = top - 92 + breath
    ctx.save(); ctx.translate(x, top); ctx.rotate(tilt); ctx.translate(-x, -top)
    hair = lk.get("hair")
    if lk.get("hair_style") == "pigtails":
        for s in (-1, 1):
            circle(x + s * 118, hyc + 25, 40, hair, OUTL, 5)
            circle(x + s * 95, hyc + 10, 12, lk.get("bow", (1, 0.4, 0.6)), OUTL, 4)
    if lk.get("hair_style") == "bun": circle(x + 10, hyc - 120, 44, hair, OUTL, 5)
    if lk.get("cape"):
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(x + s_ * 30, top + 30); ctx.line_to(x + s_ * 175, hyc - 70); ctx.line_to(x + s_ * 120, top + 70); ctx.close_path()
            fill_stroke(lk["cape"], lw=5)
            ctx.new_path(); ctx.move_to(x + s_ * 45, top + 30); ctx.line_to(x + s_ * 150, hyc - 40); ctx.line_to(x + s_ * 110, top + 50); ctx.close_path()
            col(lk.get("cape_in", (0.75, 0.08, 0.15))); ctx.fill()
    if lk.get("hair_style") == "long" and hair:
        rrect(x - 120, hyc - 60, 240, 210, 60); fill_stroke(hair, lw=5)
    if lk.get("ruff"):
        ctx.new_path()
        for k_ in range(17):
            a_ = math.pi * (k_ / 16); r_ = 120 if k_ % 2 == 0 else 85
            ctx.line_to(x - math.cos(a_) * r_ * 1.25, top + 18 + math.sin(a_) * r_ * 0.45)
        ctx.close_path(); fill_stroke(lk["ruff"], lw=4)
    if lk.get("wolf"):
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(x + s_ * 30, hyc - 95); ctx.line_to(x + s_ * 100, hyc - 200); ctx.line_to(x + s_ * 108, hyc - 50); ctx.close_path(); fill_stroke(lk["wolf"], lw=5)
            ctx.new_path(); ctx.move_to(x + s_ * 55, hyc - 90); ctx.line_to(x + s_ * 95, hyc - 165); ctx.line_to(x + s_ * 98, hyc - 75); ctx.close_path(); col((0.9, 0.65, 0.65)); ctx.fill()
            ctx.new_path(); ctx.move_to(x + s_ * 98, hyc - 5); ctx.line_to(x + s_ * 140, hyc + 18); ctx.line_to(x + s_ * 108, hyc + 35); ctx.line_to(x + s_ * 138, hyc + 58)
            ctx.line_to(x + s_ * 92, hyc + 72); ctx.close_path(); fill_stroke(lk["wolf"], lw=4)
    if lk.get("snakes"):
        for k_ in range(7):
            a_ = math.pi * (1.02 + k_ * 0.16)
            bx_, by_ = x + math.cos(a_) * 90, hyc + math.sin(a_) * 90
            ex_, ey_ = x + math.cos(a_) * 168, hyc + math.sin(a_) * 168 + math.sin(tt * 4 + k_) * 9
            mid = ((bx_ + ex_) / 2 + math.sin(k_ * 1.7) * 26, (by_ + ey_) / 2 + math.cos(k_ * 1.3) * 18)
            line([(bx_, by_), mid, (ex_, ey_)], 30, OUTL); line([(bx_, by_), mid, (ex_, ey_)], 19, lk["snakes"])
            circle(ex_, ey_, 20, lk["snakes"], OUTL, 4)
            circle(ex_ - 7, ey_ - 4, 4, (1, 0.85, 0.2)); circle(ex_ + 7, ey_ - 4, 4, (1, 0.85, 0.2))
            if int(tt * 3 + k_) % 3 == 0: line([(ex_, ey_ + 16), (ex_, ey_ + 30)], 3, (0.9, 0.2, 0.3))
    circle(x, hyc, 110, lk["skin"], OUTL, 6)
    for s in (-1, 1): ellipse(x + s * 112, hyc + 10, 16, 22, lk["skin"], OUTL, 5)
    if hair and lk.get("hair_style") in ("pigtails", "short", "bun", "long"):
        ctx.new_path(); ctx.arc(x, hyc, 116, math.pi + 0.35, 2 * math.pi - 0.35)
        ctx.curve_to(x + 80, hyc - 40, x + 40, hyc - 70, x + 10, hyc - 40)
        ctx.curve_to(x - 20, hyc - 70, x - 60, hyc - 50, x - 92, hyc - 25)
        ctx.close_path(); fill_stroke(hair, lw=5)
    if lk.get("hair_style") == "bald":
        for s_ in (-1, 1): ellipse(x + s_ * 95, hyc - 25, 26, 40, hair, OUTL, 4)
    if "cap" in lk:
        ctx.new_path(); ctx.arc(x, hyc - 25, 114, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(lk["cap"])
        rrect(x + (-10 if facing > 0 else -150), hyc - 40, 160, 26, 12); fill_stroke(lk["cap"])
    if "party_hat" in lk:
        ph_ = lk["party_hat"]
        ctx.new_path(); ctx.move_to(x - 58, hyc - 92); ctx.line_to(x + 10, hyc - 280); ctx.line_to(x + 62, hyc - 96); ctx.close_path(); fill_stroke(ph_, lw=5)
        for q_ in range(1, 3): line([(x - 58 + q_ * 22, hyc - 92 - q_ * 62), (x + 62 - q_ * 17, hyc - 96 - q_ * 61)], 6, (1, 1, 1))
        circle(x + 10, hyc - 284, 20, (1, 0.85, 0.2), OUTL, 4)
    if "ranger_hat" in lk:
        ellipse(x, hyc - 70, 175, 32, lk["ranger_hat"], OUTL, 5)
        ctx.new_path(); ctx.move_to(x - 80, hyc - 75); ctx.line_to(x - 60, hyc - 175); ctx.line_to(x + 60, hyc - 175); ctx.line_to(x + 80, hyc - 75); ctx.close_path(); fill_stroke(lk["ranger_hat"])
        rrect(x - 80, hyc - 105, 160, 22, 4); col((0.45, 0.3, 0.15)); ctx.fill()
    if "tophat" in lk:
        rrect(x - 75, hyc - 270, 150, 175, 10); fill_stroke(lk["tophat"])
        ctx.rectangle(x - 75, hyc - 135, 150, 26); col((0.85, 0.7, 0.2)); ctx.fill()
        rrect(x - 130, hyc - 108, 260, 28, 12); fill_stroke(lk["tophat"])
    if "beanie" in lk:
        ctx.new_path(); ctx.arc(x, hyc - 30, 112, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(lk["beanie"])
        rrect(x - 118, hyc - 52, 236, 42, 20); fill_stroke(tuple(min(1, v * 1.3) for v in lk["beanie"]))
        circle(x, hyc - 150, 26, (1, 1, 1), OUTL, 5)
    if lk.get("helmet_wings"):
        hc_ = lk["helmet_wings"]
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(x + s_ * 100, hyc - 60)
            ctx.curve_to(x + s_ * 150, hyc - 110, x + s_ * 175, hyc - 160, x + s_ * 160, hyc - 200)
            ctx.curve_to(x + s_ * 150, hyc - 160, x + s_ * 135, hyc - 140, x + s_ * 115, hyc - 120)
            ctx.curve_to(x + s_ * 140, hyc - 140, x + s_ * 150, hyc - 120, x + s_ * 104, hyc - 80); ctx.close_path(); fill_stroke((0.97, 0.97, 0.97), lw=4)
        ctx.new_path(); ctx.arc(x, hyc - 25, 113, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(hc_)
        rrect(x - 118, hyc - 45, 236, 30, 12); fill_stroke(tuple(v * 0.85 for v in hc_))
        for k_ in range(5): circle(x - 90 + k_ * 45, hyc - 30, 5, (0.95, 0.8, 0.3))
    if lk.get("laurel"):
        for s_ in (-1, 1):
            for k_ in range(6):
                a_ = math.pi * (1.5 + s_ * (0.12 + k_ * 0.1))
                lx_, ly_ = x + math.cos(a_) * 112, hyc - 20 + math.sin(a_) * 104
                ctx.save(); ctx.translate(lx_, ly_); ctx.rotate(a_ + s_ * 0.6); ctx.scale(20, 9); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
                fill_stroke(lk["laurel"], lw=3)
    if lk.get("feather_cap"):
        fc_ = lk["feather_cap"]
        ctx.new_path(); ctx.move_to(x - 120, hyc - 45); ctx.curve_to(x - 80, hyc - 150, x + 40, hyc - 160, x + facing * 170, hyc - 95)
        ctx.line_to(x + 115, hyc - 45); ctx.close_path(); fill_stroke(fc_)
        rrect(x - 120, hyc - 58, 240, 24, 10); fill_stroke(tuple(v * 0.8 for v in fc_))
        ctx.new_path(); ctx.move_to(x - facing * 60, hyc - 70); ctx.curve_to(x - facing * 90, hyc - 160, x - facing * 140, hyc - 190, x - facing * 170, hyc - 200)
        ctx.curve_to(x - facing * 130, hyc - 150, x - facing * 100, hyc - 110, x - facing * 60, hyc - 70); fill_stroke((0.9, 0.2, 0.2), lw=3)
    if lk.get("tricorn"):
        tc_ = lk["tricorn"]
        ctx.new_path(); ctx.move_to(x - 160, hyc - 60); ctx.curve_to(x - 100, hyc - 40, x + 100, hyc - 40, x + 160, hyc - 60)
        ctx.curve_to(x + 120, hyc - 150, x + 60, hyc - 190, x, hyc - 170); ctx.curve_to(x - 60, hyc - 190, x - 120, hyc - 150, x - 160, hyc - 60)
        ctx.close_path(); fill_stroke(tc_)
        ctx.new_path(); ctx.move_to(x - 150, hyc - 62); ctx.curve_to(x - 100, hyc - 44, x + 100, hyc - 44, x + 150, hyc - 62); col((0.95, 0.8, 0.3)); ctx.set_line_width(6); ctx.stroke()
        circle(x, hyc - 110, 20, (1, 1, 1), OUTL, 3); line([(x - 10, hyc - 100), (x + 10, hyc - 120)], 3); line([(x - 10, hyc - 120), (x + 10, hyc - 100)], 3)
    if lk.get("mummy"):
        ctx.save(); ctx.new_path(); ctx.arc(x, hyc, 107, 0, 2 * math.pi); ctx.clip()
        for k_ in range(8):
            yy = hyc - 118 + k_ * 32
            if abs(yy - (hyc + 6)) < 30: continue
            ctx.save(); ctx.translate(x, yy); ctx.rotate(0.13 * (-1) ** k_); ctx.rectangle(-140, -15, 280, 30); ctx.restore()
            col((0.93, 0.89, 0.78)); ctx.fill_preserve(); col((0.68, 0.62, 0.52)); ctx.set_line_width(3); ctx.stroke()
        ctx.restore(); circle(x, hyc, 110, None, OUTL, 6)
    if lk.get("stitches"):
        line([(x - 70, hyc - 60), (x + 10, hyc - 72)], 4)
        for k_ in range(5): line([(x - 62 + k_ * 17, hyc - 74), (x - 58 + k_ * 17, hyc - 56)], 3)
    if lk.get("ninja"):
        ctx.save(); ctx.new_path(); ctx.arc(x, hyc, 107, 0, 2 * math.pi); ctx.clip()
        ctx.rectangle(x - 120, hyc - 130, 240, 260); col(lk["ninja"]); ctx.fill()
        rrect(x - 115, hyc - 32, 230, 76, 34); col(lk["skin"]); ctx.fill()
        ctx.restore(); circle(x, hyc, 110, None, OUTL, 6)
        rrect(x - 116, hyc - 60, 232, 26, 8); fill_stroke(lk.get("band", (0.85, 0.15, 0.2)), lw=4)
        for k_ in (-1, 1): line([(x - facing * 110, hyc - 48), (x - facing * 165, hyc - 48 + k_ * 30 + math.sin(tt * 6 + k_) * 8)], 12, lk.get("band", (0.85, 0.15, 0.2)))
    fx = 0 if LOOKCAM and not walking else facing * 12; ey = hyc + 8
    blink = ((tt + len(who) * 0.9) % 3.2) < 0.13
    femo = {"scared": "scared", "land": "angry", "roar": "angry", "punch": "angry", "swing": "angry", "guard": "angry", "hit": "hurt", "ko": "ko", "kick": "determined", "reach": "determined", "dance": "joy", "dance_shock": "shock", "dance_worried": "nervous", "think": "normal", "nervous": "nervous", "facepalm": "sad", "hands_hips": "annoyed", "shake": "determined", "hold_shock": "shock", "hold": "happy", "hold_sad": "sad", "down": "sad", "sorry": "sad", "throw": "determined"}.get(emo, emo)
    if lk.get("clown"):
        for s_ in (-1, 1):
            ex_ = x + s_ * 40 + fx
            ctx.new_path(); ctx.move_to(ex_, ey - 58); ctx.line_to(ex_ + 26, ey); ctx.line_to(ex_, ey + 58); ctx.line_to(ex_ - 26, ey); ctx.close_path()
            col(lk["clown"]); ctx.fill()
        arc_line(x + fx * 1.2, hyc + 30, 52, math.pi * 0.12, math.pi * 0.88, 16, (0.85, 0.1, 0.15))
    if lk.get("domino"):
        rrect(x + fx - 100, ey - 34, 200, 62, 28); fill_stroke(lk["domino"], lw=4)
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(x + fx + s_ * 98, ey - 20); ctx.line_to(x + fx + s_ * 125, ey - 40); ctx.line_to(x + fx + s_ * 100, ey + 6); ctx.close_path(); col(lk["domino"]); ctx.fill()
    if not lk.get("hollow_eyes") and not (lk.get("blank_eyes") and femo not in ("angry", "determined", "hurt")): brows(x, ey, femo, facing)
    if lk.get("blank_eyes"):           # pale eyes with no pupils
        for s_ in (-1, 1):
            if femo == "ko": eye(x + s_ * 40 + fx, ey, "ko", False, 0)
            else: ellipse(x + s_ * 40 + fx, ey, 19, 15 if femo in ("angry", "determined") else 24, (0.97, 0.97, 0.94), OUTL, 4)
    elif lk.get("hollow_eyes"):
        for s_ in (-1, 1):
            ctx.new_path(); ctx.save(); ctx.translate(x + s_ * 40 + fx, ey + 2); ctx.rotate(s_ * 0.25); ctx.scale(24, 30); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            col((0.06, 0.05, 0.06)); ctx.fill()
    else:
        for s in (-1, 1): eye(x + s * 40 + fx, ey, femo, blink, 0 if LOOKCAM and not walking else facing)
    if lk.get("cyborg"):
        sd = -facing
        ctx.save(); ctx.new_path(); ctx.arc(x, hyc, 107, 0, 2 * math.pi); ctx.clip()
        ctx.new_path(); ctx.move_to(x + fx, hyc - 120); ctx.line_to(x + fx + sd * 15, hyc + 120); ctx.line_to(x + sd * 130, hyc + 120); ctx.line_to(x + sd * 130, hyc - 120); ctx.close_path()
        col((0.68, 0.7, 0.75)); ctx.fill()
        for k_ in range(4): circle(x + sd * (35 + (k_ % 2) * 40), hyc - 60 + k_ * 40, 5, (0.45, 0.47, 0.52))
        ctx.restore(); circle(x, hyc, 110, None, OUTL, 6)
        line([(x + fx, hyc - 110), (x + fx + sd * 15, hyc + 108)], 4)
        rrect(x + fx - 95, ey - 24, 190, 46, 16); fill_stroke((0.08, 0.08, 0.1), lw=4)
        line([(x + fx - 10, ey - 8), (x + fx + 10, ey - 8)], 5)
        gl = 0.7 + 0.3 * math.sin(tt * 8)
        circle(x + sd * 40 + fx, ey - 1, 16, (1, 0.15, 0.1), a=0.4 * gl); circle(x + sd * 40 + fx, ey - 1, 8, (1, 0.2 + 0.5 * gl, 0.2))
    if lk.get("doll"):
        line([(x - 40 + fx, ey + 28), (x - 52 + fx, ey + 50), (x - 40 + fx, ey + 66), (x - 54 + fx, ey + 86)], 4)
    if not lk.get("ninja") and not lk.get("no_blush"):
        for s in (-1, 1): ellipse(x + s * 70 + fx, hyc + 48, 20, 12, (1, 0.45, 0.5), a=0.45)
    if lk.get("doll"):
        for s in (-1, 1): circle(x + s * 72 + fx, hyc + 46, 17, (0.95, 0.35, 0.4), a=0.85)
    arc_line(x + fx * 1.3, hyc + 34, 8, 0.2, math.pi - 0.2, 4)
    if lk.get("beard"):
        ctx.new_path(); ctx.arc(x, hyc + 5, 112, 0.1 * math.pi, 0.9 * math.pi)
        ctx.curve_to(x - 70, hyc + 40, x + 70, hyc + 40, x + 112 * math.cos(0.1 * math.pi), hyc + 5 + 112 * math.sin(0.1 * math.pi))
        ctx.close_path(); fill_stroke(lk["beard"], lw=5)
        ellipse(x + fx - 22, hyc + 50, 26, 12, lk["beard"], OUTL, 4); ellipse(x + fx + 22, hyc + 50, 26, 12, lk["beard"], OUTL, 4)
    if lk.get("glasses"):
        for s_ in (-1, 1): circle(x + s_ * 40 + fx, ey, 32, None, OUTL, 5)
        line([(x - 8 + fx, ey - 4), (x + 8 + fx, ey - 4)], 5)
    if lk.get("mustache"):
        ctx.new_path(); ctx.move_to(x + fx - 40, hyc + 52); ctx.curve_to(x + fx - 30, hyc + 30, x + fx - 5, hyc + 34, x + fx, hyc + 42)
        ctx.curve_to(x + fx + 5, hyc + 34, x + fx + 30, hyc + 30, x + fx + 40, hyc + 52)
        ctx.curve_to(x + fx + 20, hyc + 50, x + fx, hyc + 52, x + fx - 40, hyc + 52); fill_stroke(lk["mustache"], lw=3)
    if lk.get("hollow_eyes"):
        if m > 0.08: ellipse(x + fx * 1.2, hyc + 64, 14, 4 + m * 10, (0.15, 0.1, 0.1))
        else: line([(x + fx * 1.2 - 20, hyc + 66), (x + fx * 1.2 + 20, hyc + 64)], 4)
    elif lk.get("doll") and m < 0.08:
        line([(x + fx - 24, hyc + 64), (x + fx + 24, hyc + 64)], 4)
        for k_ in range(5): line([(x + fx - 20 + k_ * 10, hyc + 56), (x + fx - 20 + k_ * 10, hyc + 72)], 3)
    elif lk.get("scream") and emo in ("roar", "punch", "swing", "kick", "angry", "guard", "mean", "reach"):   # huge screaming mouth
        mo_ = 0.85 + 0.15 * math.sin(tt * 30)
        ellipse(x + fx, hyc + 66, 50, 66 * mo_, (0.32, 0.05, 0.08), OUTL, 5)
        ellipse(x + fx, hyc + 66 + 36 * mo_, 30, 18, (0.75, 0.25, 0.3))
        for k_ in range(6): circle(x + fx - 35 + k_ * 14, hyc + 66 - 56 * mo_ + abs(k_ - 2.5) * 6, 5, (0.98, 0.98, 0.95))
    elif not lk.get("ninja"): mouth_draw(x + fx * 1.2, hyc + (70 if lk.get("mustache") else 62), femo, m)
    if lk.get("clown"):
        circle(x + fx * 1.3, hyc + 32, 19, (0.9, 0.1, 0.15), OUTL, 4); circle(x + fx * 1.3 - 6, hyc + 26, 5, (1, 0.6, 0.6))
    if lk.get("ghost_hair"):
        hc = lk["ghost_hair"]
        ex_open = x + facing * 40 + fx
        ctx.new_path(); ctx.move_to(x - 118, hyc - 10); ctx.curve_to(x - 118, hyc - 150, x + 118, hyc - 150, x + 118, hyc - 10)
        ctx.line_to(x + 122, hyc + 190); ctx.line_to(x + 85, hyc + 190); ctx.line_to(x + 80, hyc + 20)
        ctx.line_to(ex_open + facing * 34, hyc - 30); ctx.line_to(ex_open - facing * 34, hyc - 30)
        ctx.line_to(ex_open - facing * 30, hyc + 50); ctx.line_to(x - facing * 10, hyc + 175); ctx.line_to(x - 122, hyc + 190); ctx.close_path()
        col(hc); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(5); ctx.stroke()
        for k_ in range(6): line([(x - 100 + k_ * 22, hyc - 60), (x - 104 + k_ * 22, hyc + 150)], 2, (0.2, 0.2, 0.25))
    if lk.get("fangs"):
        mx_, my_ = x + fx * 1.2, hyc + 60
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(mx_ + s_ * 13 - 7, my_); ctx.line_to(mx_ + s_ * 13 + 7, my_); ctx.line_to(mx_ + s_ * 13, my_ + 17); ctx.close_path()
            fill_stroke((1, 1, 1), lw=2.5)
    if emo in ("nervous", "scared"):   # sweat drop
        k = (tt * 0.8) % 1; sx_, sy_ = x - facing * 95, hyc - 40 + k * 30
        ctx.new_path(); ctx.move_to(sx_, sy_ - 26); ctx.curve_to(sx_ + 18, sy_, sx_ + 15, sy_ + 18, sx_, sy_ + 18)
        ctx.curve_to(sx_ - 15, sy_ + 18, sx_ - 18, sy_, sx_, sy_ - 26); fill_stroke((0.55, 0.8, 1.0), (0.3, 0.5, 0.8), 3)
    if emo == "facepalm":
        sx_ = x + 70
        limb([(sx_, sh), (x + 90, sh - 40), (x + 20 + fx, ey - 4)], 30, lk["jacket"])
        ellipse(x + 20 + fx, ey - 4, 48, 34, lk.get("mittens", (0.95, 0.3, 0.35)), OUTL, 5)
    if emo == "cover":   # both hands over the face
        for s_ in (-1, 1):
            ellipse(x + s_ * 38 + fx, ey + 6, 44, 56, lk.get("mittens", (0.95, 0.3, 0.35)), OUTL, 5)
            for q_ in range(3): line([(x + s_ * 38 + fx - 22 + q_ * 22, ey - 40), (x + s_ * 38 + fx - 22 + q_ * 22, ey - 12)], 3)
        if lk.get("tears", True):
            k = (tt * 1.3) % 1; ellipse(x + fx, ey + 64 + k * 50, 7, 11, (0.45, 0.75, 1.0), a=1 - k)
    if emo == "sad":   # tears
        for s_ in (-1, 1):
            k = (tt * 1.3 + (s_ + 1) * 0.3) % 1
            ellipse(x + s_ * 40 + fx, ey + 28 + k * 60, 7, 11, (0.45, 0.75, 1.0), a=1 - k)
    ctx.restore()
    if item in OVER_HEAD: draw_prop(item, hands[1][0], hands[1][1], tt)
    if lk.get("desk"):   # school desk in front of the kid (hides the legs, looks like sitting)
        dt = hip - 6
        rrect(x - 150, dt, 300, 30, 8); fill_stroke((0.85, 0.6, 0.32), lw=5)
        rrect(x - 135, dt + 28, 270, GROUND - dt - 40, 6); fill_stroke((0.72, 0.48, 0.25), lw=5)
        line([(x - 110, dt + 60), (x + 110, dt + 60)], 3, (0.6, 0.38, 0.18))
    ctx.restore()
    return (x, GROUND - rowlift + (hyc - (280 if "tophat" in lk else 180 if "ranger_hat" in lk else 120) - GROUND) * sc)

def taper(pts, w0, w1, fill, lw=6):
    """Filled tapered stroke along a polyline (tails, necks)."""
    L = []; R = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        qx, qy = pts[min(i + 1, n - 1)]; ox, oy = pts[max(i - 1, 0)]
        dx, dy = qx - ox, qy - oy; d = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        L.append((px - dy / d * w, py + dx / d * w)); R.append((px + dy / d * w, py - dx / d * w))
    ctx.new_path(); ctx.move_to(*L[0])
    for p in L[1:]: ctx.line_to(*p)
    for p in reversed(R): ctx.line_to(*p)
    ctx.close_path(); fill_stroke(fill, lw=lw)

def bez(a, b, c, n=12):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in (i / (n - 1) for i in range(n))]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "creatures_real.py")).read())   # realistic creatures, facility, hit FX

def beast(who, tt):
    cfg = CAST[who]; lk = cfg["look"]
    x, walking = char_x(who, tt)
    if x < -600 or x > W + 600: return None
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    f = walking or cfg.get("facing", -1)
    sc = lk.get("scale", 1.0); body = lk.get("body", (0.42, 0.46, 0.28)); dk = tuple(v * 0.7 for v in body)
    belly = lk.get("belly", (0.72, 0.68, 0.45)); el = min(1.0, (tt - since) / 0.18)
    breath = math.sin(tt * 2.2 + len(who)) * 5
    ko = emo == "ko"; lunge = 0; tilt = 0; drop = 0; shake = 0
    if emo == "punch": lunge = f * 90 * math.sin(min(1, (tt - since) / 0.35) * math.pi)
    if emo == "hit": tilt = -f * 0.1 * el; lunge = -f * 30 * el
    if emo == "roar": shake = math.sin(tt * 40) * 4; tilt = -f * 0.06
    if ko: drop = 95 * el; tilt = f * 0.05
    ctx.save(); ctx.translate(x + lunge + shake, GROUND); ctx.scale(sc, sc); ctx.rotate(tilt); ctx.translate(0, drop)
    by = -250 + breath * 0.4      # body centre (local coords, ground = 0)
    ellipse(0, 6 - drop, 330, 30, (0.1, 0.1, 0.12), a=0.25)
    # tail
    wag = math.sin(tt * 3) * 25 + (f * -120 * math.sin(min(1, (tt - since) / 0.4) * math.pi) if emo == "swing" else 0)
    taper(bez((-f * 190, by + 10), (-f * 380, by + 60 + wag * 0.4), (-f * 520, -50 + wag)), 120, 18, body)
    for k_ in range(5):
        tx_, ty_ = bez((-f * 190, by + 10), (-f * 380, by + 60 + wag * 0.4), (-f * 520, -50 + wag), 6)[k_]
        ctx.new_path(); ctx.move_to(tx_ - 16, ty_ - 40 + k_ * 6); ctx.line_to(tx_, ty_ - 78 + k_ * 10); ctx.line_to(tx_ + 16, ty_ - 40 + k_ * 6); ctx.close_path(); fill_stroke(dk, lw=4)
    # legs (far pair first, darker)
    def leg(lx, near, ph):
        lift_ = max(0, math.sin(tt * 8 + ph)) * 40 if walking else 0
        reach_ = 0
        if emo == "swing" and near and lx * f > 0: reach_ = 1 - abs(min(1, (tt - since) / 0.4) * 2 - 1)
        h_ = 40 if ko else 0
        c_ = body if near else dk
        top_ = (lx, by + 60)
        if reach_:
            foot = (lx + f * 200 * reach_, by - 40 * reach_)
            limb([top_, ((top_[0] + foot[0]) / 2, by + 10), foot], 74, c_)
            for q_ in (-1, 0, 1): ctx.new_path(); ctx.move_to(foot[0] + f * 30, foot[1] + q_ * 20 - 6); ctx.line_to(foot[0] + f * 70, foot[1] + q_ * 26); ctx.line_to(foot[0] + f * 30, foot[1] + q_ * 20 + 6); ctx.close_path(); fill_stroke((0.95, 0.93, 0.85), lw=3)
            return
        foot = (lx + f * 10, -30 - lift_ - h_ * 0.4)
        limb([top_, (lx - f * 20, -130 - lift_ * 0.6 + h_), foot], 80, c_)
        ellipse(foot[0] + f * 14, foot[1] + 14, 58, 26, c_, OUTL, 5)
        for q_ in (-1, 0, 1): ctx.new_path(); ctx.move_to(foot[0] + f * 50 + q_ * 18, foot[1] + 4); ctx.line_to(foot[0] + f * 78 + q_ * 18, foot[1] + 22); ctx.line_to(foot[0] + f * 44 + q_ * 18, foot[1] + 26); ctx.close_path(); fill_stroke((0.95, 0.93, 0.85), lw=3)
    leg(-f * 110, False, 1.6); leg(f * 170, False, 0.0)
    # body
    ellipse(0, by, 270, 150, body, OUTL, 7)
    ctx.save(); ctx.new_path(); ctx.save(); ctx.translate(0, by); ctx.scale(270, 150); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    ellipse(f * 20, by + 120, 230, 80, belly)
    for k_ in range(6): line([(f * (-140 + k_ * 50), by + 60), (f * (-130 + k_ * 50), by + 140)], 3, tuple(v * 0.85 for v in belly))
    for (sx_, sy_, ln_) in ((-60, -40, 70), (40, -80, 50), (110, 10, 60)):      # old scars
        line([(f * sx_, by + sy_), (f * (sx_ + ln_), by + sy_ + 30)], 5, (0.75, 0.55, 0.45))
        for q_ in range(3): line([(f * (sx_ + 15 + q_ * 18), by + sy_ + 2 + q_ * 8), (f * (sx_ + 8 + q_ * 18), by + sy_ + 22 + q_ * 8)], 3, (0.75, 0.55, 0.45))
    ctx.restore(); ellipse(0, by, 270, 150, None, OUTL, 7)
    # back spikes / adapted armour plates
    for k_ in range(7):
        a_ = math.pi * (1.15 + k_ * 0.11); px_, py_ = math.cos(a_) * 262 * -f, by + math.sin(a_) * 146
        if lk.get("armor"):
            ctx.save(); ctx.translate(px_, py_ + 18); ctx.rotate((a_ - 1.5 * math.pi) * -f)
            rrect(-46, -40, 92, 64, 18); fill_stroke((0.6, 0.64, 0.7), lw=5); circle(-26, -18, 6, (0.85, 0.88, 0.92)); circle(26, -18, 6, (0.85, 0.88, 0.92))
            ctx.restore()
        ctx.new_path(); ctx.move_to(px_ - 22, py_ + 8); ctx.line_to(px_ + f * 6, py_ - 70 - (k_ % 2) * 18); ctx.line_to(px_ + 22, py_ + 8); ctx.close_path()
        fill_stroke((0.82, 0.8, 0.7) if lk.get("armor") else dk, lw=4)
    if lk.get("armor"):
        for k_ in range(3): ellipse(f * (-80 + k_ * 90), by - 30 + abs(k_ - 1) * 25, 60, 34, (0.6, 0.64, 0.7), OUTL, 4)
        gl_ = (tt * 0.7) % 1
        if gl_ < 0.25: line([(f * (-160 + gl_ * 1200), by - 120), (f * (-120 + gl_ * 1200), by + 40)], 10, (1, 1, 1), 0.5)
    leg(-f * 150, True, 0.0); leg(f * 130, True, 1.6)
    # neck + head
    hx_, hy_ = f * 330, by - 120 + (60 if ko else 0)
    if emo == "roar": hy_ -= 40
    taper([(f * 180, by - 40), (f * 260, by - 90), (hx_, hy_)], 150, 120, body)
    jaw = 0.55 if emo in ("roar", "punch") else 0.28 if emo in ("angry", "mean", "guard", "swing") else 0.1 + m * 0.5
    if ko: jaw = 0.15
    ctx.save(); ctx.translate(hx_, hy_)
    # lower jaw (rotates open)
    ctx.save(); ctx.rotate(f * jaw * 0.8)
    ctx.new_path(); ctx.move_to(-f * 40, 30); ctx.line_to(f * 170, 30); ctx.curve_to(f * 190, 40, f * 180, 70, f * 150, 72); ctx.line_to(-f * 50, 70); ctx.close_path(); fill_stroke(belly, lw=6)
    for k_ in range(6): ctx.new_path(); ctx.move_to(f * (10 + k_ * 26), 30); ctx.line_to(f * (22 + k_ * 26), 4); ctx.line_to(f * (34 + k_ * 26), 30); ctx.close_path(); fill_stroke((0.98, 0.97, 0.9), lw=2.5)
    ctx.restore()
    if jaw > 0.2: ellipse(f * 90, 38, 80, 24 * jaw * 2, (0.45, 0.08, 0.1))
    # upper skull + snout
    ctx.save(); ctx.rotate(-f * jaw * 0.25)
    ctx.new_path(); ctx.move_to(-f * 90, -70); ctx.curve_to(-f * 20, -110, f * 90, -90, f * 150, -40); ctx.curve_to(f * 205, -20, f * 210, 20, f * 185, 34)
    ctx.line_to(-f * 60, 40); ctx.curve_to(-f * 110, 20, -f * 120, -40, -f * 90, -70); ctx.close_path(); fill_stroke(body, lw=6)
    for k_ in range(6): ctx.new_path(); ctx.move_to(f * (20 + k_ * 26), 32); ctx.line_to(f * (32 + k_ * 26), 60); ctx.line_to(f * (44 + k_ * 26), 32); ctx.close_path(); fill_stroke((0.98, 0.97, 0.9), lw=2.5)
    circle(f * 182, -6, 7, (0.15, 0.1, 0.1))                                   # nostril
    for k_ in range(4): ctx.new_path(); ctx.move_to(-f * (60 - k_ * 30), -84 + k_ * 4); ctx.line_to(-f * (48 - k_ * 30), -128 + k_ * 6); ctx.line_to(-f * (36 - k_ * 30), -80 + k_ * 4); ctx.close_path(); fill_stroke(dk, lw=3)
    # eyes: one big + two small, glowing
    for (ex0, ey0, r_) in ((40, -40, 22), (-10, -55, 12), (82, -50, 10)):
        if ko:
            line([(f * ex0 - r_ * 0.7, ey0 - r_ * 0.7), (f * ex0 + r_ * 0.7, ey0 + r_ * 0.7)], 5); line([(f * ex0 + r_ * 0.7, ey0 - r_ * 0.7), (f * ex0 - r_ * 0.7, ey0 + r_ * 0.7)], 5)
            continue
        sq_ = 0.45 if emo == "hit" else 1.0
        ctx.new_path(); ctx.save(); ctx.translate(f * ex0, ey0); ctx.scale(r_, r_ * sq_); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); fill_stroke((1, 0.82, 0.15), lw=4)
        ellipse(f * ex0 + f * 3, ey0, r_ * 0.28, r_ * 0.8 * sq_, (0.1, 0.05, 0.02))
    line([(-f * 30, -78), (f * 75, -66)], 9, dk)                                # heavy brow
    ctx.restore(); ctx.restore()
    ctx.restore()
    return (x + lunge + f * 330 * sc, GROUND + (hy_ - 150) * sc)

def cdog(who, tt, xo=None):
    cfg = CAST[who]; x, walking = char_x(who, tt) if xo is None else (xo, 0)
    if x < -300 or x > W + 300: return None
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    facing = walking or cfg.get("facing", -1)
    c = cfg.get("color", (0.92, 0.72, 0.45)); dark = cfg.get("ear", (0.6, 0.38, 0.2)); old = cfg.get("old", False)
    hop = abs(math.sin(tt * 12)) * -16 if walking else (abs(math.sin(tt * 8)) * -10 if emo == "joy" else 0)
    by = GROUND - 95 + hop
    lw_to = cfg.get("leash")
    if lw_to and lw_to in CAST and char_x(lw_to, tt)[0] > -300:     # leash from the collar to the walker's hand
        dsc_ = cfg.get("scale", 1.0); lx_ = char_x(lw_to, tt)[0]
        cx_ = x + (75 if facing > 0 else -75) * dsc_
        cy_ = GROUND - (95 + 40) * dsc_ + hop * dsc_
        hx_, hy_ = lx_ + (45 if x > lx_ else -45), GROUND - 260 * CAST[lw_to].get("look", {}).get("scale", 1.0)
        ctx.new_path(); ctx.move_to(cx_, cy_); ctx.curve_to(cx_ + (hx_ - cx_) * 0.3, max(cy_, hy_) + 40, hx_ - (hx_ - cx_) * 0.3, max(cy_, hy_) + 40, hx_, hy_)
        col(OUTL); ctx.set_line_width(9); ctx.stroke_preserve(); col(cfg.get("leash_color", (0.9, 0.2, 0.25))); ctx.set_line_width(5); ctx.stroke()
    ctx.save()
    if cfg.get("scale", 1.0) != 1.0: dsc_ = cfg["scale"]; ctx.translate(x, GROUND); ctx.scale(dsc_, dsc_); ctx.translate(-x, -GROUND)
    if facing > 0: ctx.translate(2 * x, 0); ctx.scale(-1, 1)      # drawn facing left; mirror for right
    ellipse(x, GROUND + 4, 110, 16, (0.3, 0.35, 0.6), a=0.18)
    wag = math.sin(tt * 16) * 0.5 if emo != "sad" else 1.6
    if emo == "sad": hop = 0
    tx_, ty_ = x + 95, by - 10
    line([(tx_, ty_), (tx_ + math.cos(-1.0 + wag) * 70, ty_ + math.sin(-1.0 + wag) * 70)], 22, OUTL)
    line([(tx_, ty_), (tx_ + math.cos(-1.0 + wag) * 70, ty_ + math.sin(-1.0 + wag) * 70)], 12, c)
    for i, lx in enumerate((-60, -30, 45, 75)):
        sw = math.sin(tt * 14 + i * 1.6) * 14 if walking else 0
        if emo == "paw" and i == 0:
            limb([(x + lx, by + 10), (x + lx - 60, by - 40)], 22, c); ellipse(x + lx - 66, by - 44, 20, 14, c, OUTL, 4); continue
        limb([(x + lx, by + 10), (x + lx + sw, GROUND - 18)], 22, c)
        ellipse(x + lx + sw - 6, GROUND - 12, 20, 12, c, OUTL, 4)
    ellipse(x + 10, by, 115, 62, c, OUTL, 6)
    ellipse(x + 30, by + 10, 40, 30, (1, 0.92, 0.8))
    hx, hy = x - 95, by - 70 + math.sin(tt * 3) * 3 + (18 if emo == "sad" else 0)
    circle(hx, hy, 66, c, OUTL, 6)
    if old: ellipse(hx - 40, hy + 20, 52, 38, (0.85, 0.85, 0.85)); ellipse(hx - 12, hy - 22, 40, 22, (0.85, 0.85, 0.85), a=0.8)
    ellipse(hx - 58, hy + 22, 40, 28, (1, 0.92, 0.8), OUTL, 5)
    circle(hx - 92, hy + 10, 13, OUTL)
    for s_, ex_ in ((-1, hx - 30), (1, hx + 8)):
        ellipse(ex_, hy - 12, 13, 16, (1, 1, 1), OUTL, 3); circle(ex_ - 3, hy - 10, 7, OUTL); circle(ex_ - 6, hy - 14, 3, (1, 1, 1))
        if emo == "sad" or (old and emo not in ("joy",)):
            ctx.save(); ctx.new_path(); ctx.arc(ex_, hy - 12, 13, 0, 2 * math.pi); ctx.clip()
            ctx.rectangle(ex_ - 15, hy - 30, 30, 15 if emo == "sad" else 11); col(c if not old else (0.85, 0.85, 0.85)); ctx.fill(); ctx.restore()
            line([(ex_ - 13, hy - 15 + (3 if emo == "sad" else 0)), (ex_ + 13, hy - 17)], 3)
        if emo == "sad" and s_ < 0:
            k_ = (tt * 0.8) % 1; ellipse(ex_ - 4, hy + 6 + k_ * 40, 5, 8, (0.45, 0.75, 1.0), a=1 - k_)
    ctx.new_path(); ctx.move_to(hx + 20, hy - 50); ctx.curve_to(hx + 75, hy - 60, hx + 80, hy + 20, hx + 50, hy + 40)
    ctx.curve_to(hx + 30, hy + 10, hx + 15, hy - 20, hx + 20, hy - 50); fill_stroke(dark, lw=5)
    if m > 0.08 or emo == "joy":
        ctx.new_path(); ctx.move_to(hx - 80, hy + 42); ctx.curve_to(hx - 70, hy + 70 + m * 20, hx - 40, hy + 70 + m * 20, hx - 30, hy + 42)
        ctx.close_path(); fill_stroke((0.55, 0.12, 0.18), lw=4); ellipse(hx - 55, hy + 62 + m * 10, 12, 8, (1, 0.5, 0.55))
    else:
        arc_line(hx - 62, hy + 36, 16, 0.2, math.pi - 0.2, 4)
    line([(hx + 20, hy + 55), (hx + 60, hy + 35)], 16, (0.2, 0.5, 0.95)); circle(hx + 34, hy + 62, 9, (1, 0.85, 0.2), OUTL, 3)
    item = prop_at(who, tt)
    if item == "xmas_bow":
        ctx.save(); ctx.translate(hx + 10, hy - 62); draw_prop("xmas_bow", 0, 0, tt); ctx.restore()
    elif item:
        ctx.save(); ctx.translate(hx - 70, hy + 105); ctx.scale(0.9, 0.9); draw_prop(item, 0, 0, tt); ctx.restore()
    ctx.restore()
    return (x - facing * 95 if facing < 0 else x + 95, hy - 70)

TO = (0.18, 0.11, 0.09)            # flat-style outline colour
TLW = 5.5

def t_fill(c, lw=TLW):
    col(c); ctx.fill_preserve(); col(TO); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def t_limb(pts, w, c):
    line(pts, w + 2 * TLW, TO); line(pts, w, c)

def t_hand(x, y, skin, big=1.0):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(30 * big, 25 * big); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); t_fill(skin, 4.5)
    for k_ in (-1, 0, 1): line([(x + k_ * 10 * big, y - 4 * big), (x + k_ * 10 * big, y + 12 * big)], 2.5, TO)

TPOSE = {   # emo -> (arms, face)
    "normal": ("rest", "normal"), "happy": ("rest", "happy"), "joy": ("cheer", "joy"), "laugh": ("rest", "laugh"),
    "smug": ("rest", "smug"), "nervous": ("rest", "nervous"), "shock": ("hands_up", "shock"), "sad": ("rest", "sad"),
    "annoyed": ("cross", "annoyed"), "facepalm": ("facepalm", "nervous"), "whisper": ("whisper", "nervous"),
    "blush": ("rest", "blush"), "point": ("point", "annoyed"), "hold": ("hold", "normal"), "hold_smug": ("hold", "smug"),
    "read": ("hold", "smug"), "oops": ("hold", "nervous"), "hold_shock": ("hold", "shock"), "pass": ("pass", "smug"), "reach": ("pass", "annoyed"),
    "write": ("write", "normal"), "write_nervous": ("write", "nervous"), "raise": ("raise", "happy"), "cross": ("cross", "annoyed"),
    "hands_hips": ("hands_hips", "annoyed"), "cheer": ("cheer", "joy"), "stare": ("rest", "shock"), "shy": ("rest", "blush"),
    "sleep": ("rest", "sleep"), "hold_happy": ("hold", "happy"), "scream": ("hands_up", "nervous"),
}

def teen(who, tt):
    cfg = CAST[who]; lk = cfg["look"]
    x, walking = char_x(who, tt)
    if x < -400 or x > W + 400: return None
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    face_over = 0
    if emo.endswith("_r"): emo, face_over = emo[:-2], 1
    elif emo.endswith("_l"): emo, face_over = emo[:-2], -1
    arms_k, face = TPOSE.get(emo, ("rest", emo))
    facing = walking or face_over or cfg.get("facing", 1)
    seated = lk.get("desk", True)
    if not seated and arms_k == "rest": arms_k = "down"
    sc = lk.get("scale", 1.0); rowlift = lk.get("lift", 0)
    skin = lk.get("skin", (1.0, 0.84, 0.7)); shirt = lk.get("shirt", (0.9, 0.6, 0.2)); hair = lk.get("hair", (0.3, 0.2, 0.12))
    ctx.save()
    ctx.translate(0, -rowlift); ctx.translate(x, GROUND); ctx.scale(sc, sc); ctx.translate(-x, -GROUND)
    breath = math.sin(tt * 2.2 + len(who)) * 2.5
    jump = 0
    for ln in lines:
        if ln["who"] == who and ln["emo"] in ("shock", "joy", "cheer") and 0 <= tt - ln["t0"] < 0.35:
            jump = -math.sin((tt - ln["t0"]) / 0.35 * math.pi) * 22
    if emo == "scream": jump = -abs(math.sin(tt * 15)) * 18                     # panicked bouncing
    desk_y = GROUND - 330
    if lk.get("desk_only"):
        dk = lk.get("desk_color", (0.86, 0.62, 0.37))
        ctx.new_path(); ctx.rectangle(x - 150, desk_y - 150, 300, 150); t_fill((0.6, 0.45, 0.32))     # empty chair back
        for s_ in (-1, 1): line([(x + s_ * 175, desk_y + 200), (x + s_ * 175, GROUND - 10)], 14, (0.42, 0.44, 0.5))
        ctx.new_path(); ctx.rectangle(x - 200, desk_y + 18, 400, 190); t_fill(tuple(v * 0.88 for v in dk))
        ctx.new_path(); ctx.move_to(x - 225, desk_y + 22); ctx.line_to(x - 205, desk_y - 22); ctx.line_to(x + 205, desk_y - 22); ctx.line_to(x + 225, desk_y + 22)
        ctx.close_path(); t_fill(dk)
        ctx.restore(); return None
    if seated:
        sh_y = desk_y - 175 + breath + jump; body_bot = desk_y + 60
    else:
        hip_y = GROUND - 380 + abs(math.sin(tt * 9)) * -8 * bool(walking)
        sh_y = hip_y - 280 + breath; body_bot = hip_y + 30
        for s_ in (-1, 1):
            sw = math.sin(tt * 9 + (0 if s_ < 0 else math.pi)) * 30 if walking else 0
            t_limb([(x + s_ * 45, hip_y), (x + s_ * 48 + sw, GROUND - 40)], 62, lk.get("pants", (0.3, 0.3, 0.38)))
            ctx.new_path(); ctx.save(); ctx.translate(x + s_ * 48 + sw + facing * 14, GROUND - 22); ctx.scale(50, 24); ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
            ctx.restore(); ctx.close_path(); t_fill(lk.get("shoes", (0.35, 0.22, 0.15)))
    hy = sh_y - 150
    fx = facing * 14
    # ---- back hair / hood
    style = lk.get("hair_style", "messy")
    if style == "curly":
        for k_ in range(9):
            a_ = math.pi * (0.95 + k_ * 0.135); circle(x + math.cos(a_) * 118, hy + 10 + math.sin(a_) * 125 + (40 if k_ in (0, 8) else 0), 40, hair, TO, TLW)
        for s_ in (-1, 1):
            for k_ in range(3): circle(x + s_ * 112, hy + 60 + k_ * 45, 36, hair, TO, TLW)
    if style == "long":
        ctx.new_path(); ctx.move_to(x - 120, hy - 20); ctx.curve_to(x - 130, hy - 150, x + 130, hy - 150, x + 120, hy - 20)
        ctx.line_to(x + 130, hy + 190); ctx.line_to(x - 130, hy + 190); ctx.close_path(); t_fill(hair)
    if lk.get("hood"):
        ctx.new_path(); ctx.save(); ctx.translate(x, sh_y + 8); ctx.scale(120, 40); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
        ctx.close_path(); t_fill(tuple(v * 0.85 for v in shirt))
    # ---- neck + body
    ctx.new_path(); ctx.rectangle(x - 30, sh_y - 45, 60, 60); t_fill(skin)
    ctx.new_path()
    ctx.move_to(x - 70, sh_y); ctx.curve_to(x - 115, sh_y + 2, x - 122, sh_y + 30, x - 122, sh_y + 70)
    ctx.line_to(x - 128, body_bot); ctx.line_to(x + 128, body_bot); ctx.line_to(x + 122, sh_y + 70)
    ctx.curve_to(x + 122, sh_y + 30, x + 115, sh_y + 2, x + 70, sh_y); ctx.close_path(); t_fill(shirt)
    if lk.get("sweater"):
        c1_, c2_ = lk["sweater"]
        ctx.save(); ctx.new_path(); ctx.move_to(x - 70, sh_y); ctx.curve_to(x - 115, sh_y + 2, x - 122, sh_y + 30, x - 122, sh_y + 70)
        ctx.line_to(x - 128, body_bot); ctx.line_to(x + 128, body_bot); ctx.line_to(x + 122, sh_y + 70)
        ctx.curve_to(x + 122, sh_y + 30, x + 115, sh_y + 2, x + 70, sh_y); ctx.close_path(); ctx.clip()
        for yb_ in (sh_y + 55, sh_y + 205):
            ctx.new_path(); ctx.move_to(x - 140, yb_)
            for q_ in range(15): ctx.line_to(x - 140 + q_ * 20 + 10, yb_ + (-14 if q_ % 2 == 0 else 14))
            col(c1_); ctx.set_line_width(12); ctx.stroke()
        for (dx_, dy_) in ((-60, 130), (0, 118), (60, 130)):
            ctx.new_path(); ctx.move_to(x + dx_, sh_y + dy_ - 30); ctx.line_to(x + dx_ + 22, sh_y + dy_ + 12); ctx.line_to(x + dx_ - 22, sh_y + dy_ + 12); ctx.close_path(); t_fill(c2_, 3)
            circle(x + dx_, sh_y + dy_ - 32, 6, (1, 0.85, 0.2))
        for (dx_, dy_) in ((-95, 100), (95, 100), (-30, 165), (30, 165), (-100, 170), (100, 170)): circle(x + dx_, sh_y + dy_, 8, (1, 1, 1))
        ctx.restore()
        for s_ in (-1, 1): circle(x + s_ * 40, sh_y + 30, 13, (0.95, 0.2, 0.25), TO, 3)
    if lk.get("hood"):
        for s_ in (-1, 1):
            line([(x + s_ * 22, sh_y + 12), (x + s_ * 25, sh_y + 115)], 4, (1, 1, 1))
            ctx.new_path(); ctx.rectangle(x + s_ * 25 - 5, sh_y + 112, 10, 16); t_fill((1, 1, 1), 2.5)
        ctx.new_path(); ctx.move_to(x - 70, sh_y + 2); ctx.curve_to(x - 40, sh_y + 40, x + 40, sh_y + 40, x + 70, sh_y + 2)
        col(TO); ctx.set_line_width(4); ctx.stroke()
    if lk.get("collar"):
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(x, sh_y + 14); ctx.line_to(x + s_ * 62, sh_y - 2); ctx.line_to(x + s_ * 40, sh_y + 46); ctx.close_path(); t_fill(lk["collar"], 4)
    if lk.get("vest"):
        ctx.new_path(); ctx.move_to(x - 70, sh_y + 4); ctx.line_to(x, sh_y + 120); ctx.line_to(x + 70, sh_y + 4); ctx.line_to(x + 98, body_bot)
        ctx.line_to(x - 98, body_bot); ctx.close_path(); t_fill(lk["vest"])
    if lk.get("tie"):
        ctx.new_path(); ctx.move_to(x - 12, sh_y + 10); ctx.line_to(x + 12, sh_y + 10); ctx.line_to(x + 16, sh_y + 120); ctx.line_to(x, sh_y + 140)
        ctx.line_to(x - 16, sh_y + 120); ctx.close_path(); t_fill(lk["tie"], 4)
    if lk.get("stain"):                    # a big red sauce stain (evidence!)
        for (dx_, dy_, r_) in ((2, 70, 17), (-10, 60, 10), (14, 84, 9), (-4, 92, 7), (20, 58, 6)): circle(x + dx_, sh_y + dy_, r_, (0.78, 0.16, 0.08))
        line([(x + 8, sh_y + 86), (x + 10, sh_y + 110)], 5, (0.78, 0.16, 0.08))
    # ---- desk
    if seated:
        dk = lk.get("desk_color", (0.86, 0.62, 0.37))
        for s_ in (-1, 1): line([(x + s_ * 175, desk_y + 200), (x + s_ * 175, GROUND - 10)], 14, (0.42, 0.44, 0.5))
        ctx.new_path(); ctx.rectangle(x - 200, desk_y + 18, 400, 190); t_fill(tuple(v * 0.88 for v in dk))
        ctx.new_path(); ctx.move_to(x - 225, desk_y + 22); ctx.line_to(x - 205, desk_y - 22); ctx.line_to(x + 205, desk_y - 22); ctx.line_to(x + 225, desk_y + 22)
        ctx.close_path(); t_fill(dk)
        line([(x - 185, desk_y + 70), (x + 185, desk_y + 70)], 3, tuple(v * 0.7 for v in dk))
    # ---- ears + head
    for s_ in (-1, 1):
        ctx.new_path(); ctx.save(); ctx.translate(x + s_ * 104, hy + 8); ctx.scale(20, 28); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); t_fill(skin)
        arc_line(x + s_ * 104, hy + 8, 10, (math.pi * 0.6 if s_ > 0 else math.pi * 1.6), (math.pi * 1.4 if s_ > 0 else math.pi * 2.4), 3, TO)
    ctx.new_path()
    ctx.move_to(x - 105, hy)
    ctx.curve_to(x - 105, hy - 140, x + 105, hy - 140, x + 105, hy)
    ctx.curve_to(x + 105, hy + 95, x + 52, hy + 135, x, hy + 135)
    ctx.curve_to(x - 52, hy + 135, x - 105, hy + 95, x - 105, hy)
    ctx.close_path(); t_fill(skin)
    # ---- front hair
    hc = hair
    if style in ("messy", "buzz", "long", "part"):
        thick = {"messy": 1.0, "buzz": 0.55, "long": 1.0, "part": 1.0}[style]
        ctx.new_path(); ctx.move_to(x - 112, hy + 5)
        ctx.curve_to(x - 118, hy - 150 - 10 * thick, x + 118, hy - 150 - 10 * thick, x + 112, hy + 5)
        if style == "messy":
            pts = [(x + 100, hy - 30), (x + 70, hy - 62), (x + 48, hy - 40), (x + 22, hy - 72), (x - 5, hy - 48), (x - 30, hy - 78), (x - 55, hy - 50), (x - 80, hy - 70), (x - 100, hy - 32)]
            for pt in pts: ctx.line_to(*pt)
        elif style == "part":
            ctx.line_to(x + 98, hy - 55); ctx.curve_to(x + 60, hy - 95, x + 30, hy - 85, x + 25, hy - 95)
            ctx.curve_to(x, hy - 70, x - 70, hy - 75, x - 98, hy - 40)
        elif style == "long":
            ctx.line_to(x + 95, hy - 50); ctx.curve_to(x + 50, hy - 100, x + 10, hy - 95, x - 10, hy - 85)
            ctx.curve_to(x - 50, hy - 70, x - 90, hy - 60, x - 100, hy - 20)
        else:
            ctx.line_to(x + 100, hy - 60); ctx.curve_to(x + 50, hy - 88, x - 50, hy - 88, x - 100, hy - 60)
        ctx.close_path(); t_fill(hc)
        if style == "messy":
            for (dx, h_) in ((-30, 22), (20, 26)):
                ctx.new_path(); ctx.move_to(x + dx - 26, hy - 112); ctx.curve_to(x + dx - 10, hy - 125, x + dx + facing * 14, hy - 120 - h_, x + dx + facing * 18, hy - 122 - h_)
                ctx.curve_to(x + dx + 8, hy - 118, x + dx + 18, hy - 116, x + dx + 26, hy - 112); ctx.close_path(); t_fill(hc)
    if style == "curly":
        for k_ in range(7):
            a_ = math.pi * (1.1 + k_ * 0.13); circle(x + math.cos(a_) * 92, hy - 20 + math.sin(a_) * 90, 34, hc, TO, TLW)
    if style == "bald":
        arc_line(x - 30, hy - 70, 40, math.pi * 1.15, math.pi * 1.45, 6, (1, 1, 1))
        for s_ in (-1, 1):
            ctx.new_path(); ctx.save(); ctx.translate(x + s_ * 98, hy - 30); ctx.scale(22, 40); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); t_fill(hc, 4)
    # ---- face
    er = lk.get("eye_r", 42) * (1.12 if face == "shock" else 1.0)
    ey = hy + 2
    blink = ((tt + len(who) * 0.9) % 3.4) < 0.12
    look = facing * 9 + (math.sin(tt * 6) * 8 if face == "nervous" else 0)
    for s_ in (-1, 1):
        ex = x + fx + s_ * 45
        ctx.new_path(); ctx.arc(ex, ey, er, 0, 2 * math.pi); t_fill((1, 1, 1), 6)
        pr = 7 if face in ("shock", "nervous") else 11
        circle(ex + look, ey + (2 if face != "sad" else 8), pr, (0.05, 0.04, 0.04))
        lid = None
        if blink or face == "sleep": lid = (ey + er, ey + er)
        elif face in ("smug", "annoyed"): lid = (ey - 6 + (s_ * facing * 4 if face == "smug" else 0), ey - 6 - (s_ * facing * 4 if face == "smug" else 0))
        elif face == "sad": lid = (ey - 18 - s_ * 10, ey - 18 + s_ * 10)
        elif face == "happy" or face == "blush": lid = (ey - 20, ey - 20)
        if lid:
            ctx.save(); ctx.new_path(); ctx.arc(ex, ey, er - 2, 0, 2 * math.pi); ctx.clip()
            ctx.new_path(); ctx.move_to(ex - er, lid[0]); ctx.line_to(ex + er, lid[1]); ctx.line_to(ex + er, ey - er - 5); ctx.line_to(ex - er, ey - er - 5); ctx.close_path()
            col(skin); ctx.fill(); ctx.restore()
            line([(ex - er + 4, lid[0]), (ex + er - 4, lid[1])], 6, TO)
        if face in ("joy", "laugh") and not blink:
            ctx.save(); ctx.new_path(); ctx.arc(ex, ey, er - 2, 0, 2 * math.pi); ctx.clip(); ctx.new_path(); ctx.rectangle(ex - er, ey + 6, 2 * er, er)
            col(skin); ctx.fill(); ctx.restore(); arc_line(ex, ey + 6, er * 0.85, math.pi * 1.1, math.pi * 1.9, 6, TO)
        # brows
        by_ = ey - er - 16
        if face == "shock": line([(ex - 26, by_ - 14), (ex, by_ - 22), (ex + 26, by_ - 14)], 5, TO)
        elif face in ("annoyed",): line([(ex - 26, by_ + (6 if s_ > 0 else -6)), (ex + 26, by_ + (-6 if s_ > 0 else 6))], 6, TO)
        elif face in ("sad", "nervous"): line([(ex - 26, by_ + (-8 if s_ > 0 else 6)), (ex + 26, by_ + (6 if s_ > 0 else -8))], 5, TO)
        elif face == "smug": line([(ex - 26, by_ - (8 if s_ == facing else 0)), (ex + 26, by_ - (8 if s_ == facing else 0))], 5, TO)
        else: arc_line(ex, by_ + 24, 30, math.pi * 1.3, math.pi * 1.7, 5, TO)
    if lk.get("glasses"):
        for s_ in (-1, 1):
            rrect(x + fx + s_ * 47 - er - 8, ey - er - 6, 2 * er + 16, 2 * er + 12, 14); col(TO); ctx.set_line_width(7); ctx.stroke()
        line([(x + fx - 6, ey - 8), (x + fx + 6, ey - 8)], 6, TO)
    nx, ny = x + fx * 1.6, ey + er + 14
    if facing > 0: arc_line(nx, ny, 12, -math.pi * 0.5, math.pi * 0.6, 4.5, TO)
    else: arc_line(nx, ny, 12, math.pi * 0.4, math.pi * 1.5, 4.5, TO)
    if face == "blush" or emo == "shy":
        for s_ in (-1, 1):
            ellipse(x + fx + s_ * 70, ey + 58, 24, 12, (0.95, 0.45, 0.45), a=0.55)
            for k_ in (-1, 0, 1): line([(x + fx + s_ * 70 + k_ * 10 - 4, ey + 52), (x + fx + s_ * 70 + k_ * 10 + 4, ey + 64)], 2.5, (0.85, 0.3, 0.3))
    if lk.get("mustache"):
        mx_ = x + fx * 1.4
        ctx.new_path(); ctx.move_to(mx_ - 48, ey + 82); ctx.curve_to(mx_ - 38, ey + 58, mx_ - 8, ey + 60, mx_, ey + 70)
        ctx.curve_to(mx_ + 8, ey + 60, mx_ + 38, ey + 58, mx_ + 48, ey + 82); ctx.curve_to(mx_ + 20, ey + 76, mx_ - 20, ey + 76, mx_ - 48, ey + 82)
        t_fill(lk["mustache"], 4)
    mx, my = x + fx * 1.3, hy + (98 if lk.get("mustache") else 88)
    if m > 0.08 or face in ("shock", "joy", "laugh"):
        op = max(m, 0.55 if face in ("shock", "joy", "laugh") else 0)
        wd = 44 + op * 10; ht = 10 + op * 38
        ctx.new_path(); ctx.move_to(mx - wd, my - 6); ctx.curve_to(mx - wd * 0.5, my - 12, mx + wd * 0.5, my - 12, mx + wd, my - 6)
        ctx.curve_to(mx + wd * 0.9, my + ht, mx - wd * 0.9, my + ht, mx - wd, my - 6); ctx.close_path(); t_fill((0.42, 0.08, 0.1), 5)
        ctx.save(); ctx.new_path(); ctx.move_to(mx - wd, my - 6); ctx.curve_to(mx - wd * 0.5, my - 12, mx + wd * 0.5, my - 12, mx + wd, my - 6)
        ctx.curve_to(mx + wd * 0.9, my + ht, mx - wd * 0.9, my + ht, mx - wd, my - 6); ctx.close_path(); ctx.clip()
        ctx.rectangle(mx - wd, my - 14, 2 * wd, 8 + ht * 0.28); col((1, 1, 1)); ctx.fill()
        ellipse(mx, my + ht * 0.8, wd * 0.5, ht * 0.3, (0.9, 0.45, 0.5)); ctx.restore()
    elif face == "nervous":
        rrect(mx - 40, my - 12, 80, 26, 10); t_fill((1, 1, 1), 4.5)
        for k_ in (-1, 0, 1): line([(mx + k_ * 18, my - 10), (mx + k_ * 18, my + 12)], 3, TO)
        line([(mx - 38, my + 1), (mx + 38, my + 1)], 3, TO)
    elif face in ("happy", "blush", "normal"):
        r_ = 34 if face != "normal" else 26
        arc_line(mx, my - r_ + 6, r_, math.pi * 0.22, math.pi * 0.78, 5.5, TO)
    elif face == "smug":
        ctx.new_path(); ctx.move_to(mx - 30, my + 2); ctx.curve_to(mx - 5, my + 10, mx + 20, my + 6, mx + 34 * facing if facing > 0 else mx + 34, my - 10)
        col(TO); ctx.set_line_width(5.5); ctx.stroke()
    elif face == "sad":
        arc_line(mx, my + 26, 26, math.pi * 1.25, math.pi * 1.75, 5.5, TO)
    else:
        line([(mx - 26, my), (mx + 26, my)], 5.5, TO)
    if face == "nervous" or emo == "facepalm":
        k = (tt * 0.6) % 1; sx_, sy_ = x - facing * 100, hy - 10 + k * 25
        ctx.new_path(); ctx.move_to(sx_, sy_ - 30); ctx.curve_to(sx_ + 20, sy_, sx_ + 17, sy_ + 20, sx_, sy_ + 20)
        ctx.curve_to(sx_ - 17, sy_ + 20, sx_ - 20, sy_, sx_, sy_ - 30); t_fill((0.55, 0.82, 1.0), 3.5)
        line([(sx_ - 6, sy_ - 4), (sx_ - 7, sy_ + 8)], 3, (1, 1, 1))
    if face == "sleep":
        for k_ in range(3):
            ph_ = (tt * 0.7 + k_ / 3) % 1
            txt("Z", x + 120 + ph_ * 90 + k_ * 10, hy - 90 - ph_ * 160, 40 + k_ * 12, (0.3, 0.45, 0.9), 5, (1, 1, 1), alpha=1 - ph_)
    # ---- arms
    sleeve = lk.get("sleeve", shirt); f = facing
    SH = {s_: (x + s_ * 104, sh_y + 48) for s_ in (-1, 1)}
    A = {}
    for s_ in (-1, 1):
        A[s_] = [(x + s_ * 128, (desk_y - 30) if seated else sh_y + 150), (x + s_ * 38, desk_y + 4) if seated else (x + s_ * 122, sh_y + 265)]
    if arms_k == "write":
        A[f] = [(x + f * 128, desk_y - 30), (x + f * 50 + math.sin(tt * 22) * 10, desk_y + 2)]
    elif arms_k == "hold":
        A[f] = [(x + f * 140, sh_y + 170), (x + f * 70, sh_y + 118)]
    elif arms_k == "pass":
        A[f] = [(x + f * 190, sh_y + 110), (x + f * 285, sh_y + 92)]
    elif arms_k == "raise":
        A[f] = [(x + f * 150, sh_y - 40), (x + f * 160, sh_y - 175)]
    elif arms_k in ("hands_up", "cheer"):
        wv = math.sin(tt * 12) * 12 if arms_k == "cheer" else 0
        for s_ in (-1, 1): A[s_] = [(x + s_ * 165, sh_y + 30), (x + s_ * (140 + wv), sh_y - (150 if arms_k == "cheer" else 95))]
    elif arms_k == "facepalm":
        A[f] = [(x + f * 125, sh_y + 120), (x + fx + f * 5, ey + 8)]
    elif arms_k == "whisper":
        A[f] = [(x + f * 130, sh_y + 130), (x + fx + f * 92, my - 10)]
    elif arms_k == "point":
        A[f] = [(x + f * 165, sh_y + 60), (x + f * 255, sh_y - 30)]
    elif arms_k == "hands_hips":
        for s_ in (-1, 1): A[s_] = [(x + s_ * 175, sh_y + 160), (x + s_ * 112, sh_y + 268)]
    if arms_k == "cross":
        for s_ in (-1, 1): t_limb([SH[s_], (x + s_ * 120, sh_y + 150), (x - s_ * 30, sh_y + 135)], 52, sleeve)
        t_limb([(x - 95, sh_y + 140), (x + 95, sh_y + 140)], 54, sleeve)
        for s_ in (-1, 1): t_hand(x + s_ * 92, sh_y + 128, skin)
        hand_pts = {f: (x + f * 92, sh_y + 128)}
    else:
        hand_pts = {}
        for s_ in (-1, 1):
            e_, h_ = A[s_]
            t_limb([SH[s_], e_, h_], 52, sleeve)
        for s_ in (-1, 1):
            e_, h_ = A[s_]
            t_hand(h_[0], h_[1], skin, 1.35 if arms_k == "facepalm" and s_ == f else 1.0)
            hand_pts[s_] = h_
        if arms_k == "point":
            hx_, hy_ = hand_pts[f]; line([(hx_, hy_ - 10), (hx_ + f * 22, hy_ - 48)], 12, TO); line([(hx_, hy_ - 10), (hx_ + f * 22, hy_ - 48)], 6, skin)
    item = prop_at(who, tt)
    if item and f in hand_pts:
        hx_, hy_ = hand_pts[f]; ctx.save(); ctx.translate(hx_, hy_ + 18); draw_prop(item, 0, 0, tt); ctx.restore()
    ctx.restore()
    return (x, GROUND - rowlift + (hy - 135 - GROUND) * sc)

TOUT = (0.16, 0.12, 0.12)
def tf(c, lw=7):
    col(c); ctx.fill_preserve(); col(TOUT); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def toon(who, tt):
    cfg = CAST[who]; lk = cfg["look"]
    x, walking = char_x(who, tt)
    if x < -400 or x > W + 400: return None
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    facing = walking or cfg.get("facing", 1)
    skin = lk.get("skin", (1.0, 0.86, 0.74)); body = lk.get("body", (0.25, 0.3, 0.5))
    sc = lk.get("scale", 1.0); gy = lk.get("ground", GROUND)
    dance = emo.startswith("dance")
    ph = tt * (9 if dance else 0) + len(who)
    jump = 0
    for ln in lines:
        if ln["who"] == who and ln["emo"] in ("shock", "joy") and 0 <= tt - ln["t0"] < 0.35:
            jump = -math.sin((tt - ln["t0"]) / 0.35 * math.pi) * 30
    bob = (abs(math.sin(ph)) * -26 if dance else math.sin(tt * 2.2 + len(who)) * 3) + jump
    if walking: bob = abs(math.sin(tt * 9)) * -12
    ctx.save()
    ctx.translate(x, gy); ctx.scale(sc, sc)
    if dance: ctx.rotate(math.sin(ph) * 0.12)
    if not lk.get("no_shadow"):
        ctx.new_path(); ctx.save(); ctx.scale(120, 16); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0, 0, 0), 0.15); ctx.fill()
    hip = -150 + bob; sh = -400 + bob; hy = sh - 95
    # legs + shoes
    if not lk.get("dress"):
        for s_ in (-1, 1):
            lift = (max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 40 if dance else 0) + \
                   (max(0, math.sin(tt * 9 + (0 if s_ < 0 else math.pi))) * 18 if walking else 0)
            ctx.new_path(); ctx.rectangle(s_ * 48 - 24, hip - 10, 48, -hip - 22 - lift + 10); tf(lk.get("pants", (0.3, 0.3, 0.35)))
            ctx.new_path(); ctx.save(); ctx.translate(s_ * 48 + facing * 10, -18 - lift); ctx.scale(46, 22); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
            ctx.close_path(); tf(lk.get("shoes", (0.18, 0.13, 0.12)))
    else:
        for s_ in (-1, 1):
            lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 30 if dance else 0
            ctx.new_path(); ctx.save(); ctx.translate(s_ * 40 + facing * 8, -18 - lift); ctx.scale(42, 20); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
            ctx.close_path(); tf(lk.get("shoes", (0.35, 0.22, 0.15)))
    # bell-shaped body
    bot = -30 if lk.get("dress") else hip + 40
    wb = 150 if lk.get("dress") else 125
    ctx.new_path(); ctx.move_to(-62, sh)
    ctx.curve_to(-100, sh + 30, -wb, bot - 120, -wb, bot - 30); ctx.curve_to(-wb, bot + 10, wb, bot + 10, wb, bot - 30)
    ctx.curve_to(wb, bot - 120, 100, sh + 30, 62, sh); ctx.close_path(); tf(body)
    if lk.get("apron"):
        ctx.new_path(); ctx.move_to(-60, sh + 110); ctx.line_to(60, sh + 110); ctx.line_to(90, bot - 10); ctx.line_to(-90, bot - 10); ctx.close_path(); tf(lk["apron"], 5)
    if lk.get("dots"):
        for (dx, dy, c_) in ((-50, 110, (0.85, 0.25, 0.25)), (40, 150, (0.95, 0.95, 0.95)), (-30, 190, (0.3, 0.65, 0.35)), (60, 230, (0.85, 0.25, 0.25)), (-70, 240, (0.95, 0.95, 0.95))):
            circle(dx, sh + dy, 11, c_)
    if lk.get("chain"):
        for k_ in range(9):
            a_ = math.pi * (0.15 + k_ * 0.0875); circle(math.cos(a_) * 70, sh - 10 + math.sin(a_) * 120, 10, (1, 0.8, 0.2), TOUT, 3)
        circle(0, sh + 125, 22, (1, 0.8, 0.2), TOUT, 4)
    if lk.get("tie"):
        ctx.new_path(); ctx.move_to(-30, sh + 4); ctx.line_to(0, sh + 30); ctx.line_to(30, sh + 4); col((1, 1, 1)); ctx.fill()
        ctx.new_path(); ctx.move_to(-12, sh + 22); ctx.line_to(12, sh + 22); ctx.line_to(16, sh + 100); ctx.line_to(0, sh + 118); ctx.line_to(-16, sh + 100); ctx.close_path(); tf(lk["tie"], 5)
    # arms
    if dance:
        a1 = math.sin(ph) * 0.9
        arms = [(-1, (-150, sh - 30 - 60 * a1), (-170, sh - 120 - 80 * a1)), (1, (150, sh - 30 + 60 * a1), (170, sh - 120 + 80 * a1))]
    elif emo in ("shock", "joy"):
        arms = [(-1, (-150, sh - 20), (-160, sh - 120)), (1, (150, sh - 20), (160, sh - 120))]
    elif emo == "point":
        arms = [(-1, (-120, sh + 90), (-130, sh + 190)), (1, (facing * 170, sh + 30), (facing * 260, sh - 10))]
    elif emo == "shrug":
        arms = [(-1, (-150, sh + 60), (-190, sh + 10)), (1, (150, sh + 60), (190, sh + 10))]
    elif emo in ("think", "worried_think"):
        arms = [(-1, (-120, sh + 90), (-130, sh + 190)), (1, (110, sh + 120), (40, hy + 70))]
    else:
        arms = [(-1, (-120, sh + 90), (-130, sh + 190)), (1, (120, sh + 90), (130, sh + 190))]
    for (s_, el, hd) in arms:
        line([(s_ * 75, sh + 30), el, hd], 52, TOUT); line([(s_ * 75, sh + 30), el, hd], 38, lk.get("sleeve", body))
        circle(hd[0], hd[1], 26, skin, TOUT, 6)
    # head
    hair = lk.get("hair_color", (0.3, 0.2, 0.12)); hs = lk.get("hair", "short")
    if hs == "long":
        ctx.new_path(); ctx.move_to(-108, hy - 10); ctx.curve_to(-120, hy - 140, 120, hy - 140, 108, hy - 10); ctx.line_to(115, hy + 110); ctx.line_to(-115, hy + 110); ctx.close_path(); tf(hair)
    for s_ in (-1, 1): circle(s_ * 100, hy + 8, 22, skin, TOUT, 6)
    circle(0, hy, 100, skin, TOUT, 7)
    if hs == "short":
        ctx.new_path(); ctx.arc(0, hy, 104, math.pi * 1.08, math.pi * 1.92); ctx.curve_to(60, hy - 70, -60, hy - 70, -100, hy - 30); ctx.close_path(); tf(hair, 6)
    elif hs == "strands":
        for k_ in range(4):
            bx = -36 + k_ * 24
            ctx.new_path(); ctx.move_to(bx, hy - 96); ctx.curve_to(bx - 6, hy - 130, bx + 14, hy - 140, bx + 10 + math.sin(tt * 3 + k_) * 4, hy - 160)
            col(TOUT); ctx.set_line_width(5); ctx.stroke()
    elif hs == "long":
        ctx.new_path(); ctx.arc(0, hy, 104, math.pi * 1.05, math.pi * 1.95); ctx.curve_to(50, hy - 60, -50, hy - 80, -100, hy - 30); ctx.close_path(); tf(hair, 6)
    hat = lk.get("hat")
    if hat == "top":
        hc = lk.get("hat_color", (0.12, 0.12, 0.14))
        ctx.new_path(); ctx.save(); ctx.translate(0, hy - 78); ctx.scale(150, 26); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); tf(hc)
        ctx.new_path(); ctx.rectangle(-78, hy - 230, 156, 150); tf(hc)
        ctx.new_path(); ctx.rectangle(-78, hy - 125, 156, 30); tf(lk.get("band", (0.75, 0.25, 0.2)), 5)
        ctx.new_path(); ctx.save(); ctx.translate(0, hy - 230); ctx.scale(78, 16); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); tf(tuple(v + 0.15 for v in hc), 5)
    elif hat == "bowler":
        hc = lk.get("hat_color", (0.12, 0.12, 0.14))
        ctx.new_path(); ctx.save(); ctx.translate(0, hy - 70); ctx.scale(140, 24); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); tf(hc)
        ctx.new_path(); ctx.arc(0, hy - 74, 95, math.pi, 2 * math.pi); ctx.close_path(); tf(hc)
    elif hat == "bonnet":
        hc = lk.get("hat_color", (0.97, 0.95, 0.9))
        ctx.new_path(); ctx.arc(0, hy - 6, 118, math.pi * 0.85, math.pi * 2.15); ctx.line_to(96, hy + 70); ctx.curve_to(60, hy + 40, -60, hy + 40, -96, hy + 70)
        ctx.close_path(); tf(hc)
        circle(0, hy + 6, 86, skin)
        ctx.new_path(); ctx.arc(0, hy + 6, 86, math.pi * 0.9, math.pi * 2.1); col(TOUT); ctx.set_line_width(5); ctx.stroke()
    elif hat == "cap":
        hc = lk.get("hat_color", (0.55, 0.2, 0.25))
        ctx.new_path(); ctx.save(); ctx.translate(-facing * 20, hy - 82); ctx.scale(130, 52); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore(); ctx.close_path(); tf(hc)
        ctx.new_path(); ctx.rectangle(-108, hy - 90, 216, 20); tf(tuple(v * 0.8 for v in hc), 5)
    # face
    face = {"dance": "joy", "dance_shock": "shock", "dance_worried": "worried", "think": "normal", "worried_think": "worried", "shrug": "happy"}.get(emo, emo)
    blink = ((tt + len(who) * 0.8) % 3.3) < 0.12
    look = facing * 9
    for s_ in (-1, 1):
        ex = s_ * 36 + facing * 6; ey = hy - 10
        r_ = 30 if face != "shock" else 34
        if blink or face == "joy":
            if face == "joy": arc_line(ex, ey + 8, 20, math.pi * 1.15, math.pi * 1.85, 7, TOUT)
            else: line([(ex - 20, ey), (ex + 20, ey)], 6, TOUT)
        else:
            circle(ex, ey, r_, (1, 1, 1), TOUT, 6)
            circle(ex + look, ey + (4 if face == "worried" else 0), 13 if face != "shock" else 9, TOUT)
            circle(ex + look - 4, ey - 4, 4, (1, 1, 1))
        if face in ("worried", "sad"): line([(ex - 24, ey - 40 - s_ * -6), (ex + 24, ey - 40 + s_ * -6)], 6, TOUT)
        elif face == "shock": arc_line(ex, ey - 26, 28, math.pi * 1.2, math.pi * 1.8, 6, TOUT)
        elif face == "confused" and s_ == 1: line([(ex - 22, ey - 46), (ex + 22, ey - 38)], 6, TOUT)
    for s_ in (-1, 1): circle(s_ * 62, hy + 30, 22, (1, 0.55, 0.6), a=0.55)
    circle(facing * 6, hy + 24, 10, None, TOUT, 5)
    my = hy + 56
    if m > 0.08 or face == "shock":
        op = max(m, 0.6 if face == "shock" else 0)
        ctx.new_path(); ctx.save(); ctx.translate(facing * 4, my); ctx.scale(24 + op * 6, 6 + op * 18); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); tf((0.5, 0.12, 0.15), 5)
    elif face in ("worried", "sad"):
        line([(-24, my + 4), (-8, my), (8, my + 4), (24, my)], 6, TOUT) if face == "worried" else arc_line(0, my + 22, 22, math.pi * 1.2, math.pi * 1.8, 6, TOUT)
    elif face == "confused":
        line([(-20, my + 4), (20, my - 4)], 6, TOUT)
    else:
        arc_line(facing * 4, my - 20, 26, math.pi * 0.2, math.pi * 0.8, 6, TOUT)
    if face == "worried" or emo in ("dance_worried", "worried_think"):
        k = (tt * 0.7) % 1; sx_, sy_ = -facing * 98, hy - 50 + k * 20
        ctx.new_path(); ctx.move_to(sx_, sy_ - 26); ctx.curve_to(sx_ + 16, sy_, sx_ + 14, sy_ + 16, sx_, sy_ + 16); ctx.curve_to(sx_ - 14, sy_ + 16, sx_ - 16, sy_, sx_, sy_ - 26)
        col((0.45, 0.7, 1.0)); ctx.fill()
    if face == "confused" and not m: txt("?", facing * 130, hy - 130, 90, (1, 0.85, 0.3), 8, TOUT)
    ctx.restore()
    top = hy - (240 if hat == "top" else 120)
    return (x, gy + top * sc)

OBJ_ROT = 0.0
def obj(who, tt):
    x, _ = char_x(who, tt)
    item = prop_at(who, tt)
    if item and -300 < x < W + 300:
        s_ = CAST[who].get("look", {}).get("scale", 1.0)
        hop = abs(math.sin(tt * 18)) * -10 if char_x(who, tt)[1] else 0
        ctx.save(); ctx.translate(x, CAST[who].get("look", {}).get("y", GROUND - 5) + hop); ctx.scale(s_ * (-1 if char_x(who, tt)[1] < 0 else 1), s_)
        if CAST[who].get("look", {}).get("spin") and char_x(who, tt)[1]: ctx.translate(0, -80); ctx.rotate(tt * 22); ctx.translate(0, 80)
        global OBJ_ROT; OBJ_ROT = CAST[who].get("look", {}).get("rot", 0.0)
        if OBJ_ROT: ctx.rotate(OBJ_ROT)
        draw_prop(item, 0, 0, tt); ctx.restore(); OBJ_ROT = 0.0
    return None

def snowman(who, tt):
    cfg = CAST[who]; x, _ = char_x(who, tt)
    emo, since = emo_at(who, tt); m = speaking(who, tt)
    alive = emo != "asleep"
    facing = cfg.get("facing", 1)
    squash = 1 + (0.03 * math.sin(tt * 3) if alive else 0) + m * 0.03
    snow_c = (1, 1, 1); edge = (0.5, 0.62, 0.8)
    ellipse(x, GROUND + 5, 140, 22, (0.3, 0.35, 0.6), a=0.18)
    def ball(y, r):
        g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.82, 0.88, 0.98)
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve()
        col(edge); ctx.set_line_width(5); ctx.stroke()
    by = GROUND - 115; my = GROUND - 115 - 105 - 75 * squash; hy = my - 75 - 60 * squash
    ball(by, 125)
    # stick arms
    wave_a = math.sin(tt * 8) * 0.4 if alive and (m > 0.05 or emo in ("joy", "happy")) else 0
    for s in (-1, 1):
        a = -0.5 + (wave_a if s == facing else 0) if emo not in ("sad", "melting") else 0.5
        sx = x + s * 75; ex_ = sx + s * math.cos(a) * 130; ey_ = my + math.sin(a) * 130
        line([(sx, my), (ex_, ey_)], 9, (0.4, 0.25, 0.12))
        line([(ex_ - s * 25, ey_ + math.sin(a) * -25 * 0 - 0), (ex_ + s * 10, ey_ - 30)], 6, (0.4, 0.25, 0.12))
    ball(my, 92)
    for i in range(3): circle(x + facing * 4, my - 40 + i * 38, 9, (0.15, 0.15, 0.18))
    ball(hy, 72)
    # scarf
    rrect(x - 78, hy + 45, 156, 34, 16); fill_stroke((0.9, 0.2, 0.25), lw=5)
    rrect(x - facing * 40 - 18, hy + 60, 36, 95 + math.sin(tt * 4) * 5, 12); fill_stroke((0.9, 0.2, 0.25), lw=5)
    for i in range(3): line([(x - 70 + i * 50, hy + 47), (x - 70 + i * 50, hy + 77)], 5, (1, 0.85, 0.85))
    # hat
    rrect(x - 85, hy - 72, 170, 22, 10); fill_stroke((0.15, 0.15, 0.2), lw=4)
    rrect(x - 55, hy - 170, 110, 105, 10); fill_stroke((0.15, 0.15, 0.2), lw=4)
    ctx.rectangle(x - 55, hy - 95, 110, 20); col((0.2, 0.6, 0.35)); ctx.fill()
    # face
    fx = facing * 10
    blink = alive and ((tt * 1.0) % 3.6) < 0.13
    for s in (-1, 1):
        ex_ = x + s * 24 + fx
        if not alive: circle(ex_, hy - 15, 10, (0.15, 0.15, 0.18))
        elif blink: arc_line(ex_, hy - 18, 11, math.pi * 0.2, math.pi * 0.8, 6, (0.15, 0.15, 0.18))
        else:
            r = 14 if emo == "shock" else 12
            circle(ex_, hy - 15, r, (0.15, 0.15, 0.18)); circle(ex_ - 4, hy - 20, 4, (1, 1, 1))
            if emo in ("sad", "melting"): line([(ex_ - 12, hy - 38 - s * 5), (ex_ + 12, hy - 38 + s * 5)], 5, (0.4, 0.25, 0.12))
    # carrot
    ctx.new_path(); ctx.move_to(x + fx, hy - 6); ctx.line_to(x + fx + facing * (55 if emo == "melting" else 70), hy + (40 if emo == "melting" else 6)); ctx.line_to(x + fx, hy + 14); ctx.close_path()
    fill_stroke((1, 0.55, 0.15), (0.8, 0.35, 0.1), 3)
    if m > 0.08:
        ellipse(x + fx, hy + 35, 18, 6 + m * 14, (0.2, 0.1, 0.12))
    else:
        curve = -1 if emo in ("sad", "melting") else 1
        for i in range(5):
            k = (i - 2) / 2
            circle(x + fx + k * 26, hy + 32 + curve * (1 - k * k) * 8 - (curve < 0) * 8, 5, (0.15, 0.15, 0.18))
    # melting drips + sweat
    if emo == "melting":
        for i, (dx, dy, r_) in enumerate(((-60, hy + 20, 72), (50, hy + 30, 72), (-80, my + 10, 92), (70, my + 30, 92), (-100, by + 20, 125), (95, by - 10, 125))):
            k = (tt * 0.9 + i * 0.37) % 1
            ellipse(x + dx, dy + k * 90, 7, 11, (0.45, 0.75, 1.0), a=1 - k)
        k = (tt * 0.7) % 1
        ctx.new_path(); sx_, sy_ = x - facing * 60, hy - 50 + k * 40
        ctx.move_to(sx_, sy_ - 18); ctx.curve_to(sx_ + 14, sy_, sx_ + 12, sy_ + 14, sx_, sy_ + 14); ctx.curve_to(sx_ - 12, sy_ + 14, sx_ - 14, sy_, sx_, sy_ - 18)
        col((0.5, 0.8, 1.0), 1 - k * 0.5); ctx.fill()
    # magic sparkles when waking up (only right after the first change away from "asleep")
    wake = emos[who][1][0] if emos[who][0][1] == "asleep" and len(emos[who]) > 1 else None
    if alive and wake is not None and 0 <= tt - wake < 1.6:
        k = (tt - wake) / 1.6
        for i in range(10):
            ang = i * 0.63 + tt * 2; rr = 120 + k * 160
            star(x + math.cos(ang) * rr, hy + 40 + math.sin(ang) * rr, 18 * (1 - k) + 4, (1, 0.9, 0.4), 1 - k, tt * 3)
    return (x, hy - 175)

# ------------------------------------------------------------------ UI
def wrap(words, size, maxw):
    rows, cur = [], []
    for w_ in words:
        test = cur + [w_]
        if text_w(" ".join(test).replace("*", ""), size) > maxw and cur: rows.append(cur); cur = [w_]
        else: cur = test
    if cur: rows.append(cur)
    return rows

# ---- POV ("first person"): the viewer's own arms at the bottom of the screen, holding things
POV_LOOK = getattr(ep, "POV_LOOK", dict(sleeve=(1.0, 0.55, 0.72), skin=(1.0, 0.85, 0.72)))
def pov_hand(x0, y0, x1, y1, side, grip=False):
    lk_ = POV_LOOK
    if lk_.get("paw"):                         # furry leg + round paw with toes, no thumb
        fur = lk_["sleeve"]
        line([(x0, y0), (x1, y1)], 176, OUTL); line([(x0, y0), (x1, y1)], 162, fur)
        ang = math.atan2(y1 - y0, x1 - x0)
        ctx.save(); ctx.translate(x1, y1); ctx.rotate(ang); ctx.translate(30, 0)
        ctx.save(); ctx.scale(1.0, 0.92); circle(0, 0, 86, fur, OUTL, 7); ctx.restore()
        for k_ in (-1.5, -0.5, 0.5, 1.5): ellipse(72, k_ * 38, 30, 22, fur, OUTL, 5)
        if lk_.get("spot"): ellipse(-20, side * 26, 34, 24, lk_["spot"])
        ctx.restore()
        return
    line([(x0, y0), (x1, y1)], 176, OUTL); line([(x0, y0), (x1, y1)], 162, lk_["sleeve"])
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.save(); ctx.translate(x1, y1); ctx.rotate(ang)
    rrect(-34, -86, 40, 172, 18); fill_stroke(tuple(min(1, c_ * 1.12) for c_ in lk_["sleeve"]), lw=6)   # cuff
    ctx.translate(58, 0)
    ctx.save(); ctx.scale(1.0, 0.82); circle(0, 0, 70, lk_["skin"], OUTL, 7); ctx.restore()
    if not grip:
        for k_ in (-1, 0, 1): arc_line(52, k_ * 30, 18, -0.9, 0.9, 4)
    ctx.save(); ctx.translate(-10, -side * 52); ctx.rotate(-side * 0.7); ellipse(22, 0, 40, 22, lk_["skin"], OUTL, 6); ctx.restore()
    ctx.restore()

def pov_phone(cx_, cy_, tt):
    pw, ph = 500, 880
    rrect(cx_ - pw / 2, cy_ - ph / 2, pw, ph, 64); fill_stroke((0.12, 0.12, 0.16), lw=8)
    sx0, sy0, sw, sh = cx_ - pw / 2 + 22, cy_ - ph / 2 + 22, pw - 44, ph - 44
    ctx.save(); rrect(sx0, sy0, sw, sh, 46); ctx.clip()
    g_ = cairo.LinearGradient(0, sy0, 0, sy0 + sh); g_.add_color_stop_rgb(0, 0.62, 0.64, 0.5); g_.add_color_stop_rgb(1, 0.45, 0.47, 0.36)
    ctx.set_source(g_); ctx.paint()
    rrect(sx0 + 40, sy0 + 150, 150, 110, 8); fill_stroke((0.9, 0.88, 0.8), lw=4)          # photo on the tent wall
    circle(sx0 + 90, sy0 + 200, 22, (1, 0.84, 0.72), OUTL, 3); circle(sx0 + 140, sy0 + 212, 18, (1, 0.84, 0.72), OUTL, 3)
    line([(sx0, sy0 + 120), (sx0 + sw, sy0 + 100)], 3, (0.3, 0.3, 0.25))
    for k_ in range(7):
        circle(sx0 + 30 + k_ * 62, sy0 + 118 - k_ * 3, 8, ((1, 0.85, 0.3), (0.95, 0.3, 0.3), (0.4, 0.8, 0.45))[k_ % 3])   # string lights
    if "dadcall" in CAST:
        ctx.save(); ctx.translate(cx_, cy_ + 40); ctx.scale(2.1, 2.1); ctx.translate(-540, -(GROUND - 330)); kid("dadcall", tt, xo=540); ctx.restore()
    rrect(sx0, sy0, sw, 130, 0); col((0, 0, 0), 0.35); ctx.fill()
    txt("Dad", cx_, sy0 + 76, 40, (1, 1, 1)); txt("video call  " + f"{int(tt) // 60:02d}:{int(tt) % 60:02d}", cx_, sy0 + 110, 22, (0.85, 0.95, 0.85))
    rrect(sx0 + sw - 120, sy0 + 150, 100, 150, 16); fill_stroke((0.98, 0.8, 0.86), (1, 1, 1), 4)   # self view
    circle(sx0 + sw - 70, sy0 + 230, 30, POV_LOOK["skin"], OUTL, 3)
    ctx.new_path(); ctx.arc(sx0 + sw - 70, sy0 + 222, 32, math.pi * 1.05, math.pi * 1.95); col((0.45, 0.25, 0.12)); ctx.set_line_width(14); ctx.stroke()
    circle(cx_, sy0 + sh - 80, 42, (0.9, 0.2, 0.22), (1, 1, 1), 4)
    ctx.restore()
    rrect(cx_ - 60, cy_ - ph / 2 + 30, 120, 26, 13); col((0.05, 0.05, 0.08)); ctx.fill()

def pov_letter(cx_, cy_):
    ctx.save(); ctx.translate(cx_, cy_); ctx.rotate(-0.04)
    rrect(-280 + 10, -330 + 14, 560, 660, 10); col((0, 0, 0), 0.2); ctx.fill()
    rrect(-280, -330, 560, 660, 10); fill_stroke((1, 1, 0.96), lw=7)
    for k_ in range(11): line([(-240, -230 + k_ * 50), (240, -230 + k_ * 50)], 2.5, (0.7, 0.8, 0.95))
    line([(-200, -330), (-200, 330)], 2.5, (0.95, 0.55, 0.6))
    txt("Dear Santa,", -170, -262, 50, (0.85, 0.15, 0.2), anchor="l")
    for k_, row in enumerate(("I don't want toys", "this year.", "I just want my", "DAD to come home.", "", "Love, Emma")):
        txt(row, -170, -160 + k_ * 50 * 1.0 + (20 if k_ > 1 else 0) + (30 if k_ > 4 else 0), 42, (0.25, 0.3, 0.55), anchor="l")
    hx_, hy_ = 150, 240
    ctx.new_path(); ctx.move_to(hx_, hy_ + 40); ctx.curve_to(hx_ - 60, hy_, hx_ - 36, hy_ - 52, hx_, hy_ - 22); ctx.curve_to(hx_ + 36, hy_ - 52, hx_ + 60, hy_, hx_, hy_ + 40)
    col((0.9, 0.2, 0.3)); ctx.fill()
    ctx.restore()

def pov_overlay(tt):
    mode, since = None, 0.0
    for (a_, v_) in povs:
        if tt >= a_: mode, since = v_, a_
    if not mode: return
    k_ = ease((tt - since) / 0.3); dy = (1 - k_) * 600 + math.sin(tt * 2.2) * 6
    ctx.save(); ctx.translate(0, dy)
    if mode == "hands":
        pov_hand(120, H + 120, 250, 1660, 1); pov_hand(W - 120, H + 120, W - 250, 1660, -1)
    elif mode == "letter":
        pov_letter(540, 1180); pov_hand(120, H + 120, 250, 1470, 1, True); pov_hand(W - 120, H + 120, W - 250, 1470, -1, True)
    elif mode == "phone":
        pov_phone(540, 1110, tt); pov_hand(80, H + 120, 300, 1500, 1, True); pov_hand(W - 80, H + 120, W - 300, 1500, -1, True)
    elif mode == "reach":
        r_ = math.sin(tt * 7) * 12
        pov_hand(160, H + 120, 340, 1420 + r_, 1); pov_hand(W - 160, H + 120, W - 340, 1420 - r_, -1)
    elif mode == "poster":
        ctx.save(); ctx.translate(540, 1560); ctx.scale(3.4, 3.4); draw_prop("lost_poster", 0, 0, tt); ctx.restore()
        pov_hand(120, H + 120, 290, 1520, 1, True); pov_hand(W - 120, H + 120, W - 290, 1520, -1, True)
    elif mode == "puppy":
        pet = getattr(ep, "POV_PET", "pup")
        if pet in CAST:
            ctx.save(); ctx.translate(560, 1560); ctx.scale(1.7, 1.7); ctx.translate(-540, -GROUND); cdog(pet, tt, xo=540); ctx.restore()
        pov_hand(100, H + 140, 330, 1700, 1, True); pov_hand(W - 100, H + 140, W - 330, 1700, -1, True)
    elif mode == "hug":
        pov_hand(-60, 2000, 360, 1660, 1, True); pov_hand(W + 60, 2000, W - 360, 1660, -1, True)
    ctx.restore()

def bubble(ln, tt, anchor):
    words = ln["text"].split()
    k = (tt - ln["t0"]) / max(0.3, (ln["t1"] - ln["t0"]) * 0.85)
    nshow = max(1, min(len(words), int(math.ceil(k * len(words)))))
    size = 60 if len(ln["text"]) < 32 else 54
    rows = wrap(words, size, 760)
    bw = max(text_w(" ".join(r).replace("*", ""), size) for r in rows) + 90
    bh = len(rows) * size * 1.2 + 56
    pop = 0.6 + 0.4 * ease((tt - ln["t0"] + 0.06) / 0.18) + 0.06 * math.sin(min(1, (tt - ln["t0"] + 0.06) / 0.18) * math.pi)
    ax, ay = anchor
    bx = min(max(ax - bw / 2, 30), W - bw - 30); by = max(ay - bh - 80, 20 if LANDSCAPE else 400)
    border = CAST[ln["who"]].get("color", NAVY)
    ctx.save(); ctx.translate(ax, by + bh); ctx.scale(pop, pop); ctx.translate(-ax, -(by + bh))
    rrect(bx + 6, by + 10, bw, bh, 44); col((0.1, 0.1, 0.3), 0.18); ctx.fill()
    tip_x = min(max(ax, bx + 60), bx + bw - 60)
    rrect(bx, by, bw, bh, 44)
    ctx.move_to(tip_x - 28, by + bh - 4); ctx.line_to(ax, min(ay - 12, by + bh + 70)); ctx.line_to(tip_x + 28, by + bh - 4)
    col((1, 1, 1)); ctx.fill_preserve(); col(border); ctx.set_line_width(8); ctx.stroke()
    rrect(bx + 5, by + 5, bw - 10, bh - 10, 40); col((1, 1, 1)); ctx.fill()
    i = 0
    for ri, r in enumerate(rows):
        cx_ = bx + 45
        for w_ in r:
            if i >= nshow: break
            hl = w_.startswith("*")
            ww = w_.replace("*", "")
            txt(ww, cx_, by + 28 + size * 0.6 + ri * size * 1.2, size, border if hl else NAVY, anchor="l")
            cx_ += text_w(ww + " ", size); i += 1
    ctx.restore()

def caption(ln, tt):
    a = min(1, (tt - ln["t0"] + 0.1) / 0.2, (ln["t1"] + 0.35 - tt) / 0.2)
    if a <= 0: return
    size = 54; rows = wrap(ln["text"].split(), size, 1500 if LANDSCAPE else 860)
    bh = len(rows) * size * 1.25 + 50; by = H - bh - 30 if LANDSCAPE else 1640
    bw_ = (max(text_w(" ".join(r).replace("*", ""), size) for r in rows) + 100) if LANDSCAPE else W - 120
    rrect(W / 2 - bw_ / 2, by, bw_, bh, 34); col((0.15, 0.13, 0.35), 0.82 * a); ctx.fill()
    for ri, r in enumerate(rows):
        tw = text_w(" ".join(r).replace("*", ""), size); cx_ = W / 2 - tw / 2
        for w_ in r:
            ww = w_.replace("*", "")
            txt(ww, cx_, by + 25 + size * 0.62 + ri * size * 1.25, size, (1, 0.82, 0.25) if w_.startswith("*") else (1, 1, 1), alpha=a, anchor="l")
            cx_ += text_w(ww + " ", size)

def rule_card(ln, tt):
    k = (tt - ln["t0"] + 0.06) / 0.35; a = min(1, k, (ln["t1"] + 1.4 - tt) / 0.3)
    if a <= 0: return
    pop = 0.7 + 0.3 * ease(k) + 0.05 * math.sin(min(1, k) * math.pi)
    ctx.set_source_rgba(0.05, 0.03, 0.12, 0.55 * a); ctx.paint()
    cw, chh = (1150, 520) if LANDSCAPE else (920, 640)
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(pop, pop); ctx.rotate(-0.02)
    rrect(-cw / 2 + 12, -chh / 2 + 16, cw, chh, 30); col((0, 0, 0), 0.35 * a); ctx.fill()
    rrect(-cw / 2, -chh / 2, cw, chh, 30); col((1, 0.96, 0.85), a); ctx.fill_preserve(); col((0.55, 0.35, 0.15), a); ctx.set_line_width(10); ctx.stroke()
    rrect(-cw / 2 + 24, -chh / 2 + 24, cw - 48, chh - 48, 20); col((0.85, 0.65, 0.3), a); ctx.set_line_width(4); ctx.stroke()
    for (sx, sy) in ((-cw / 2 + 60, -chh / 2 + 60), (cw / 2 - 60, -chh / 2 + 60), (-cw / 2 + 60, chh / 2 - 60), (cw / 2 - 60, chh / 2 - 60)):
        star(sx, sy, 22 + 4 * math.sin(tt * 5), (1, 0.8, 0.25), a, tt)
    txt(f"RULE #{ln['n']}", 0, -chh / 2 + 105, 90, (0.85, 0.15, 0.2), 0, alpha=a)
    size = 66; rows = wrap(ln["text"].split(), size, cw - 160)
    y0 = 40 - (len(rows) - 1) * size * 0.65
    for ri, r in enumerate(rows):
        tw = text_w(" ".join(r).replace("*", ""), size); cx_ = -tw / 2
        for w_ in r:
            ww = w_.replace("*", "")
            txt(ww, cx_, y0 + ri * size * 1.3, size, (0.85, 0.15, 0.2) if w_.startswith("*") else NAVY, alpha=a, anchor="l")
            cx_ += text_w(ww + " ", size)
    ctx.restore()

def chapter_label(tt):
    cur = None
    for (a_, title_) in chapters:
        if tt >= a_: cur = title_
    if not cur: return
    w_ = text_w(cur, 38) + 60
    rrect(30, 30, w_, 64, 32); col((0.15, 0.13, 0.35), 0.75); ctx.fill()
    txt(cur, 30 + w_ / 2, 62, 38, (1, 1, 1))

def last_before(lst, tt):
    cur = None
    for v in lst:
        if tt >= v[0]: cur = v
    return cur

def survival_hud(tt):
    tm_ = last_before(timers, tt)
    if tm_:
        t0_, left, rate, done = tm_
        rem = max(0, left - (tt - t0_) * rate)
        bw_, bh_ = 440, 150; bx_ = W / 2 - bw_ / 2; by_ = 60
        urgent = rem < 3 * 3600 and not done
        rrect(bx_ + 6, by_ + 8, bw_, bh_, 26); col((0, 0, 0), 0.35); ctx.fill()
        rrect(bx_, by_, bw_, bh_, 26); col((0.1, 0.09, 0.12)); ctx.fill_preserve()
        col((0.3, 0.85, 0.4) if done else (0.9, 0.2, 0.25)); ctx.set_line_width(8); ctx.stroke()
        txt(getattr(ep, "HUD_DONE", "SURVIVED") if done else getattr(ep, "HUD_TOP", "S U R V I V E"), W / 2, by_ + 34, 32, (0.3, 0.85, 0.4) if done else (0.95, 0.35, 0.35))
        hh = int(rem // 3600); mm = int(rem % 3600 // 60); ss = int(rem % 60)
        pulse = 1 + (0.04 * math.sin(tt * 12) if urgent else 0)
        txt(f"{hh:02d}:{mm:02d}:{ss:02d}", W / 2, by_ + 98, 84 * pulse, (1, 0.3, 0.3) if urgent else (1, 1, 1))
    ck = last_before(clocks, tt)
    if ck:
        txt(ck[1], 30, 285, 56, (1, 1, 1), 12, anchor="l")
        if ck[2]: txt(ck[2], 30, 345, 40, (1, 0.85, 0.25), 10, anchor="l")
    st = last_before(stamps, tt)
    if st and st[1]:
        k = ease((tt - st[0]) / 0.25)
        c = (0.3, 0.8, 0.4) if st[2] is True else (0.9, 0.25, 0.3) if st[2] is False else (0.25, 0.45, 0.95)
        w_ = text_w(st[1], 54) + 140
        ctx.save(); ctx.translate(W - 40 - w_ / 2, 300); ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); ctx.rotate(0.06)
        rrect(-w_ / 2, -50, w_, 100, 50); col(c); ctx.fill_preserve(); col((1, 1, 1)); ctx.set_line_width(6); ctx.stroke()
        txt(st[1], -30, 0, 54, (1, 1, 1))
        mx_ = w_ / 2 - 55
        if st[2] is True: line([(mx_ - 18, 0), (mx_ - 4, 16), (mx_ + 20, -18)], 10, (1, 1, 1))
        elif st[2] is False: line([(mx_ - 16, -16), (mx_ + 16, 16)], 10, (1, 1, 1)); line([(mx_ + 16, -16), (mx_ - 16, 16)], 10, (1, 1, 1))
        ctx.restore()

def big_caption(ln, tt):
    a = min(1, (tt - ln["t0"] + 0.1) / 0.15, (ln["t1"] + 0.3 - tt) / 0.15)
    if a <= 0: return
    words = ln["text"].upper().split()
    k = (tt - ln["t0"]) / max(0.3, (ln["t1"] - ln["t0"]) * 0.9)
    nshow = max(1, min(len(words), int(math.ceil(k * len(words)))))
    size = 86; rows = wrap(words, size, 980)
    y0 = 1600 - (len(rows) - 1) * size * 0.55
    i = 0
    for ri, r in enumerate(rows):
        tw = text_w(" ".join(r).replace("*", ""), size); cx_ = W / 2 - tw / 2
        for w_ in r:
            ww = w_.replace("*", "")
            if i < nshow:
                txt(ww, cx_, y0 + ri * size * 1.1, size, (1, 0.85, 0.2) if w_.startswith("*") else (1, 1, 1), 16, (0.05, 0.05, 0.08), alpha=a, anchor="l")
            cx_ += text_w(ww + " ", size); i += 1

def choice_card(ln, tt):
    k = ease((tt - ln["t0"] + 0.06) / 0.3); a = min(1, k, (ln["t1"] + 0.3 - tt) / 0.25)
    if a <= 0: return
    ctx.set_source_rgba(0.03, 0.03, 0.08, 0.6 * a); ctx.paint()
    txt("WHAT WOULD YOU DO?", W / 2, 640, 74, (1, 1, 1), 14, (0.05, 0.05, 0.08), alpha=a)
    for j, (lab, text_, c) in enumerate((("A", ln["a"], (0.9, 0.3, 0.3)), ("B", ln["b"], (0.25, 0.5, 0.95)))):
        y_ = 780 + j * 330
        ctx.save(); ctx.translate(-(1 - k) * (W if j == 0 else -W), 0)
        rrect(70, y_, W - 140, 270, 36); col((1, 1, 1), a); ctx.fill_preserve(); col(c, a); ctx.set_line_width(10); ctx.stroke()
        circle(180, y_ + 135, 72, c, (1, 1, 1), 6, a=a); txt(lab, 180, y_ + 135, 90, (1, 1, 1), alpha=a)
        rows = wrap(text_.split(), 58, 680)
        for ri, r in enumerate(rows):
            cx_ = 290
            for w_ in r:
                ww = w_.replace("*", "")
                txt(ww, cx_, y_ + 135 - (len(rows) - 1) * 36 + ri * 72, 58, c if w_.startswith("*") else NAVY, alpha=a, anchor="l")
                cx_ += text_w(ww + " ", 58)
        ctx.restore()
    if tt > ln["t1"] - ln.get("hold", 2.0) * 0 - 2.0:
        txt("COMMENT A OR B!", W / 2, 1520, 60, (1, 0.85, 0.2), 12, (0.05, 0.05, 0.08), alpha=a * (0.6 + 0.4 * math.sin(tt * 8)))

def sub_caption(ln, tt):
    a = min(1, (tt - ln["t0"] + 0.1) / 0.12, (ln["t1"] + 0.25 - tt) / 0.12)
    if a <= 0: return
    words = ln["text"].split()
    k = (tt - ln["t0"]) / max(0.3, (ln["t1"] - ln["t0"]) * 0.9)
    nshow = max(1, min(len(words), int(math.ceil(k * len(words)))))
    size = 62 if LANDSCAPE else 70; rows = wrap(words, size, 1500 if LANDSCAPE else 960)
    y0 = getattr(ep, "SUB_Y", 985 if LANDSCAPE else 1640) - (len(rows) - 1) * size * (1.15 if LANDSCAPE else 0.58)
    base = (1, 0.93, 0.6) if ln["kind"] == "narr" else (1, 1, 1)
    i = 0
    for ri, r in enumerate(rows):
        tw = text_w(" ".join(r).replace("*", ""), size); cx_ = W / 2 - tw / 2
        for w_ in r:
            ww = w_.replace("*", "")
            if i < nshow:
                txt(ww, cx_, y0 + ri * size * 1.15, size, (1, 0.8, 0.15) if w_.startswith("*") else base, 14, (0.08, 0.05, 0.05), alpha=a, anchor="l")
            cx_ += text_w(ww + " ", size); i += 1

def year_badge(tt):
    yr = year_at(tt)
    if not yr: return
    if LANDSCAPE or hasattr(ep, "YEAR_HOLD"):   # long videos (or YEAR_HOLD set): the time badge shows for a few seconds, then hides
        t0_ = max(a_ for (a_, v_) in years if tt >= a_)
        if tt - t0_ > getattr(ep, "YEAR_HOLD", 4.0): return
    w_ = text_w(yr, 52) + 70; y_ = 30 if LANDSCAPE else 372
    rrect(W / 2 - w_ / 2, y_, w_, 74, 37); col((0.45, 0.28, 0.15), 0.92); ctx.fill()
    txt(yr, W / 2, y_ + 37, 52, (1, 0.93, 0.75))

def stat_card(tt):
    for (a_, d_, v_, lab_, suf_) in stats:
        if not (a_ <= tt < a_ + d_): continue
        k = min(1, (tt - a_) / 1.3); k = 1 - (1 - k) ** 3
        al = min(1, (tt - a_) / 0.2, (a_ + d_ - tt) / 0.3)
        num = f"{int(round(v_ * k)):,}" + suf_
        ctx.set_source_rgba(0.08, 0.05, 0.03, 0.45 * al); ctx.paint()
        p_ = 1 + 0.06 * math.sin(min(1, (tt - a_) / 1.3) * math.pi)
        txt(num, W / 2, 900, 230 * p_, (1, 0.85, 0.25), 22, (0.25, 0.12, 0.05), alpha=al)
        txt(lab_, W / 2, 1080, 84, (1, 1, 1), 16, (0.25, 0.12, 0.05), alpha=al)

def hp_at(who, tt):
    v_, last_t, prev = 1.0, -9, 1.0
    for (a_, to_) in hp_ev.get(who, []):
        if tt >= a_: prev, v_, last_t = v_, to_, a_
    k_ = min(1, (tt - last_t) / 0.25)
    return prev + (v_ - prev) * k_, prev, tt - last_t

def fight_hud(tt):
    on = False
    for (a_, v_) in fight_on:
        if tt >= a_: on = v_
    F = getattr(ep, "FIGHT", None)
    if on and F:
        for side, who, name, c_ in ((-1, F["left"], F["names"][0], F["colors"][0]), (1, F["right"], F["names"][1], F["colors"][1])):
            v_, prev, age_ = hp_at(who, tt)
            bw, bh, by = 430, 46, 190
            bx = 40 if side < 0 else W - 40 - bw
            rrect(bx - 6, by - 6, bw + 12, bh + 12, 10); col((0.05, 0.05, 0.08), 0.9); ctx.fill()
            rrect(bx, by, bw, bh, 6); col((0.3, 0.08, 0.08)); ctx.fill()
            trail = prev if age_ < 0.7 else v_
            for val, cc in ((trail, (1, 1, 1)), (v_, (0.35, 0.9, 0.35) if v_ > 0.5 else (1, 0.8, 0.2) if v_ > 0.25 else (1, 0.25, 0.2))):
                w_ = bw * max(0, val)
                if w_ > 1:
                    rrect(bx if side < 0 else bx + bw - w_, by, w_, bh, 6); col(cc); ctx.fill()
            txt(name, bx if side < 0 else bx + bw, by - 38, 48, c_, 9, (0.05, 0.05, 0.08), anchor="l" if side < 0 else "r")
        txt("VS", W / 2, by + 22, 54, (1, 1, 1), 9, (0.05, 0.05, 0.08))
    for (a_, text_, d_, c_) in banners:
        if a_ <= tt < a_ + d_:
            k_ = (tt - a_) / d_
            sc_ = 1.6 - 0.6 * min(1, k_ * 5); al_ = min(1, (1 - k_) * 5)
            fs_ = min(150, 150 * (W - 160) / max(1, text_w(text_, 150)))
            ctx.save(); ctx.translate(W / 2, 330 if LANDSCAPE else 700); ctx.scale(sc_, sc_)
            txt(text_, 0, 0, fs_, c_, 22, (0.05, 0.03, 0.03), alpha=al_)
            ctx.restore()

def title(tt):
    if not "".join(TITLE).strip(): return          # no hook title (e.g. cover frames)
    for (a_, v_) in fight_on[::-1]:
        if tt >= a_:
            if v_: return
            break
    if getattr(ep, "TITLE_BAND", False):
        g = cairo.LinearGradient(0, 0, 0, 420); g.add_color_stop_rgba(0, 0.05, 0.03, 0.03, 0.6); g.add_color_stop_rgba(0.75, 0.05, 0.03, 0.03, 0.35)
        g.add_color_stop_rgba(1, 0.05, 0.03, 0.03, 0); ctx.rectangle(0, 0, W, 420); ctx.set_source(g); ctx.fill()
    if PART:
        pw = text_w(PART, 42) + 60
        rrect(W / 2 - pw / 2, 70, pw, 66, 33); col((1, 0.3, 0.45)); ctx.fill()
        txt(PART, W / 2, 103, 42, (1, 1, 1))
    s0 = min(84, 84 * 960 / text_w(TITLE[0], 84)); s1 = min(76, 76 * 960 / text_w(TITLE[1], 76))
    txt(TITLE[0], W / 2, 210, s0, (1, 1, 1), 16)
    txt(TITLE[1], W / 2, 305, s1, (1, 0.85, 0.25), 16)

# ------------------------------------------------------------------ render
nframes = int(DUR * FPS)
if BG3D:
    import json, glob as _g
    _meta = json.load(open(f"{BG3D}/anchors.json"))
    BG3D_FPS = _meta["fps"]; BG3D_ANCH = _meta["anchors"]; BG3D_N = len(_g.glob(f"{BG3D}/f_*.png"))
if PNG_TIMES:
    frame_list = [int(v * FPS) for v in PNG_TIMES]; ff = None
elif SEG:
    k_, n_ = SEG; frame_list = range(nframes * k_ // n_, nframes * (k_ + 1) // n_)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", f"{OUT}.seg{k_}.mp4"], stdin=subprocess.PIPE)
else:
    frame_list = range(nframes)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", OUT + ".wav", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
INDOOR = ("shelter", "street_night", "slots", "space", "orbit", "town_old", "paper", "lab", "lab_dark", "living_room", "living_room_broken", "shop", "bedroom", "island", "classroom", "classroom_open", "class_flat", "solid", "park", "park_icecream", "park_rain", "field", "beach", "forest", "forest_night", "street_day", "museum", "museum_open", "library", "living_room_night", "facility", "facility_breach", "site", "site_breach", "snowsite", "snowsite_breach", "sectorc", "sectorc_breach", "llanos", "peak", "falls", "river", "blocktown", "wheel", "redrealm", "yard", "hollow", "stage", "bikeshop")
for fi in frame_list:
    tt = fi / FPS
    sc = scene_at(tt)
    zs, zx, zy = zoom_at(tt)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()   # clear the previous frame
    if BG3D:
        fi3 = min(int(tt * BG3D_FPS), BG3D_N - 1)
        img = cairo.ImageSurface.create_from_png(f"{BG3D}/f_{fi3:04d}.png")
        ctx.save(); ctx.scale(W / img.get_width(), H / img.get_height()); ctx.set_source_surface(img, 0, 0); ctx.paint(); ctx.restore()
        an = BG3D_ANCH.get(str(fi3))
        if isinstance(an, list): an = {"leo": an}
        anchors = {k_: (v_[0] * W, v_[1] * H) for k_, v_ in (an or {}).items()}
        zs, zx, zy = 1.0, CX, CY
    shx = shy = 0.0
    for (it_, iw_, itx_, ib_) in impacts:
        if 0 <= tt - it_ < 0.3:
            amp_ = (30 if ib_ else 16) * (1 - (tt - it_) / 0.3); shx += random.uniform(-amp_, amp_); shy += random.uniform(-amp_, amp_)
    if not BG3D: ctx.save(); ctx.translate(CX + shx, CY + shy); ctx.scale(zs, zs); ctx.translate(-zx, -zy)
    if not BG3D: draw_bg(sc, tt)
    if not BG3D: anchors = {}
    if not BG3D and not sc.startswith("globe_view"):
        for who in sorted(CAST, key=lambda k: (2 if CAST[k].get("front") else int(CAST[k]["kind"] not in ("snowman", "object")), CAST[k]["kind"] == "dog", CAST[k].get("z", -CAST[k].get("look", {}).get("lift", 0)))):
            if CAST[who].get("card"): continue
            kd = CAST[who]["kind"]
            anchors[who] = snowman(who, tt) if kd == "snowman" else cdog(who, tt) if kd == "dog" else beast(who, tt) if kd == "beast" else lanky(who, tt) if kd == "lanky" else oldman(who, tt) if kd == "oldman" else silbon(who, tt) if kd == "silbon" else warrior(who, tt) if kd in ("wukong", "thor", "erlang") else hound(who, tt) if kd == "hound" else block(who, tt) if kd == "block" else llorona(who, tt) if kd == "llorona" else cucuy(who, tt) if kd == "cucuy" else chupa(who, tt) if kd == "chupa" else reptile(who, tt) if kd == "reptile" else guardian(who, tt) if kd == "guardian" else scarlet(who, tt) if kd == "scarlet" else metanormal(who, tt) if kd == "meta" else doctor(who, tt) if kd == "doctor" else mimic(who, tt) if kd == "mimic" else knight(who, tt) if kd == "knight" else horseman(who, tt) if kd == "horseman" else human(who, tt) if kd == "human" else scp_icon(who, tt) if kd == "icon" else obj(who, tt) if kd == "object" else teen(who, tt) if kd == "teen" else toon(who, tt) if kd == "toon" else kid(who, tt)
    if not BG3D: ctx.restore()
    if not BG3D and sc not in INDOOR and not sc.startswith("globe_view") and not sc.startswith("island"): draw_flakes(tt, sc == "night", mode_at(weathers, tt))
    if mode_at(weathers, tt) == "rain": draw_rain(tt)
    if mode_at(weathers, tt) == "confetti": draw_confetti(tt)
    if mode_at(darks, tt): ctx.set_source_rgba(0.02, 0.02, 0.08, float(mode_at(darks, tt))); ctx.paint()
    pov_overlay(tt)
    if sc.startswith("snowsite"): snow_overlay(tt)
    gk_ = track_at("grey", tt, 0.0)
    if gk_ > 0.001:                                       # SCP-CN-2510: the whole world loses its colour
        ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); ctx.set_source_rgba(0.5, 0.5, 0.5, min(1.0, gk_)); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
    if getattr(ep, "GRADE", False): cine_grade(tt, red=sc.endswith("breach") or sc == "redrealm")
    if torches: torch_overlay(tt, zs, zx, zy)
    for bw_, bl_ in badges.items():                       # heart counters (kid / teen heads)
        cur_ = None; t0b = 0.0
        for (bt_, bs_) in bl_:
            if tt >= bt_: cur_, t0b = bs_, bt_
        if cur_ is None or cur_ == "" or bw_ not in anchors or not anchors[bw_]: continue
        ax_, ay_ = BADGEPTS.get(bw_, anchors[bw_]); pop_ = 1 + 0.35 * max(0.0, 1 - (tt - t0b) / 0.3)
        if cur_ == "LIE":                                 # golden bell swinging over a liar ("In this town" #4)
            if tt - t0b > 1.9: continue
            sx_, sy_ = (ax_ - zx) * zs + CX, (ay_ - 90 - zy) * zs + CY; k_ = min(1.0, (tt - t0b) / 0.15, (1.9 - (tt - t0b)) / 0.25)
            ctx.save(); ctx.translate(sx_, sy_ - 40); s_ = pop_ * max(0.75, min(1.3, zs)); ctx.scale(s_, s_)
            ctx.rotate(math.sin((tt - t0b) * 14) * 0.45 * math.exp(-(tt - t0b) * 1.2))
            ctx.new_path(); ctx.move_to(-14, -70); ctx.curve_to(-14, -88, 14, -88, 14, -70); col(OUTL, k_); ctx.set_line_width(7); ctx.stroke()
            ctx.new_path(); ctx.move_to(-62, 40); ctx.curve_to(-50, 10, -48, -66, 0, -68); ctx.curve_to(48, -66, 50, 10, 62, 40); ctx.curve_to(30, 50, -30, 50, -62, 40); ctx.close_path()
            g_ = cairo.LinearGradient(-60, 0, 60, 0); g_.add_color_stop_rgba(0, 0.85, 0.55, 0.1, k_); g_.add_color_stop_rgba(0.4, 1, 0.9, 0.45, k_); g_.add_color_stop_rgba(1, 0.8, 0.5, 0.08, k_)
            ctx.set_source(g_); ctx.fill_preserve(); col(OUTL, k_); ctx.set_line_width(5); ctx.stroke()
            circle(0, 50, 13, (0.7, 0.45, 0.08), OUTL, 4)
            ctx.restore()
            txt("LIE!", sx_ + 110 * s_, sy_ - 70, 60, (0.95, 0.15, 0.12), 10, (1, 1, 1), alpha=k_)
            continue
        sx_, sy_ = (ax_ - zx) * zs + CX, (ay_ - 40 - getattr(ep, "BADGE_DY", 0) - getattr(ep, "BADGE_DYS", {}).get(bw_, 0) - zy) * zs + CY   # BADGE_DY: lift above party hats
        red_ = cur_.strip() in ("0", "$0"); coin_ = cur_.startswith("$"); own_ = cur_ == "OWNER"
        clk_ = cur_.startswith("T:"); done_ = cur_ == "DONE"
        if clk_: cur_ = cur_[2:]; red_ = cur_.startswith("0 ")
        if coin_: cur_ = cur_[1:]
        ctx.save(); ctx.translate(sx_, sy_); ctx.scale(pop_ * max(0.7, min(1.3, zs)), pop_ * max(0.7, min(1.3, zs)))
        w_ = text_w(cur_, 44) + 92; rrect(-w_ / 2, -36, w_, 72, 36)
        col((0.98, 0.8, 0.25) if own_ else (0.45, 0.85, 0.45) if done_ else (1, 0.82, 0.82) if (clk_ and red_) else (1, 1, 1)); ctx.fill_preserve(); col(OUTL); ctx.set_line_width(5); ctx.stroke()
        hx0 = -w_ / 2 + 38
        if clk_:
            circle(hx0, 0, 22, (1, 1, 1), OUTL, 4); line([(hx0, 0), (hx0, -14)], 4, OUTL); line([(hx0, 0), (hx0 + 10, 4)], 4, OUTL)
            for q_ in range(12):
                aq = q_ / 12 * 2 * math.pi; circle(hx0 + math.cos(aq) * 16, math.sin(aq) * 16, 1.6, OUTL)
        elif done_:
            line([(hx0 - 14, 0), (hx0 - 4, 12), (hx0 + 16, -14)], 8, (1, 1, 1))
        elif coin_:
            circle(hx0, 0, 21, (0.6, 0.6, 0.65) if red_ else (0.98, 0.78, 0.2), OUTL, 4); txt("$", hx0, 1, 26, (0.35, 0.35, 0.4) if red_ else (0.55, 0.32, 0.05))
        elif own_:
            ctx.new_path(); ctx.move_to(hx0 - 22, 14); ctx.line_to(hx0 - 24, -16); ctx.line_to(hx0 - 10, -2); ctx.line_to(hx0, -22); ctx.line_to(hx0 + 10, -2); ctx.line_to(hx0 + 24, -16); ctx.line_to(hx0 + 22, 14); ctx.close_path()
            fill_stroke((1, 0.95, 0.6), OUTL, 4)
        else:
            ctx.new_path(); ctx.move_to(hx0, 16); ctx.curve_to(hx0 - 30, -6, hx0 - 18, -30, hx0, -14); ctx.curve_to(hx0 + 18, -30, hx0 + 30, -6, hx0, 16); ctx.close_path()
            col((0.6, 0.6, 0.65) if red_ else (0.95, 0.25, 0.35)); ctx.fill()
        txt(cur_, hx0 + 30, 2, 44, (0.1, 0.1, 0.12), anchor="l")
        ctx.restore()
    for (tg0, tgw, tgs, tgd) in tags:                     # "YOU" marker over a character
        if tg0 <= tt < tg0 + tgd and tgw in HEADPTS:
            hx_, hy_ = HEADPTS[tgw]; k_ = min(1.0, (tt - tg0) / 0.2, (tg0 + tgd - tt) / 0.2)
            sx_, sy_ = (hx_ - zx) * zs + CX, (hy_ - 150 - zy) * zs + CY - 10 * abs(math.sin(tt * 5))
            txt(tgs, sx_, sy_ - 60, 76, (1, 0.85, 0.2), 14, (0.08, 0.05, 0.05), alpha=k_)
            ctx.new_path(); ctx.move_to(sx_ - 26, sy_ - 8); ctx.line_to(sx_ + 26, sy_ - 8); ctx.line_to(sx_, sy_ + 24); ctx.close_path()
            col((0.08, 0.05, 0.05), k_); ctx.set_line_width(10); ctx.stroke_preserve(); col((1, 0.85, 0.2), k_); ctx.fill()
    for ln in lines:
        if ln["t0"] - 0.06 <= tt < ln["t1"] + 0.3:
            if getattr(ep, "SUBS", False) and ln["kind"] in ("narr", "say"): sub_caption(ln, tt)
            elif ln["kind"] == "narr": big_caption(ln, tt) if BIGCAP else caption(ln, tt)
            elif ln["kind"] in ("rule", "choice"): pass
            elif anchors.get(ln["who"]):
                ax, ay = anchors[ln["who"]]
                bubble(ln, tt, ((ax - zx) * zs + CX, (ay - zy) * zs + CY))
            elif ln["kind"] == "say" and CAST.get(ln["who"], {}).get("offscreen"):   # voice on the phone etc.
                caption(ln, tt)
    ins_on = False
    for (a_, d_, it_, s_, dy_) in inserts:      # insert shot: a prop shown big on top of the scene and the bubbles
        if a_ <= tt < a_ + d_:
            ins_on = True; k_ = ease(min((tt - a_) / 0.25, (a_ + d_ - tt) / 0.25))
            ctx.set_source_rgba(0.03, 0.03, 0.08, 0.6 * k_); ctx.paint()
            z_ = s_ * (0.8 + 0.2 * k_)
            INS_T0[0] = a_
            ctx.save(); ctx.translate(W / 2, H / 2 + dy_ + (1 - k_) * 300); ctx.scale(z_, z_); draw_prop(it_, 0, 0, tt); ctx.restore()
    if ins_on and getattr(ep, "SUBS", False):   # subtitles stay readable over an insert
        for ln in lines:
            if ln["t0"] - 0.06 <= tt < ln["t1"] + 0.3 and ln["kind"] in ("narr", "say"): sub_caption(ln, tt)
    elif ins_on and getattr(ep, "INSERT_CAPS", False):   # narration / lines as captions on top of an insert
        for ln in lines:
            if ln["t0"] - 0.06 <= tt < ln["t1"] + 0.3 and ln["kind"] in ("narr", "say"):
                big_caption(ln, tt) if (BIGCAP and ln["kind"] == "narr") else caption(ln, tt)
    for ln in lines:
        if ln["kind"] == "rule" and ln["t0"] - 0.06 <= tt < ln["t1"] + 1.5: rule_card(ln, tt)
    for ln in lines:
        if ln["kind"] == "choice" and ln["t0"] - 0.06 <= tt < ln["t1"] + 0.3: choice_card(ln, tt)
    for (it_, iw_, itx_, ib_) in impacts:
        if getattr(ep, "IMPACT_STYLE", "") == "real":
            idur_ = 1.1 if itx_ in ("pillar", "lightpillar") else 0.4
            if 0 <= tt - it_ < idur_ and iw_ in HITPTS:
                hx_, hy_ = HITPTS[iw_]
                fx_ = itx_ if itx_ in ("fire", "goo", "spark", "pillar", "lightpillar") else CAST[iw_].get("look", {}).get("fx")
                draw_real_impact((hx_ - zx) * zs + CX, (hy_ - zy) * zs + CY, (tt - it_) / idur_, ib_, CAST[iw_].get("look", {}).get("armor", False), int(it_ * 100), fx_)
                if tt - it_ < 0.05: ctx.set_source_rgba(1, 1, 1, 0.22); ctx.paint()
            continue
        if 0 <= tt - it_ < 0.45 and anchors.get(iw_):
            ax_, ay_ = anchors[iw_]; px_, py_ = (ax_ - zx) * zs + CX, (ay_ - zy) * zs + CY + 170 * zs
            k_ = (tt - it_) / 0.45; sz_ = (1.4 if ib_ else 1.0) * (0.6 + 0.5 * min(1, k_ * 4))
            al_ = 1 - max(0, k_ - 0.6) / 0.4
            ctx.save(); ctx.translate(px_, py_); ctx.scale(sz_, sz_); ctx.rotate(-0.15)
            ctx.new_path()
            for q_ in range(20):
                a_ = q_ / 20 * 2 * math.pi; r_ = 120 if q_ % 2 == 0 else 70
                ctx.line_to(math.cos(a_) * r_, math.sin(a_) * r_ * 0.8)
            ctx.close_path(); col((1, 0.85, 0.15), al_); ctx.fill_preserve(); col((0.9, 0.15, 0.1), al_); ctx.set_line_width(6); ctx.stroke()
            txt(itx_, 0, 0, 58, (0.9, 0.12, 0.1), 8, (1, 1, 1), alpha=al_)
            ctx.restore()
            if k_ < 0.15: ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - k_ / 0.15)); ctx.paint()
    for (dt_, dw_) in dusts:
        if 0 <= tt - dt_ < 0.8:
            k_ = (tt - dt_) / 0.8; fx_ = (char_x(dw_, tt)[0] - zx) * zs + CX; fy_ = (GROUND - zy) * zs + CY
            for q_ in range(8):
                a_ = q_ / 8 * math.pi; d_ = 60 + k_ * 260
                circle(fx_ + math.cos(a_) * d_ * (1 if q_ % 2 else -1) * 1.2, fy_ - 20 - math.sin(a_) * 40 * k_, (40 + 50 * k_) * zs, (0.93, 0.95, 1.0) if sc.startswith("snowsite") else (0.65, 0.65, 0.7), a=0.6 * (1 - k_))
    if getattr(ep, "VIGNETTE", False) or any(tt >= v_ for v_ in vign_on):
        g_ = cairo.RadialGradient(W / 2, H * 0.55, 380, W / 2, H * 0.55, 1150)
        g_.add_color_stop_rgba(0, 0, 0, 0, 0); g_.add_color_stop_rgba(1, 0, 0, 0.02, 0.6); ctx.set_source(g_); ctx.paint()
    fight_hud(tt)
    for f0_ in flashes:
        if 0 <= tt - f0_ < 0.6:
            ctx.set_source_rgba(1, 1, 0.92, 0.85 * (1 - (tt - f0_) / 0.6)); ctx.paint()
    stat_card(tt)
    if years: year_badge(tt)
    if LANDSCAPE: chapter_label(tt)
    elif HUD: survival_hud(tt)
    else: title(tt)
    for f0 in fades:
        if f0 <= tt < f0 + 0.9:
            ctx.set_source_rgba(0.05, 0.05, 0.15, math.sin((tt - f0) / 0.9 * math.pi)); ctx.paint()
    if end_t and tt > end_t:
        a = ease((tt - end_t) / 0.6)
        ctx.set_source_rgba(0.12, 0.1, 0.3, a * 0.88); ctx.paint()
        for i in range(14):
            star((i * 197) % W, 100 + (i * 331) % (H - 200), 14 + (i % 3) * 6, (1, 0.9, 0.4), a * (0.5 + 0.5 * math.sin(tt * 4 + i)), tt)
        ey_ = H * 0.42
        txt(END_TITLE, W / 2, ey_, min(92, 92 * 960 / text_w(END_TITLE, 92)), (1, 1, 1), 14, alpha=a)
        p = 1 + 0.05 * math.sin(tt * 6)
        rrect(W / 2 - 330 * p, ey_ + 130, 660 * p, 130, 65); col((1, 0.3, 0.45), a); ctx.fill()
        txt(NEXT, W / 2, ey_ + 195, 60 * p, (1, 1, 1), alpha=a)
    if ff: ff.stdin.write(surf.get_data())
    else: surf.write_to_png(f"{OUT}.{fi / FPS:.1f}.png")
    if fi % 600 == 0: print(f"  frame {fi}/{nframes}", flush=True)
if ff: ff.stdin.close(); ff.wait()
print("done:", OUT)
