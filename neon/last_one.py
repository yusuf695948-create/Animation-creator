"""'Last one ... wins' neon elimination Shorts (glowing stick figures labelled with traits).
Usage:  python3 neon/last_one.py neon/hang_config.py
The config file defines OUT, TITLE, HUD_LABEL, TRAITS (name, color, drop time, quote, voice), WINNER, FINAL_LINES.
"""
import importlib.util, math, os, subprocess, sys, wave
import numpy as np
import cairo
import soundfile as sf

spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); cfg = importlib.util.module_from_spec(spec); spec.loader.exec_module(cfg)
W, H, FPS, SR = 1080, 1920, 60, 24000
FONT = "DejaVu Sans Mono"
TRAITS = cfg.TRAITS                 # list of dicts: name, color, drop (s) or None for winner, quote, voice
REVEAL_T = cfg.REVEAL_T; END_T = cfg.END_T; DUR = cfg.DUR
SIM_SPEED = cfg.SIM_SPEED           # simulated seconds per real second for the hang timer
POS = cfg.POSITIONS                 # bar centre positions (x, y) in virtual coords (screen = virtual * SCALE)
S = getattr(cfg, "SCALE", 1.3); VW = W / S

# ---------------------------------------------------------------- voices
os.makedirs("cache", exist_ok=True)
from kokoro_onnx import Kokoro
kok = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
def tts(text, voice, speed=1.05):
    fn = f"cache/{abs(hash((voice, speed, text))) % 10**12}.wav"
    if not os.path.exists(fn):
        s, sr = kok.create(text, voice=voice, speed=speed, lang="en-gb" if voice[0] == "b" else "en-us")
        idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 600): idx[-1] + 1200]; sf.write(fn, s, sr)
    return sf.read(fn)[0]

# ---------------------------------------------------------------- audio: driving beat + sfx + voices
N = int((DUR + 0.5) * SR); audio = np.zeros(N)
rng = np.random.default_rng(1)
def add(sig, at, vol=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: audio[i:j] += sig[:j - i] * vol
def env_t(sec): return np.arange(int(sec * SR)) / SR
def kick():
    t = env_t(0.35); return np.sin(2 * np.pi * (45 + 120 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.12)
def snare():
    t = env_t(0.25); return (rng.normal(0, 1, len(t)) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.5) * np.exp(-t / 0.06)
def hat():
    t = env_t(0.05); x = rng.normal(0, 1, len(t)); return np.diff(x, prepend=0) * np.exp(-t / 0.012)
def bass(f, sec):
    t = env_t(sec); return np.tanh(np.sin(2 * np.pi * f * t) * 2.5) * np.exp(-t / (sec * 0.7)) * np.minimum(1, t / 0.01)
def pad(f, sec):
    t = env_t(sec); s = sum(np.sin(2 * np.pi * f * m * t + m) for m in (1, 1.5, 2.0, 2.997))
    return s * np.minimum(1, t / 0.6) * np.minimum(1, (sec - t) / 0.6) / 4
bpm = 124; beat = 60 / bpm
notes = [55.0, 55.0, 65.4, 49.0]
b = 0; tm = 0.3
drops = sorted(t["drop"] for t in TRAITS if t["drop"])
while tm < END_T:
    lvl = 1 + sum(1 for d in drops if d <= tm)                  # intensity grows with each drop
    if tm < REVEAL_T - 1.2 or tm > REVEAL_T:
        add(kick(), tm, 0.55)
        if lvl >= 2 and b % 2 == 1: add(snare(), tm, 0.22)
        for h_ in range(2 if lvl < 3 else 4): add(hat(), tm + h_ * beat / (2 if lvl < 3 else 4), 0.05)
        if b % 2 == 0: add(bass(notes[(b // 4) % 4], beat * 1.8), tm, 0.22)
    if b % 8 == 0: add(pad(notes[(b // 8) % 4] * 4, beat * 8), tm, 0.05)
    b += 1; tm += beat
t_r = env_t(1.2); add(rng.normal(0, 1, len(t_r)) * (t_r / 1.2) ** 2 * 0.25, REVEAL_T - 1.2)      # riser
add(kick(), REVEAL_T, 1.0); add(pad(110, 4.0), REVEAL_T, 0.12)
t_i = env_t(1.5); add(np.sin(2 * np.pi * 55 * t_i) * np.exp(-t_i / 0.5) * 0.6, REVEAL_T)
voice_lines = []
for tr in TRAITS:
    if tr["drop"]:
        t_ = env_t(0.4); add(np.sin(2 * np.pi * 70 * t_ * (1 - t_)) * np.exp(-t_ / 0.08) * 0.7, tr["drop"] + 0.45)   # floor thud
        clip = tts(tr["quote"], tr["voice"]); add(clip, tr["drop"] - 0.1, 1.1)
        voice_lines.append((tr["drop"] - 0.1, tr["drop"] - 0.1 + len(clip) / SR, tr))
t0 = REVEAL_T + 0.9
for text, voice in cfg.FINAL_LINES:
    clip = tts(text.replace("*", ""), voice, 1.0); add(clip, t0, 1.2); voice_lines.append((t0, t0 + len(clip) / SR, {"final": text})); t0 += len(clip) / SR + 0.35
audio = np.tanh(audio * 1.2) * 0.9
wav = cfg.OUT + ".wav"
with wave.open(wav, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((audio * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def col(c, a=1.0): ctx.set_source_rgba(*c, a)
def txt(s, x, y, size, c=(1, 1, 1), a=1.0, anchor="c", bold=True, glow=None):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size); xb, yb, tw, th, _, _ = ctx.text_extents(s)
    x0 = x - tw / 2 - xb if anchor == "c" else x - xb
    if glow:
        for wdt, al in ((14, 0.08), (8, 0.15)):
            ctx.new_path(); ctx.move_to(x0, y - th / 2 - yb); ctx.text_path(s); col(glow, al * a); ctx.set_line_width(wdt); ctx.stroke()
    ctx.new_path(); ctx.move_to(x0, y - th / 2 - yb); ctx.text_path(s); col(c, a); ctx.fill()
    return ctx.text_extents(s)[4]
def neon_path(draw, c, width, a=1.0, glow=True):
    if glow:
        for wdt, al in ((width * 4.5, 0.06), (width * 2.8, 0.12), (width * 1.7, 0.25)):
            draw(); col(c, al * a); ctx.set_line_width(wdt); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    draw(); col(tuple(min(1, v * 0.6 + 0.4) for v in c), a); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
def rrect(x, y, w, h, r):
    ctx.new_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

FLOOR_Y = getattr(cfg, "FLOOR_Y", 1330)
def background(tt):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.05, 0.09); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
    ctx.set_source(g); ctx.paint()
    # spotlight
    g2 = cairo.RadialGradient(W / 2, 300, 50, W / 2, 900, 900); g2.add_color_stop_rgba(0, 0.6, 0.7, 1, 0.13); g2.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g2); ctx.paint()
    # gym windows
    for i in range(6):
        x = 40 + i * 180
        rrect(x, 420, 120, 60, 6); col((0.15, 0.2, 0.35), 0.35); ctx.fill()
    # perspective grid floor
    vx, vy = W / 2, 420
    for i in range(-12, 13):
        x_b = W / 2 + i * 160
        ctx.new_path(); ctx.move_to(vx + (x_b - vx) * 0.2, 600); ctx.line_to(x_b, H); col((0.35, 0.4, 0.55), 0.18); ctx.set_line_width(2); ctx.stroke()
    for k in range(12):
        y = 600 + (H - 600) * ((k / 11) ** 1.6)
        ctx.new_path(); ctx.move_to(0, y); ctx.line_to(W, y); col((0.35, 0.4, 0.55), 0.18); ctx.set_line_width(2); ctx.stroke()
        for i in range(-12, 13):
            x_b = W / 2 + i * 160; xx = vx + (x_b - vx) * (0.2 + 0.8 * (y - 600) / (H - 600))
            ctx.new_path(); ctx.arc(xx, y, 3, 0, 2 * math.pi); col((0.9, 0.8, 0.5), 0.35); ctx.fill()

def bar(x, y, c, a):
    for sx in (-110, 110):
        ctx.new_path(); ctx.move_to(x + sx, y); ctx.line_to(x + sx, y + 330); col((0.45, 0.48, 0.55), 0.8 * a); ctx.set_line_width(8); ctx.stroke()
    neon_path(lambda: (ctx.new_path(), ctx.move_to(x - 130, y), ctx.line_to(x + 130, y)), (0.75, 0.8, 0.9), 9, a, glow=False)

def stick(x, y, c, tt, state, k_drop, shake, a=1.0):
    """state: hang | fall | sit. (x, y) = bar centre."""
    if state == "hang":
        sway = math.sin(tt * 1.6 + x) * 6
        tr = math.sin(tt * 40 + x) * shake
        hx1, hx2 = x - 28, x + 28
        head = (x + sway * 0.3 + tr, y + 70)
        neck = (x + sway * 0.4 + tr, y + 100); hip = (x + sway + tr, y + 210)
        knee_l = (hip[0] - 18, hip[1] + 75); knee_r = (hip[0] + 14, hip[1] + 72)
        foot_l = (knee_l[0] + 6 + sway, knee_l[1] + 70); foot_r = (knee_r[0] + 22 + sway, knee_r[1] + 58)
        segs = [[(hx1, y), (neck[0] - 18, neck[1] - 8), neck], [(hx2, y), (neck[0] + 18, neck[1] - 8), neck],
                [neck, hip], [hip, knee_l, foot_l], [hip, knee_r, foot_r]]
    else:
        fy = FLOOR_Y - 160 + (y - (FLOOR_Y - 160)) * 0          # floor reference
        if state == "fall":
            p = ease(k_drop); yy = y + (FLOOR_Y - 330 - y) * (k_drop ** 2)
            head = (x, yy + 70); neck = (x, yy + 100); hip = (x, yy + 210)
            segs = [[(x - 40, yy + 20), neck], [(x + 40, yy + 20), neck], [neck, hip], [hip, (x - 25, hip[1] + 80), (x - 20, hip[1] + 150)],
                    [hip, (x + 25, hip[1] + 80), (x + 20, hip[1] + 150)]]
        else:  # kneel, head down
            base = FLOOR_Y - 180
            hip = (x, base + 70); neck = (x + 18, base - 30); head = (x + 34, base - 58)
            segs = [[neck, hip], [hip, (x - 30, base + 110), (x + 30, base + 115)], [hip, (x + 5, base + 112), (x + 55, base + 118)],
                    [neck, (x + 40, base + 30), (x + 50, base + 80)], [neck, (x + 10, base + 30), (x + 20, base + 85)]]
    def draw_segs():
        ctx.new_path()
        for sgm in segs:
            ctx.move_to(*sgm[0])
            for pt in sgm[1:]: ctx.line_to(*pt)
    neon_path(draw_segs, c, 16, a)
    neon_path(lambda: (ctx.new_path(), ctx.arc(head[0], head[1], 30, 0, 2 * math.pi)), c, 14, a)
    ctx.new_path(); ctx.arc(head[0], head[1], 28, 0, 2 * math.pi); col(tuple(min(1, v * 0.6 + 0.4) for v in c), a); ctx.fill()

def label(x, y, name, c, a=1.0, dim=False):
    fs_ = 24 if dim else 36
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(fs_)
    tw = ctx.text_extents(name)[4]
    rrect(x - tw / 2 - 14, y - fs_ * 0.75, tw + 28, fs_ * 1.5, 10); col((0.05, 0.05, 0.08), 0.85 * a); ctx.fill()
    txt(name, x, y, fs_, (0.5, 0.5, 0.55) if dim else c, a, glow=None if dim else c)

def gray(c): g_ = sum(c) / 3 * 0.6 + 0.2; return (g_, g_, g_ + 0.03)

def scramble(word, k, tt):
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?#%&"
    n = int(len(word) * k)
    return "".join(word[i] if i < n else chars[int(tt * 30 + i * 7) % len(chars)] for i in range(len(word)))

# ---------------------------------------------------------------- render
if "--png" in sys.argv:
    times = [float(v) for v in sys.argv[sys.argv.index("--png") + 1].split(",")]; frames = [int(v * FPS) for v in times]; ff = None
else:
    frames = range(int(DUR * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", cfg.OUT], stdin=subprocess.PIPE)
CHALLENGE = getattr(cfg, "CHALLENGE", "hang")

def plank_pts(x, y, tt, mode, k, sag, shake):
    """Figure facing left on a mat; y = floor line. mode: hold | fall | flat."""
    tr_ = math.sin(tt * 40 + x) * shake
    hold = dict(feet=(x + 190, y - 10), hip=(x + 25, y - 62 + sag + tr_), sh=(x - 115, y - 88 + tr_), el=(x - 118, y - 12), hand=(x - 185, y - 12),
                head=(x - 165, y - 112 + tr_))
    flat = dict(feet=(x + 190, y - 10), hip=(x + 25, y - 18), sh=(x - 115, y - 22), el=(x - 170, y - 14), hand=(x - 220, y - 12), head=(x - 165, y - 30))
    if mode == "hold": return hold
    if mode == "flat": return flat
    e = ease(k); return {key: (hold[key][0] + (flat[key][0] - hold[key][0]) * e, hold[key][1] + (flat[key][1] - hold[key][1]) * e) for key in hold}

def plank_fig(P, c, a=1.0):
    def segs():
        ctx.new_path(); ctx.move_to(*P["feet"]); ctx.line_to(*P["hip"]); ctx.line_to(*P["sh"])
        ctx.move_to(*P["sh"]); ctx.line_to(*P["el"]); ctx.line_to(*P["hand"])
    neon_path(segs, c, 15, a)
    hx, hy = P["head"]
    neon_path(lambda: (ctx.new_path(), ctx.arc(hx, hy, 28, 0, 2 * math.pi)), c, 13, a)
    ctx.new_path(); ctx.arc(hx, hy, 26, 0, 2 * math.pi); col(tuple(min(1, v * 0.6 + 0.4) for v in c), a); ctx.fill()

winner = [t for t in TRAITS if not t["drop"]][0]
for fi in frames:
    tt = fi / FPS
    background(tt)
    alive = [t for t in TRAITS if not t["drop"] or tt < t["drop"]]
    ctx.save(); ctx.scale(S, S)
    for tr, (x, y) in (zip(TRAITS, POS) if CHALLENGE == "plank" else []):
        d = tr["drop"]; c = tr["color"]; is_win = tr is winner
        if is_win and tt >= REVEAL_T: c = cfg.WINNER_COLOR
        rrect(x - 230, y - 6, 460, 18, 8); col((0.2, 0.25, 0.4), 0.9); ctx.fill()
        lx = x + 250
        if not d or tt < d:
            shake = min(4, max(0, (tt - 2) * 0.15)) * (0.4 if is_win else 1)
            if d and d - tt < 1.2: shake = 9
            sag = min(28, max(0, tt - 1) * 1.4) * (0.25 if is_win else 1)
            plank_fig(plank_pts(x, y, tt, "hold", 0, sag, shake), c)
            name = tr["name"]
            if is_win and tt >= REVEAL_T: name = scramble(cfg.WINNER, min(1, (tt - REVEAL_T) / 0.8), tt)
            txt(name, lx, y - 55, 38, c, anchor="l", glow=c)
        else:
            k = (tt - d) / 0.4
            plank_fig(plank_pts(x, y, tt, "fall" if k < 1 else "flat", min(1, k), 0, 0), c if k < 1 else gray(c), 1.0 if k < 1 else 0.6)
            txt(tr["name"], lx, y - 55, 32, (0.5, 0.5, 0.55), 0.9, anchor="l")
            txt(f"QUIT {int(d * SIM_SPEED // 60)}:{int(d * SIM_SPEED % 60):02d}", lx, y - 15, 24, (1, 0.35, 0.35), 0.9, anchor="l")
    for tr, (x, y) in (zip(TRAITS, POS) if CHALLENGE != "plank" else []):
        d = tr["drop"]; c = tr["color"]
        is_win = tr is winner
        if is_win and tt >= REVEAL_T: c = cfg.WINNER_COLOR
        a = 1.0
        bar(x, y, c, 0.9)
        if not d or tt < d:
            shake = min(5, max(0, (tt - 2) * 0.15)) * (0.4 if is_win else 1)
            if d and d - tt < 1.2: shake = 10
            stick(x, y, c, tt, "hang", 0, shake)
            name = tr["name"]
            if is_win:
                if tt >= REVEAL_T: name = scramble(cfg.WINNER, min(1, (tt - REVEAL_T) / 0.8), tt)
            label(x, y + 380 if not is_win else y + 380, name, c)
        else:
            k = (tt - d) / 0.45
            if k < 1: stick(x, y, c, tt, "fall", k, 0)
            else: stick(x, y, gray(c), tt, "sit", 1, 0, 0.75)
            label(x, FLOOR_Y - 6 if k >= 1 else y + 380, tr["name"], c, 0.8, dim=k >= 1)
            if k >= 1:
                txt(f"QUIT {int(d * SIM_SPEED // 60)}:{int(d * SIM_SPEED % 60):02d}", x, FLOOR_Y + 22, 20, (1, 0.35, 0.35), 0.9)
    # winner glow burst
    if tt >= REVEAL_T:
        x, y = POS[TRAITS.index(winner)]
        k = min(1, (tt - REVEAL_T) / 0.6)
        gy = y + 150 if CHALLENGE != "plank" else y - 60
        g3 = cairo.RadialGradient(x, gy, 10, x, gy, 420); g3.add_color_stop_rgba(0, *cfg.WINNER_COLOR, 0.35 * k); g3.add_color_stop_rgba(1, *cfg.WINNER_COLOR, 0)
        ctx.set_source(g3); ctx.paint()
    # quotes
    for (a0, a1, tr) in voice_lines:
        if "final" in tr: continue
        if a0 <= tt < a1 + 0.6:
            x, y = POS[TRAITS.index(tr)]
            if CHALLENGE == "plank": x, y = VW / 2, y - 95
            al = min(1, (tt - a0) / 0.15, (a1 + 0.6 - tt) / 0.3)
            q = f'"{tr["quote"]}"'
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(28)
            tw = ctx.text_extents(q)[4]; bx = min(max(x - tw / 2 - 16, 12), VW - tw - 44)
            rrect(bx, y - 80, tw + 32, 54, 12); col((0.05, 0.05, 0.08), 0.92 * al); ctx.fill_preserve(); col(tr["color"], al); ctx.set_line_width(3); ctx.stroke()
            txt(q, bx + 16, y - 53, 28, (1, 1, 1), al, anchor="l")
    ctx.restore()
    # HUD
    sim = min(tt, REVEAL_T) * SIM_SPEED
    rrect(W / 2 - 280, 70, 560, 170, 22); col((0.06, 0.06, 0.1), 0.9); ctx.fill_preserve(); col((0.7, 0.75, 0.85), 0.6); ctx.set_line_width(3); ctx.stroke()
    txt(f"{int(sim // 60)}:{int(sim % 60):02d}.{int(sim * 10 % 10)}", W / 2, 140, 82, (1, 1, 1))
    txt(f"{len(alive)} {cfg.HUD_LABEL}", W / 2, 208, 38, (0.8, 0.85, 0.95))
    txt(cfg.TITLE, W / 2, 330, 60, (1, 1, 1), glow=(0.6, 0.7, 1))
    # final lines
    for (a0, a1, tr) in voice_lines:
        if "final" in tr and a0 <= tt:
            i_ = [v for v in voice_lines if "final" in v[2]].index((a0, a1, tr))
            al = min(1, (tt - a0) / 0.25)
            yy = 430 + i_ * 70; x_ = 70
            words = tr["final"].split(); size = 46
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
            tw = ctx.text_extents(tr["final"].replace("*", ""))[4]; x_ = W / 2 - tw / 2
            for w_ in words:
                ww = w_.replace("*", ""); hl = w_.startswith("*")
                x_ += txt(ww + " ", x_, yy, size, cfg.WINNER_COLOR if hl else (1, 1, 1), al, anchor="l", glow=cfg.WINNER_COLOR if hl else None)
    if tt > END_T:
        a = ease((tt - END_T) / 0.5)
        ctx.set_source_rgba(0, 0, 0, 0.75 * a); ctx.paint()
        txt(cfg.END_QUESTION, W / 2, 860, 60, (1, 1, 1), a, glow=(0.6, 0.7, 1))
        rrect(W / 2 - 300, 960, 600, 110, 55); col(cfg.WINNER_COLOR, a); ctx.fill()
        txt("FOLLOW FOR MORE", W / 2, 1015, 48, (0.05, 0.05, 0.08), a)
    if ff: ff.stdin.write(surf.get_data())
    else: surf.write_to_png(f"{cfg.OUT}.{tt:.1f}.png")
if ff: ff.stdin.close(); ff.wait()
print("done", cfg.OUT)
