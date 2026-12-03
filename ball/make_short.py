"""
"Can the ball escape?" — YouTube Shorts generator.
Renders a 1080x1920 60fps MP4 with synthesized sound.

Usage:  python3 make_short.py [seed] [rings]
"""
import math, os, random, subprocess, sys, wave
import numpy as np
import cairo

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7
N_RINGS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
GROW = 0.45 if "--grow" in sys.argv else 0.0   # ball radius growth per bounce
SONG = "--song" in sys.argv      # each bounce plays the next slice of an original song; silence in between
OUT = f"ball_{'grow' if GROW else 'escape'}{'_song' if SONG else ''}_seed{SEED}_{N_RINGS}.mp4"

W, H, FPS = 1080, 1920, 60
SUB = 10                      # physics substeps per frame
CX, CY = W / 2, H / 2 + 40    # arena center
R0, DR, LW = 150, 31, 10      # first ring radius, spacing, line width
BALL_R = 17
GRAVITY = 1700.0
GAP = math.radians(46)        # gap size in each ring
TAIL = 2.6                    # seconds after the final escape
SR = 44100

rng = random.Random(SEED)

def hsv(h, s=0.85, v=1.0):
    i = int(h * 6) % 6; f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]

rings = []
for i in range(N_RINGS):
    rings.append(dict(
        r=R0 + i * DR,
        omega=(0.85 + 0.11 * i) * (1 if i % 2 == 0 else -1),
        phase=rng.uniform(0, 2 * math.pi),
        color=hsv(i / N_RINGS * 0.85),
        broken_at=None,
    ))

def ring_angle(rg, t):
    return rg["phase"] + rg["omega"] * t

def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi

# ------------------------------------------------------------------ physics
x, y = 0.0, -40.0
vx, vy = rng.choice([-1, 1]) * 380.0, -150.0
cur = 0              # index of the ring currently containing the ball
escaping = False
events = []          # (time, kind, data)
frames = []          # per-frame state
dt = 1.0 / FPS / SUB
t = 0.0
end_time = None
MAX_T = 90.0

while True:
    for _ in range(SUB):
        vy += GRAVITY * dt
        x += vx * dt; y += vy * dt
        t += dt
        if cur >= N_RINGS:
            continue
        rg = rings[cur]
        d = math.hypot(x, y)
        inner = rg["r"] - LW / 2
        if escaping:
            if d - BALL_R > rg["r"] + LW / 2:
                rg["broken_at"] = t
                events.append((t, "break", cur))
                cur += 1; escaping = False
                if cur >= N_RINGS:
                    end_time = t
            continue
        if d + BALL_R >= inner:
            phi = math.atan2(y, x)
            rel = wrap(phi - ring_angle(rg, t))
            margin = math.asin(min(1, BALL_R / inner))
            if abs(rel) < GAP / 2 - margin * 0.6:
                escaping = True
                continue
            nx, ny = x / d, y / d
            vn = vx * nx + vy * ny
            if vn > 0:
                vx -= 2 * vn * nx; vy -= 2 * vn * ny
                # tiny nudge so the motion never settles into a loop
                a = rng.uniform(-0.07, 0.07)
                ca, sa = math.cos(a), math.sin(a)
                vx, vy = vx * ca - vy * sa, vx * sa + vy * ca
                sp = math.hypot(vx, vy)
                target = min(max(sp, 900), 1500)
                vx *= target / sp; vy *= target / sp
                events.append((t, "bounce", cur))
                BALL_R += GROW
            pen = d + BALL_R - inner
            x -= nx * pen; y -= ny * pen
    frames.append(dict(t=t, x=x, y=y, cur=cur, r=BALL_R))
    if end_time is not None and t > end_time + TAIL:
        break
    if t > MAX_T:
        break

DUR = frames[-1]["t"]
n_bounce = sum(1 for e in events if e[1] == "bounce")
print(f"seed={SEED} duration={DUR:.1f}s bounces={n_bounce} escaped={end_time is not None}")
if "--dry" in sys.argv:
    sys.exit(0)

# ------------------------------------------------------------------ audio
n = int((DUR + 0.5) * SR)
audio = np.zeros(n)
scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]  # major pentatonic

def tone(freq, length, decay, vol, harm=(1, 0.5, 0.25)):
    tt = np.arange(int(length * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * freq * (k + 1) * tt) for k, a in enumerate(harm))
    env = np.exp(-tt / decay) * np.minimum(1, tt / 0.004)
    return s * env * vol

def add(sig, at):
    i = int(at * SR); j = min(n, i + len(sig))
    if i < n:
        audio[i:j] += sig[: j - i]

pattern = [0, 2, 4, 2, 5, 4, 2, 1, 0, 2, 4, 6, 5, 4, 3, 2]
bi = 0
if SONG:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from song import make_song
    song = make_song(SR, 32); sp = 0
    bounce_ts = [e[0] for e in events if e[1] == "bounce"]
    for i_, bt in enumerate(bounce_ts):
        gap = (bounce_ts[i_ + 1] - bt) if i_ + 1 < len(bounce_ts) else 0.4
        L = int(max(0.12, min(0.3, gap * 0.6)) * SR)      # sound on the hit, clear silence before the next one
        seg = song[sp:sp + L].copy(); sp += L
        fi_, fo_ = int(0.004 * SR), int(min(0.06, len(seg) / SR / 3) * SR)
        seg[:fi_] *= np.linspace(0, 1, fi_); seg[-fo_:] *= np.linspace(1, 0, fo_)
        add(seg * 1.15, bt)
    if end_time:                                   # the ball is free: the song plays on
        L = int(3.2 * SR); seg = song[sp:sp + L].copy(); seg[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
        add(seg * 1.15, end_time)
for (et, kind, ri) in ([] if SONG else events):
    if kind == "bounce":
        semis = scale[pattern[bi % len(pattern)] + min(ri // 3, 3)]
        add(tone(440 * 2 ** ((semis - 9) / 12), 0.5, 0.12, 0.22), et)
        bi += 1
    else:
        base = 523.25 * 2 ** (ri / 12)
        for k, m in enumerate([1, 1.25, 1.5, 2]):
            add(tone(base * m, 0.8, 0.25, 0.12, (1, 0.3)), et + k * 0.045)
        nl = int(0.18 * SR)
        add(np.random.default_rng(ri).normal(0, 1, nl) * np.exp(-np.arange(nl) / SR / 0.04) * 0.10, et)
if end_time and not SONG:
    for k, semi in enumerate([0, 4, 7, 12, 16]):
        add(tone(261.63 * 2 ** (semi / 12), 2.2, 0.8, 0.13, (1, 0.4, 0.2)), end_time + 0.12 + k * 0.07)

audio = np.tanh(audio * 1.3) * 0.85
with wave.open("audio.wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((audio * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ render
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
bg = cairo.LinearGradient(0, 0, 0, H)
bg.add_color_stop_rgb(0, 0.04, 0.03, 0.10)
bg.add_color_stop_rgb(1, 0.09, 0.02, 0.14)

def text(s, cxp, cyp, size, rgb=(1, 1, 1), stroke=8, alpha=1.0):
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    ctx.move_to(cxp - tw / 2 - xb, cyp - th / 2 - yb)
    ctx.text_path(s)
    ctx.set_source_rgba(0, 0, 0, alpha); ctx.set_line_width(stroke)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*rgb, alpha); ctx.fill()

particles = []
prng = random.Random(SEED + 1)
trail = []
break_events = [(e[0], e[2]) for e in events if e[1] == "break"]
bounce_times = [e[0] for e in events if e[1] == "bounce"]
bptr = 0; brk_ptr = 0
shake = 0.0; flash = 0.0; flash_col = (1, 1, 1); pulse = 0.0

ff = subprocess.Popen([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", "audio.wav",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT,
], stdin=subprocess.PIPE)

for fi, fr in enumerate(frames):
    t = fr["t"]
    while brk_ptr < len(break_events) and break_events[brk_ptr][0] <= t:
        ri = break_events[brk_ptr][1]; rg = rings[ri]
        for _ in range(90):
            a = prng.uniform(0, 2 * math.pi)
            sp = prng.uniform(150, 650)
            particles.append([CX + math.cos(a) * rg["r"], CY + math.sin(a) * rg["r"],
                              math.cos(a) * sp, math.sin(a) * sp, 1.0, rg["color"], prng.uniform(3, 7)])
        shake = 14; flash = 0.35; flash_col = rg["color"]
        brk_ptr += 1
    while bptr < len(bounce_times) and bounce_times[bptr] <= t:
        pulse = 1.0; bptr += 1

    ox = prng.uniform(-shake, shake); oy = prng.uniform(-shake, shake)
    shake *= 0.85; pulse *= 0.82

    ctx.set_source(bg); ctx.paint()
    if flash > 0.01:
        ctx.set_source_rgba(*flash_col, flash * 0.35); ctx.paint(); flash *= 0.88

    ctx.save(); ctx.translate(ox, oy)
    # rings
    for ri, rg in enumerate(rings):
        if rg["broken_at"] is not None and rg["broken_at"] <= t:
            continue
        ang = ring_angle(rg, t)
        glow = 1.0 + (pulse * 0.6 if ri == fr["cur"] else 0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*rg["color"], 0.18)
        ctx.set_line_width(LW * 2.6 * glow)
        ctx.arc(CX, CY, rg["r"], ang + GAP / 2, ang - GAP / 2 + 2 * math.pi); ctx.stroke()
        ctx.set_source_rgb(*rg["color"])
        ctx.set_line_width(LW)
        ctx.arc(CX, CY, rg["r"], ang + GAP / 2, ang - GAP / 2 + 2 * math.pi); ctx.stroke()

    # particles
    for p in particles:
        p[0] += p[2] / FPS; p[1] += p[3] / FPS; p[3] += 900 / FPS; p[4] -= 1.1 / FPS
        if p[4] > 0:
            ctx.set_source_rgba(*p[5], max(0, p[4]))
            ctx.arc(p[0], p[1], p[6] * p[4], 0, 2 * math.pi); ctx.fill()
    particles = [p for p in particles if p[4] > 0]

    # ball + trail
    bx, by = CX + fr["x"], CY + fr["y"]
    trail.append((bx, by)); trail = trail[-14:]
    bcol = hsv((t * 0.12) % 1, 0.55, 1.0)
    for k, (tx, ty) in enumerate(trail[:-1]):
        a = (k + 1) / len(trail)
        ctx.set_source_rgba(*bcol, a * 0.35)
        ctx.arc(tx, ty, fr["r"] * (0.4 + 0.6 * a), 0, 2 * math.pi); ctx.fill()
    g = cairo.RadialGradient(bx, by, 0, bx, by, fr["r"] * 3)
    g.add_color_stop_rgba(0, *bcol, 0.5); g.add_color_stop_rgba(1, *bcol, 0)
    ctx.set_source(g); ctx.arc(bx, by, fr["r"] * 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(bx, by, fr["r"], 0, 2 * math.pi); ctx.fill()
    ctx.restore()

    # UI text
    left = N_RINGS - brk_ptr
    if end_time is None or t < end_time:
        if GROW:
            text("EVERY BOUNCE IT", W / 2, 215, 80)
            text("GETS BIGGER!", W / 2, 320, 104, (1, 0.85, 0.2), 10)
            text("CAN IT ESCAPE?", W / 2, 420, 64, (1, 1, 1), 7)
        else:
            text("CAN THE BALL", W / 2, 230, 96)
            text("ESCAPE?", W / 2, 345, 120, (1, 0.85, 0.2), 10)
        text(f"RINGS LEFT: {left}", W / 2, H - 330, 72)
        bounces_so_far = bptr
        text(f"bounces: {bounces_so_far}", W / 2, H - 245, 44, (0.75, 0.75, 0.85), 5)
    else:
        k = min(1, (t - end_time) / 0.25)
        s = 1 + 0.25 * math.sin(min(1, k) * math.pi)
        text("IT ESCAPED!", W / 2, 300, 120 * s, (0.3, 1, 0.5), 10)
        text(f"in {end_time:.1f} seconds", W / 2, 420, 60)
        text("Subscribe for harder levels", W / 2, H - 300, 56, (1, 0.85, 0.2), 6)

    ff.stdin.write(surf.get_data())
    if fi % 300 == 0:
        print(f"  frame {fi}/{len(frames)}", flush=True)

ff.stdin.close(); ff.wait()
print("done:", OUT)
