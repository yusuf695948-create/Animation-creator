# Realistic-proportion 2D creatures + effects. This file is exec'd inside cartoon.py (it uses its globals:
# ctx, W, H, GROUND, CAST, char_x, emo_at, speaking, line, circle, ellipse, col ...).
#   kind="lanky"   — tall, thin pale humanoid with very long arms (SCP-096 style), skeleton + IK animation
#   kind="reptile" — huge heavy reptile (SCP-682 style), 4-leg IK walk, bite/claw attacks, look armor=True
# Emotions (both): normal, cover (lanky), roar, angry/mean/guard, punch, swing, kick (lanky leap), hit, ko, rise.
# draw_real_impact(): shockwave + streaks + sparks instead of comic "POW!" stars (episode IMPACT_STYLE = "real").

EDGE = (0.07, 0.06, 0.06)

def _lp(a, b, k):
    if isinstance(a, tuple): return tuple(_lp(p, q, k) for p, q in zip(a, b))
    return a + (b - a) * k

def _ez(k):
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)

def _mix(p, q, k):
    return {key: _lp(p[key], q.get(key, p[key]), k) for key in p}

def _keys(keys, t):
    if t <= keys[0][0]: return dict(keys[0][1])
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t <= t1: return _mix(p0, p1, _ez((t - t0) / max(1e-6, t1 - t0)))
    return dict(keys[-1][1])

def _ik(a, b, l1, l2, bend):
    """Two-bone IK: returns (joint, clamped end)."""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy)
    d = max(1e-3, min(d, l1 + l2 - 1e-3)); ang = math.atan2(dy, dx)
    ca = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    a1 = ang + bend * math.acos(ca)
    return (a[0] + math.cos(a1) * l1, a[1] + math.sin(a1) * l1), (a[0] + math.cos(ang) * d, a[1] + math.sin(ang) * d)

def _segs(pts, ws, c, a=1.0, dx=0.0, dy=0.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in range(len(pts) - 1):
        ctx.new_path(); ctx.move_to(pts[i][0] + dx, pts[i][1] + dy); ctx.line_to(pts[i + 1][0] + dx, pts[i + 1][1] + dy)
        col(c, a); ctx.set_line_width(max(0.5, (ws[i] + ws[i + 1]) / 2)); ctx.stroke()

def _sub(pts, ws, n=5):
    P, Q = [], []
    for i in range(len(pts) - 1):
        for k in range(n):
            P.append(_lp(pts[i], pts[i + 1], k / n)); Q.append(_lp(ws[i], ws[i + 1], k / n))
    P.append(pts[-1]); Q.append(ws[-1]); return P, Q

def rlimb(pts, ws, c, lw=3.0, edge=None):
    """Shaded tapered limb: outline, base colour, core shadow and highlight (light from the upper left)."""
    P, Q = _sub(pts, ws)
    _segs(P, [w + 2 * lw for w in Q], edge or EDGE)
    _segs(P, Q, c)
    w0 = sum(Q) / len(Q)
    _segs(P, [w * 0.42 for w in Q], tuple(v * 0.68 for v in c), 0.55, w0 * 0.2, w0 * 0.16)
    _segs(P, [w * 0.22 for w in Q], tuple(min(1, v * 1.15 + 0.05) for v in c), 0.55, -w0 * 0.2, -w0 * 0.18)

def smooth_path(pts, closed=True):
    """Catmull-Rom spline through pts, as cairo beziers."""
    n = len(pts); ctx.new_path(); ctx.move_to(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = pts[(i - 1) % n] if (closed or i > 0) else pts[0], pts[i], pts[(i + 1) % n], pts[(i + 2) % n] if (closed or i + 2 < n) else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if closed: ctx.close_path()

def soft_shadow(x, y, rx, ry, a=0.45):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def grad_fill(c_top, c_bot, y0, y1, edge=True, lw=3.0):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *c_top); g.add_color_stop_rgb(1, *c_bot)
    ctx.set_source(g); ctx.fill_preserve() if edge else ctx.fill()
    if edge: col(EDGE); ctx.set_line_width(lw); ctx.stroke()

def _prev_blend(who, tt, emo, since, fn, blend=0.16):
    """Pose of the current emotion, blended from the previous emotion's pose for the first `blend` seconds."""
    cur = fn(who, emo, tt - since, tt)
    if since > 0 and tt - since < blend:
        pe, ps = emo_at(who, since - 1e-4)
        prev = fn(who, pe, since - ps, since)
        cur = _mix(prev, cur, _ez((tt - since) / blend))
    return cur

def face_of(who, tt, default):
    f = default
    for (a_, v_) in faces.get(who, []):
        if tt >= a_: f = v_
    return f

def _jit(tt, seed, amt):
    return (math.sin(tt * 61 + seed) + math.sin(tt * 37 + seed * 2)) * 0.5 * amt

# ===================================================================== LANKY (SCP-096 style)
L_TH, L_SH, L_SP, L_NK, L_UA, L_FA = 172, 172, 205, 52, 178, 172
L_STAND = dict(hip=(0, -330), lean=0.26, nk=0.5, hn=(28, -178), hf=(-12, -188), fn=(26, 0), ff=(-32, 0),
               jaw=0.0, cover=0.0, trem=0.0, rot=0.0, lift=0.0)
L_COVER = dict(L_STAND, hip=(0, -318), lean=0.42, nk=0.62, cover=1.0, trem=0.22)
L_SCREAM = dict(L_STAND, hip=(0, -338), lean=-0.22, nk=-0.6, hn=(175, -650), hf=(-150, -610), jaw=1.0, trem=1.0, fn=(44, 0), ff=(-48, 0))
L_CROUCH = dict(L_STAND, hip=(10, -272), lean=0.64, nk=-0.1, hn=(235, -335), hf=(150, -300), fn=(78, 0), ff=(-74, 0), jaw=0.55, trem=0.35)
L_KO = dict(L_STAND, hip=(0, -330), lean=0.05, nk=-0.2, hn=(-70, -470), hf=(90, -420), fn=(40, 0), ff=(-20, 0), jaw=0.35, rot=1.47)
L_SIT = dict(L_STAND, hip=(0, -62), lean=-0.42, nk=0.75, hn=(120, -14), hf=(-70, -12), fn=(330, 0), ff=(290, 0), jaw=0.3, trem=0.0)   # knocked out, slumped on the floor

def l_pose(who, emo, t, tt):
    if emo == "cover":
        p = dict(L_COVER); p["trem"] = 0.15 + 0.25 * (math.sin(tt * 5) > 0.3)
    elif emo == "roar":
        p = _keys([(0, L_CROUCH), (0.18, L_SCREAM)], t)
    elif emo in ("angry", "mean", "guard", "determined", "reach"):
        p = dict(L_CROUCH)
    elif emo == "punch":     # near-arm claw swipe
        p = _keys([(0, L_CROUCH),
                   (0.10, dict(L_CROUCH, hip=(-25, -288), lean=0.3, hn=(-130, -610), hf=(120, -300), jaw=0.85)),
                   (0.19, dict(L_CROUCH, hip=(75, -262), lean=0.88, hn=(370, -250), hf=(40, -255), fn=(125, 0), ff=(-60, 0), jaw=1.0)),
                   (0.46, L_CROUCH)], t)
    elif emo == "swing":     # far-arm overhead slam
        p = _keys([(0, L_CROUCH),
                   (0.12, dict(L_CROUCH, hip=(-10, -305), lean=0.08, nk=-0.35, hf=(-70, -710), hn=(60, -560), jaw=1.0)),
                   (0.23, dict(L_CROUCH, hip=(65, -248), lean=0.95, hf=(340, -140), hn=(210, -200), fn=(115, 0), jaw=1.0)),
                   (0.52, L_CROUCH)], t)
    elif emo == "kick":      # leap attack (pair it with a MOVE forward)
        p = _keys([(0, L_CROUCH),
                   (0.12, dict(L_CROUCH, hip=(0, -228), lean=0.75)),
                   (0.32, dict(L_CROUCH, hip=(40, -560), lean=0.45, nk=-0.3, hn=(260, -720), hf=(210, -690), fn=(60, -270), ff=(-10, -240), jaw=1.0)),
                   (0.5, dict(L_CROUCH, hip=(90, -255), lean=1.0, hn=(440, -110), hf=(390, -95), fn=(170, 0), ff=(40, 0), jaw=1.0)),
                   (0.85, L_CROUCH)], t)
    elif emo == "hit":
        p = _keys([(0, L_CROUCH),
                   (0.07, dict(L_CROUCH, hip=(-75, -302), lean=-0.45, nk=-0.75, hn=(-150, -520), hf=(-205, -470), jaw=0.6, trem=0.2)),
                   (0.42, dict(L_CROUCH, hip=(-20, -290), lean=0.3, nk=0.1, hn=(125, -300), hf=(60, -282), jaw=0.5))], t)
    elif emo == "ko":
        p = _keys([(0, dict(L_CROUCH, hip=(-60, -300), lean=-0.4, nk=-0.7, hn=(-150, -520), hf=(-205, -470), jaw=0.6)),
                   (0.22, dict(L_SIT, hip=(-30, -210), lean=-0.5, nk=-0.3, hn=(-120, -300), hf=(-180, -260), fn=(200, 0), ff=(150, 0))),
                   (0.42, L_SIT), (0.52, dict(L_SIT, hip=(0, -84), nk=0.5)), (0.66, L_SIT)], t)
    elif emo == "rise":
        p = _keys([(0, L_SIT), (0.35, dict(L_CROUCH, hip=(0, -200), lean=0.8, hn=(160, -60), hf=(110, -40), fn=(80, 0), ff=(-40, 0))), (0.8, L_CROUCH)], t)
    elif emo == "emerge":    # rises out of a puddle in the floor (SCP-106 style)
        p = _keys([(0, dict(L_STAND, lift=-760.0, nk=0.1)), (1.4, dict(L_STAND, lift=0.0, nk=0.3)), (1.7, L_STAND)], t)
    elif emo == "sink":      # melts back down into the floor
        p = _keys([(0, L_STAND), (0.25, dict(L_STAND, hip=(0, -300))), (1.3, dict(L_STAND, lift=-780.0, nk=0.9))], t)
    elif emo == "dragged":   # pulled down into the floor, thrashing and screaming
        p = _keys([(0, dict(L_SCREAM, trem=1.0)), (0.4, dict(L_SCREAM, hip=(0, -310), trem=1.0)), (2.0, dict(L_SCREAM, lift=-860.0, trem=1.0))], t)
        p["hn"] = (p["hn"][0] + math.sin(tt * 9) * 60, p["hn"][1] + math.cos(tt * 8) * 40); p["hf"] = (p["hf"][0] + math.sin(tt * 8 + 2) * 60, p["hf"][1])
    elif emo == "puddle":    # hidden under the floor, only the black puddle spreads
        p = dict(L_STAND, lift=-950.0)
    elif emo == "grab":      # reaches for a victim, fingers twitching
        p = dict(L_CROUCH, lean=0.78, nk=-0.05, hn=(365 + math.sin(tt * 9) * 14, -235 + math.cos(tt * 8) * 12), hf=(330 + math.sin(tt * 8 + 1) * 14, -205), jaw=0.9, trem=0.3)
    elif emo == "lunge":     # dashes forward claws first (pair it with a dash MOVE)
        p = _keys([(0, L_CROUCH), (0.12, dict(L_CROUCH, hip=(60, -270), lean=0.9, hn=(420, -330), hf=(390, -300), fn=(130, 0), ff=(-90, 0), jaw=1.0)), (0.55, L_CROUCH)], t)
    elif emo == "melt":      # burns and melts into the floor, screaming
        p = _keys([(0, dict(L_SCREAM, trem=1.0)), (0.5, dict(L_SCREAM, hip=(0, -300), trem=1.0)), (2.0, dict(L_SCREAM, lift=-820.0, trem=1.0))], t)
    else:
        p = dict(L_STAND)
    if emo in ("normal", "cover"):
        p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 2.1) * 3); p["lean"] += math.sin(tt * 1.3) * 0.03
    return p

def l_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    gd = CAST[who]["kind"] in ("guardian", "knight", "horseman")
    kd_ = CAST[who]["kind"]
    p = _prev_blend(who, tt, emo, since, g_pose if gd else s_pose if kd_ == "silbon" else d_pose if kd_ == "doctor" else m_pose if kd_ == "mimic" else l_pose)
    if walking and kd_ == "mimic":   # four-legged crawl, head low
        ph = tt * 9
        p = dict(p, hip=(-60, -238 - abs(math.sin(ph)) * 10), lean=1.2, nk=0.25, rot=0.0, cover=0.0, trem=0.0,
                 hn=(215 + math.cos(ph) * 70, -max(0, math.sin(ph)) * 55), hf=(185 + math.cos(ph + math.pi) * 70, -max(0, math.sin(ph + math.pi)) * 55),
                 fn=(-115 + math.cos(ph + math.pi) * 60, -max(0, math.sin(ph + math.pi)) * 40), ff=(-145 + math.cos(ph) * 60, -max(0, math.sin(ph)) * 40))
    elif walking and kd_ == "doctor":   # calm, unhurried walk, hands clasped
        ph = tt * 5.5
        p = dict(p, hip=(0, -322 - abs(math.sin(ph)) * 6), lean=0.06, rot=0.0, trem=0.0,
                 fn=(18 + math.cos(ph) * 70, -max(0, math.sin(ph)) * 30), ff=(-18 + math.cos(ph + math.pi) * 70, -max(0, math.sin(ph + math.pi)) * 30))
    elif walking and gd:   # steady stride, sword held
        ph = tt * 7
        p = dict(p, hip=(0, -335 - abs(math.sin(ph)) * 10), lean=0.12,
                 fn=(20 + math.cos(ph) * 90, -max(0, math.sin(ph)) * 50), ff=(20 + math.cos(ph + math.pi) * 90, -max(0, math.sin(ph + math.pi)) * 50))
    elif walking:   # sprint cycle, arms trailing behind, mouth open
        ph = tt * 13
        p = dict(p, hip=(15, -305 - abs(math.sin(ph)) * 22), lean=0.62, nk=-0.15, jaw=max(p["jaw"], 0.8), trem=0.25, rot=0.0, cover=0.0,
                 fn=(15 + math.cos(ph) * 120, -max(0, math.sin(ph)) * 85), ff=(15 + math.cos(ph + math.pi) * 120, -max(0, math.sin(ph + math.pi)) * 85),
                 hn=(-150 + math.cos(ph + math.pi) * 70, -300), hf=(-180 + math.cos(ph) * 70, -340))
    if CAST[who]["kind"] == "meta":   # SCP-CN-2510 stands perfectly upright and still
        p = dict(p, hip=(0, -334 + math.sin(tt * 1.2) * 3), lean=0.02, nk=0.0, hn=(40, -150), hf=(-30, -155), fn=(22, 0), ff=(-26, 0), trem=0.0, rot=0.0)
    hip = p["hip"]; le = p["lean"]
    neck = (hip[0] + math.sin(le) * L_SP, hip[1] - math.cos(le) * L_SP)
    sh = (hip[0] + math.sin(le) * (L_SP - 28), hip[1] - math.cos(le) * (L_SP - 28))
    ha = le + p["nk"]
    head = (neck[0] + math.sin(ha) * (L_NK + 38), neck[1] - math.cos(ha) * (L_NK + 38))
    hn, hf = p["hn"], p["hf"]
    if p["cover"] > 0:
        hn = _lp(hn, (head[0] + 20, head[1] + 8), p["cover"]); hf = _lp(hf, (head[0] + 8, head[1] + 16), p["cover"])
    shf = (sh[0] - 10, sh[1] - 4)
    ab_ = -1 if kd_ == "mimic" else 1          # four-legged: front elbows bend backwards
    en, hn = _ik(sh, hn, L_UA, L_FA, ab_); ef, hf = _ik(shf, hf, L_UA, L_FA, ab_)
    kn, fn = _ik(hip, p["fn"], L_TH, L_SH, -1); kf, ff = _ik((hip[0] - 6, hip[1]), p["ff"], L_TH, L_SH, -1)
    f = walking or face_of(who, tt, CAST[who].get("facing", 1)); sc = CAST[who]["look"].get("scale", 1.0)
    tr = p["trem"] * 5
    return dict(x=x + _jit(tt, 1, tr), f=f, sc=sc, rot=p["rot"], jaw=p["jaw"], cover=p["cover"], ha=ha, emo=emo, since=since,
                hip=hip, neck=neck, sh=sh, shf=shf, head=head, en=en, hn=hn, ef=ef, hf=hf, kn=kn, fn=fn, kf=kf, ff=ff,
                dy=_jit(tt, 2, tr * 0.6), lift=p.get("lift", 0.0), sa=p.get("sa", 0.0), wing=p.get("wing", 0.0), glow=p.get("glow", 1.0))

def l_world(r, p):
    c, s = math.cos(-r["rot"]), math.sin(-r["rot"])
    x, y = p[0] * c - p[1] * s + 330 * math.sin(r["rot"]), p[0] * s + p[1] * c - r["lift"]
    return (r["x"] + r["f"] * r["sc"] * x, GROUND + r["dy"] + r["sc"] * y)

def _hand(el, h, c, scale=1.0):
    ang = math.atan2(h[1] - el[1], h[0] - el[0])
    for k_ in (-0.5, -0.17, 0.15, 0.45):
        a_ = ang + k_; L_ = (66 if abs(k_) < 0.3 else 52) * scale
        mid = (h[0] + math.cos(a_) * L_ * 0.5, h[1] + math.sin(a_) * L_ * 0.5)
        tip = (h[0] + math.cos(a_ + k_ * 0.5 + 0.25) * L_, h[1] + math.sin(a_ + k_ * 0.5 + 0.25) * L_)
        rlimb([h, mid, tip], [6.5 * scale, 4.5 * scale, 2.5 * scale], c, 1.6)
    ctx.save(); ctx.translate(*h); ctx.rotate(ang); ctx.new_path(); ctx.save(); ctx.scale(17 * scale, 9 * scale); ctx.arc(0.3, 0, 1, 0, 2 * math.pi); ctx.restore()
    col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.8); ctx.stroke(); ctx.restore()

def _knob(p, r, c):
    ctx.new_path(); ctx.arc(p[0], p[1], r, 0, 2 * math.pi)
    g = cairo.RadialGradient(p[0] - r * 0.3, p[1] - r * 0.3, 0, p[0], p[1], r); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.08) for v in c)); g.add_color_stop_rgb(1, *tuple(v * 0.75 for v in c))
    ctx.set_source(g); ctx.fill()

def _leg(hip, k, ft, c):
    ank = (ft[0] - 6, ft[1] - 20)
    rlimb([hip, k, ank], [30, 17, 10], c, 2.2); _knob(k, 11, c)
    ctx.new_path(); ctx.move_to(ank[0] - 10, ank[1] - 4); ctx.curve_to(ank[0] + 10, ank[1] - 2, ft[0] + 50, ft[1] - 10, ft[0] + 62, ft[1] + 1)
    ctx.line_to(ft[0] - 16, ft[1] + 2); ctx.curve_to(ft[0] - 18, ft[1] - 8, ank[0] - 14, ank[1] + 6, ank[0] - 10, ank[1] - 4); ctx.close_path()
    col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()

def _arm(sh, el, h, c):
    rlimb([sh, el, h], [20, 12, 8], c, 2.2); _knob(el, 8.5, c); _hand(el, h, c)

def goo_puddle(x, sc, k, tt):
    """Black corrosive puddle on the floor (SCP-106). k = size 0..1."""
    if k <= 0.01: return
    rx, ry = (90 + 130 * k) * sc, (16 + 18 * k) * sc
    ctx.save(); ctx.translate(x, GROUND + 6); ctx.scale(rx * 1.25, ry * 1.4)
    g = cairo.RadialGradient(0, 0, 0.6, 0, 0, 1); g.add_color_stop_rgba(0, 0.25, 0.17, 0.08, 0.55); g.add_color_stop_rgba(1, 0.25, 0.17, 0.08, 0)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(x, GROUND + 6); ctx.scale(rx, ry)
    ctx.new_path()
    for i in range(24):
        a_ = i / 24 * 2 * math.pi; r_ = 1 + 0.08 * math.sin(a_ * 5 + tt * 1.5) + 0.05 * math.sin(a_ * 9)
        (ctx.move_to if i == 0 else ctx.line_to)(math.cos(a_) * r_, math.sin(a_) * r_)
    ctx.close_path(); col((0.03, 0.02, 0.02)); ctx.fill()
    ctx.new_path(); ctx.save(); ctx.translate(-0.25, -0.35); ctx.scale(0.45, 0.18); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0.6, 0.55, 0.5), 0.18); ctx.fill()
    ctx.restore()

def lanky(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    old = lk.get("style") == "old"
    SK = lk.get("skin", (0.2, 0.16, 0.12) if old else (0.86, 0.85, 0.82)); SF = tuple(v * 0.74 for v in SK)
    if old:
        k_ = 1.0 if r["lift"] < -1 else 0.55
        if r["emo"] in ("emerge", "sink") or r["lift"] < -1: k_ = 1.0
        if r["emo"] == "puddle": k_ = _ez(min(1.0, (tt - r["since"]) / 1.0))
        if r["emo"] == "melt": k_ = max(0.0, 1.0 - max(0.0, tt - r["since"] - 2.0) / 0.8)
        goo_puddle(r["x"] + r["f"] * 20 * r["sc"], r["sc"], k_, tt)
    elif r["emo"] == "dragged": goo_puddle(r["x"], r["sc"] * 1.2, min(1.0, (tt - r["since"]) / 0.4), tt)   # 106's rot opens under it
    sx_ = r["sc"] * (1.0 + 2.3 * math.sin(min(1.0, r["rot"] / 1.47) * math.pi / 2))
    if r["lift"] > -300: soft_shadow(r["x"], GROUND + 4, 95 * sx_, 20 * r["sc"])
    if r["lift"] < -1:
        ctx.save(); ctx.rectangle(-3000, -3000, W + 6000, GROUND + 8 + 3000); ctx.clip()
    # swipe motion trails (world coords)
    if r["emo"] in ("punch", "swing", "kick"):
        for key in (("hn",) if r["emo"] == "punch" else ("hf",) if r["emo"] == "swing" else ("hn", "hf")):
            pts = [l_world(l_rig(who, tt - k * 0.011), l_rig(who, tt - k * 0.011)[key]) for k in range(9)]
            spd = math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
            if spd > 120:
                for k in range(8):
                    line([pts[k], pts[k + 1]], 26 * (1 - k / 8) * r["sc"], (1, 1, 1), 0.45 * (1 - k / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(330 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    # far limbs
    _arm(shf, r["ef"], r["hf"], SF)
    _leg((hip[0] - 6, hip[1]), r["kf"], r["ff"], SF)
    # torso (very thin, ribs showing)
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1]))
    ux, uy = math.cos(le), math.sin(le)          # perpendicular to the spine
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    back = [tp(0.0, -24), tp(0.28, -17), tp(0.55, -22), tp(0.8, -30), tp(0.98, -16)]
    front = [tp(0.98, 14), tp(0.84, 34), tp(0.64, 38), tp(0.47, 17), tp(0.28, 12), tp(0.06, 24)]
    smooth_path(back + front)
    g = cairo.LinearGradient(*tp(0.5, -34), *tp(0.5, 40)); g.add_color_stop_rgb(0, *tuple(v * 0.62 for v in SK)); g.add_color_stop_rgb(0.6, *SK); g.add_color_stop_rgb(1, *tuple(v * 0.86 for v in SK))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for k_ in range(0 if old else 5):                                         # ribs
        a_, b_ = tp(0.58 + k_ * 0.07, 33 - abs(k_ - 1.5) * 3), tp(0.54 + k_ * 0.07, 2)
        ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(*_lp(a_, b_, 0.4), *_lp(a_, b_, 0.7), *b_); col(tuple(v * 0.58 for v in SK), 0.75); ctx.set_line_width(2.4); ctx.stroke()
        line([(a_[0] - ux * 2, a_[1] - uy * 2 - 4), (b_[0], b_[1] - 4)], 1.5, (1, 1, 1), 0.25)
    for k_ in range(6): _knob(tp(0.1 + k_ * 0.15, -21 - 4 * math.sin(k_ / 5 * math.pi)), 4.5, tuple(v * 0.9 for v in SK))   # spine
    line([tp(0.1, 20), tp(0.3, 8)], 2.2, tuple(v * 0.6 for v in SK), 0.6)                                                       # hip bone
    if old:                                                                   # rotting skin: folds, sores, wet sheen
        for k_ in range(6):
            a_ = tp(0.15 + k_ * 0.13, 30 - k_ % 2 * 12); b_ = tp(0.2 + k_ * 0.13, -10 + k_ % 3 * 6)
            ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(*_lp(a_, b_, 0.3), *_lp(a_, b_, 0.6), *b_); col((0.05, 0.03, 0.02), 0.6); ctx.set_line_width(2.5); ctx.stroke()
        for k_, (tt_, ww_) in enumerate(((0.3, 14), (0.62, -8), (0.8, 20))): ellipse(*tp(tt_, ww_), 7, 5, (0.32, 0.22, 0.12), a=0.8)
        line([tp(0.2, -14), tp(0.85, -20)], 5, (0.9, 0.85, 0.75), 0.12)
    # neck + head
    rlimb([tp(0.9, 0), head], [17, 13], SK, 2.2)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    j = r["jaw"]
    if j > 0.02:     # unhinged jaw: mouth opens far below the chin
        ctx.new_path(); ctx.move_to(-4, 22); ctx.line_to(44, 14); ctx.line_to(46, 18 + 96 * j); ctx.curve_to(30, 30 + 110 * j, 6, 30 + 110 * j, -6, 26 + 92 * j); ctx.close_path()
        grad_fill(tuple(v * 0.8 for v in SK), tuple(v * 0.6 for v in SK), 10, 40 + 110 * j)
        ctx.new_path(); ctx.move_to(4, 24); ctx.line_to(40, 19); ctx.line_to(40, 14 + 86 * j); ctx.curve_to(28, 22 + 98 * j, 10, 22 + 98 * j, 3, 18 + 84 * j); ctx.close_path()
        grad_fill((0.08, 0.02, 0.03), (0.35, 0.06, 0.08), 20, 30 + 98 * j, lw=2)
        for k_ in range(5): ctx.new_path(); ctx.move_to(8 + k_ * 7, 22 - k_ * 0.6); ctx.line_to(11 + k_ * 7, 30 - k_ * 0.6); ctx.line_to(14 + k_ * 7, 21 - k_ * 0.6); ctx.close_path(); col((0.92, 0.9, 0.82)); ctx.fill()
    ctx.new_path(); ctx.save(); ctx.scale(36, 50); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(-12, -18, 4, 0, 0, 52); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.08) for v in SK)); g.add_color_stop_rgb(1, *tuple(v * 0.66 for v in SK))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(3); ctx.stroke()
    ellipse(-28, 4, 7, 12, tuple(v * 0.8 for v in SK), EDGE, 2)                                   # ear
    if old:                                                                   # wrinkled, rotting face; dim glinting eyes
        for k_ in range(4): arc_line(4, -30 + k_ * 9, 26, -2.6, -0.6, 2, (0.06, 0.04, 0.03))
        for (ex_, ey_, s_) in ((20, -6, 1.0), (33, -4, 0.75)):
            ellipse(ex_, ey_, 10 * s_, 9 * s_, (0.02, 0.01, 0.01))
            g_ = cairo.RadialGradient(ex_ + 1, ey_, 0, ex_ + 1, ey_, 9 * s_); g_.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.9); g_.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
            ctx.new_path(); ctx.arc(ex_ + 1, ey_, 9 * s_, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill()
            circle(ex_ + 1, ey_, 2.2 * s_, (1, 0.95, 0.8))
        if j <= 0.02:
            ctx.new_path(); ctx.move_to(8, 24); ctx.curve_to(18, 32, 32, 30, 42, 20); col((0.02, 0.01, 0.01)); ctx.set_line_width(4); ctx.stroke()
            for k_ in range(5): line([(12 + k_ * 6, 26 + (k_ % 2)), (13 + k_ * 6, 31)], 2.2, (0.75, 0.68, 0.45), 0.8)
    else:
      for (ex_, ey_, s_) in ((20, -6, 1.0), (33, -4, 0.75)):                                         # pale, pupil-less eyes in dark sockets
        ellipse(ex_, ey_, 9 * s_, 8 * s_, (0.25, 0.22, 0.22), a=0.85)
        ellipse(ex_ + 1, ey_, 5.5 * s_, 4.5 * s_ * (0.35 if r["emo"] == "ko" else 1), (0.96, 0.96, 0.93))
      line([(12, -16), (28, -18)], 2.5, tuple(v * 0.55 for v in SK), 0.8)
      if j <= 0.02: line([(14, 26), (36, 23)], 2.5, (0.3, 0.2, 0.2))
    if not old and r["cover"] < 0.5 and r["emo"] in ("cover", "normal") and int(tt * 1.4) % 2 == 0:            # tears
        k_ = (tt * 1.4) % 1; ellipse(24, 6 + k_ * 34, 3, 5, (0.7, 0.85, 1.0), a=0.8 * (1 - k_))
    ctx.restore()
    # near limbs
    _leg(hip, r["kn"], r["fn"], SK)
    _arm(sh, r["en"], r["hn"], SK)
    if old:                                                                    # dripping black mucus
        for i_, src in enumerate((r["hn"], r["hf"], tp(0.05, 10), (head[0] + 18, head[1] + 40), r["en"])):
            for q_ in range(2):
                k_ = (tt * 0.9 + i_ * 0.37 + q_ * 0.5) % 1
                px_, py_ = src[0] + (i_ % 3 - 1) * 4, src[1] + 6 + k_ * k_ * 110
                ctx.new_path(); ctx.move_to(src[0] - 5, src[1]); ctx.curve_to(src[0] - 5, py_ - 10, px_ - 6, py_ - 4, px_, py_ + 6)
                ctx.curve_to(px_ + 6, py_ - 4, src[0] + 5, py_ - 10, src[0] + 5, src[1]); ctx.close_path()
                col((0.02, 0.015, 0.01), 0.9 * (1 - k_ * 0.6)); ctx.fill()
                circle(px_ - 2, py_, 1.8, (0.7, 0.65, 0.6), a=0.4 * (1 - k_))
    ctx.restore()
    if r["lift"] < -1: ctx.restore()
    if r["emo"] == "melt":                                                     # holy fire eats him
        a_ = max(0.0, 1.0 - max(0.0, tt - r["since"] - 1.7) / 0.6)
        for i_, tq in enumerate((0.15, 0.5, 0.85)):
            c_ = l_world(r, _lp(r["hip"], r["neck"], tq))
            if c_[1] < GROUND + 10: _flames(c_[0], min(c_[1], GROUND - 20), 70 * r["sc"], 150 * r["sc"], tt, a_, i_)
    HITPTS[who] = l_world(r, _lp(r['hip'], r['neck'], 0.7))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 - 170)

# ===================================================================== OLD MAN (SCP-106 style) — own body, not the 096 skeleton
# SCP Wiki: "an elderly humanoid, with a general appearance of advanced decomposition", black corrosive mucus.
# Human height, hunched with a hump, normal-length arms with clawed hands, big bald wrinkled head, wide grin, pinpoint eyes.
O_TH, O_SH, O_SP, O_NK, O_UA, O_FA = 124, 120, 152, 20, 112, 104
O_K = 0.7          # attack poses are the lanky ones scaled down to this body

def o_pose(who, emo, t, tt):
    if emo in ("normal", "stand"):
        p = dict(L_STAND, hip=(0, -234), lean=0.55, nk=-0.3, hn=(92, -118), hf=(52, -132), fn=(30, 0), ff=(-38, 0), jaw=0.0)
    elif emo in ("mean", "angry", "guard", "determined", "reach"):
        p = dict(L_STAND, hip=(8, -214), lean=0.74, nk=-0.6, hn=(185, -215), hf=(135, -250), fn=(58, 0), ff=(-58, 0), jaw=0.2)
    else:
        p = dict(l_pose(who, emo, t, tt))
        for k_ in ("hip", "hn", "hf", "fn", "ff"): p[k_] = (p[k_][0] * O_K, p[k_][1] * O_K)
        p["lean"] += 0.22; p["nk"] -= 0.2; p["lift"] = p.get("lift", 0.0) * 0.8
    if emo in ("normal", "stand", "mean", "angry", "guard", "determined", "reach"):     # twitching claws, wheezing sway
        p["hn"] = (p["hn"][0] + math.sin(tt * 3.1) * 7, p["hn"][1] + math.cos(tt * 2.6) * 6)
        p["hf"] = (p["hf"][0] + math.sin(tt * 2.7 + 1) * 6, p["hf"][1])
        p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 1.7) * 3)
    return p

def o_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    p = _prev_blend(who, tt, emo, since, o_pose)
    if walking:     # slow shamble
        ph = tt * 6
        p = dict(p, hip=(5, -224 - abs(math.sin(ph)) * 8), lean=0.6, nk=-0.35, rot=0.0, cover=0.0,
                 fn=(15 + math.cos(ph) * 60, -max(0, math.sin(ph)) * 30), ff=(15 + math.cos(ph + math.pi) * 60, -max(0, math.sin(ph + math.pi)) * 30),
                 hn=(110 + math.cos(ph + math.pi) * 25, -150), hf=(80 + math.cos(ph) * 25, -165))
    hip = p["hip"]; le = p["lean"]
    neck = (hip[0] + math.sin(le) * O_SP, hip[1] - math.cos(le) * O_SP)
    sh = (hip[0] + math.sin(le) * (O_SP - 22), hip[1] - math.cos(le) * (O_SP - 22))
    ha = le + p["nk"]
    head = (neck[0] + math.sin(ha) * (O_NK + 36), neck[1] - math.cos(ha) * (O_NK + 36))
    shf = (sh[0] - 14, sh[1] - 4)
    en, hn = _ik(sh, p["hn"], O_UA, O_FA, 1); ef, hf = _ik(shf, p["hf"], O_UA, O_FA, 1)
    kn, fn = _ik(hip, p["fn"], O_TH, O_SH, -1); kf, ff = _ik((hip[0] - 8, hip[1]), p["ff"], O_TH, O_SH, -1)
    f = walking or face_of(who, tt, CAST[who].get("facing", 1)); sc = CAST[who]["look"].get("scale", 1.0)
    tr = p["trem"] * 5
    return dict(x=x + _jit(tt, 1, tr), f=f, sc=sc, rot=p["rot"], jaw=p["jaw"], cover=0.0, ha=ha, emo=emo, since=since,
                hip=hip, neck=neck, sh=sh, shf=shf, head=head, en=en, hn=hn, ef=ef, hf=hf, kn=kn, fn=fn, kf=kf, ff=ff,
                dy=_jit(tt, 2, tr * 0.6), lift=p.get("lift", 0.0))

def _claw_hand(el, h, c):
    ang = math.atan2(h[1] - el[1], h[0] - el[0])
    for k_ in (-0.55, -0.2, 0.15, 0.5):                                     # short gnarled fingers, hooked claws
        a_ = ang + k_; L_ = 40 if abs(k_) < 0.3 else 32
        mid = (h[0] + math.cos(a_) * L_ * 0.55, h[1] + math.sin(a_) * L_ * 0.55)
        tip = (h[0] + math.cos(a_ + 0.45) * L_, h[1] + math.sin(a_ + 0.45) * L_)
        rlimb([h, mid, tip], [8, 6.5, 4.5], c, 1.8)
        cl = (tip[0] + math.cos(a_ + 1.0) * 13, tip[1] + math.sin(a_ + 1.0) * 13)
        line([tip, cl], 4, (0.62, 0.56, 0.42)); line([tip, cl], 1.5, (0.9, 0.85, 0.7), 0.6)
    ctx.save(); ctx.translate(*h); ctx.rotate(ang); ctx.new_path(); ctx.save(); ctx.scale(20, 13); ctx.arc(0.3, 0, 1, 0, 2 * math.pi); ctx.restore()
    col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke(); ctx.restore()

def _o_leg(hip, k, ft, c):
    ank = (ft[0] - 6, ft[1] - 22)
    rlimb([hip, k, ank], [36, 24, 15], c, 2.4); _knob(k, 14, c)
    ctx.new_path(); ctx.move_to(ank[0] - 14, ank[1] - 6); ctx.curve_to(ank[0] + 12, ank[1] - 4, ft[0] + 46, ft[1] - 12, ft[0] + 56, ft[1] + 1)
    ctx.line_to(ft[0] - 20, ft[1] + 2); ctx.curve_to(ft[0] - 22, ft[1] - 10, ank[0] - 18, ank[1] + 6, ank[0] - 14, ank[1] - 6); ctx.close_path()
    col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()

def oldman(who, tt):
    r = o_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    SK = lk.get("skin", (0.21, 0.16, 0.11)); SF = tuple(v * 0.7 for v in SK)
    k_ = 0.6
    if r["emo"] in ("emerge", "sink") or r["lift"] < -1: k_ = 1.0
    if r["emo"] == "puddle": k_ = _ez(min(1.0, (tt - r["since"]) / 1.0))
    goo_puddle(r["x"] + r["f"] * 15 * r["sc"], r["sc"], k_, tt)
    if r["lift"] > -250: soft_shadow(r["x"], GROUND + 4, 92 * r["sc"], 20 * r["sc"])
    if r["lift"] < -1:
        ctx.save(); ctx.rectangle(-3000, -3000, W + 6000, GROUND + 8 + 3000); ctx.clip()
    if r["emo"] in ("punch", "swing", "lunge"):                               # swipe trails
        for key in (("hn",) if r["emo"] == "punch" else ("hf",) if r["emo"] == "swing" else ("hn", "hf")):
            pts = [l_world(o_rig(who, tt - q * 0.011), o_rig(who, tt - q * 0.011)[key]) for q in range(9)]
            if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 100:
                for q in range(8): line([pts[q], pts[q + 1]], 24 * (1 - q / 8) * r["sc"], (0.75, 0.7, 0.6), 0.4 * (1 - q / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(230 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    # far limbs
    rlimb([shf, r["ef"], r["hf"]], [24, 17, 12], SF, 2.2); _knob(r["ef"], 10, SF); _claw_hand(r["ef"], r["hf"], SF)
    _o_leg((hip[0] - 8, hip[1]), r["kf"], r["ff"], SF)
    # hunched torso with a hump
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    back = [tp(0.0, -36), tp(0.25, -40), tp(0.5, -52), tp(0.72, -62), tp(0.9, -54), tp(1.02, -22)]
    front = [tp(1.0, 22), tp(0.84, 42), tp(0.64, 42), tp(0.44, 34), tp(0.24, 38), tp(0.04, 36)]
    smooth_path(back + front)
    g = cairo.LinearGradient(*tp(0.5, -60), *tp(0.5, 44)); g.add_color_stop_rgb(0, *tuple(v * 0.55 for v in SK)); g.add_color_stop_rgb(0.6, *SK); g.add_color_stop_rgb(1, *tuple(v * 0.8 for v in SK))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    for q in range(7): _knob(tp(0.2 + q * 0.11, -50 - 9 * math.sin(q / 6 * math.pi)), 5, tuple(v * 1.15 for v in SK))   # spine ridge on the hump
    for q in range(7):                                                       # sagging skin folds
        a_ = tp(0.12 + q * 0.12, 36 - q % 2 * 14); b_ = tp(0.17 + q * 0.12, -16 + q % 3 * 8)
        ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(*_lp(a_, b_, 0.3), *_lp(a_, b_, 0.6), *b_); col((0.05, 0.03, 0.02), 0.65); ctx.set_line_width(2.8); ctx.stroke()
    for (t_, w_, r_) in ((0.3, 16, 9), (0.58, -20, 7), (0.78, 22, 10), (0.45, -38, 6)):          # open sores
        ellipse(*tp(t_, w_), r_, r_ * 0.7, (0.36, 0.2, 0.1), a=0.9); ellipse(*tp(t_, w_), r_ * 0.5, r_ * 0.35, (0.55, 0.32, 0.15), a=0.8)
    line([tp(0.15, -30), tp(0.85, -50)], 6, (0.95, 0.9, 0.8), 0.1)                                # wet sheen
    # head: big, bald, wrinkled, wide grin
    rlimb([tp(0.9, 0), head], [24, 20], SK, 2.4)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    j = r["jaw"]
    ctx.new_path(); ctx.save(); ctx.translate(4, 0); ctx.scale(40, 45); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(-10, -20, 4, 4, 0, 52); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.35) for v in SK)); g.add_color_stop_rgb(1, *tuple(v * 0.6 for v in SK))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(3); ctx.stroke()
    ellipse(-30, 6, 8, 12, tuple(v * 0.75 for v in SK), EDGE, 2)                                     # rotten ear
    for q in range(3):                                                                             # forehead wrinkles
        ctx.new_path(); ctx.move_to(-8, -36 + q * 7); ctx.curve_to(2, -40 + q * 7, 16, -38 + q * 7, 26, -31 + q * 7); col((0.05, 0.03, 0.02), 0.8); ctx.set_line_width(2.2); ctx.stroke()
    ctx.new_path(); ctx.move_to(8, -18); ctx.curve_to(18, -24, 34, -22, 44, -14); col((0.04, 0.03, 0.02)); ctx.set_line_width(6); ctx.stroke()   # heavy brow
    for (ex_, ey_, s_) in ((22, -6, 1.0), (37, -4, 0.75)):                                          # sunken sockets, pinpoint glowing eyes
        ellipse(ex_, ey_, 11 * s_, 10 * s_, (0.02, 0.01, 0.01))
        g_ = cairo.RadialGradient(ex_ + 1, ey_, 0, ex_ + 1, ey_, 10 * s_); g_.add_color_stop_rgba(0, 1, 0.9, 0.55, 0.95); g_.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.new_path(); ctx.arc(ex_ + 1, ey_, 10 * s_, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill()
        circle(ex_ + 1, ey_, 2.0 * s_, (1, 0.97, 0.85))
    ellipse(44, 8, 3, 4, (0.02, 0.01, 0.01))                                                       # nose hole
    for q in range(3): arc_line(14, 14, 12 + q * 5, 0.3, 1.5, 1.8, (0.05, 0.03, 0.02))             # sunken cheek lines
    dj = 34 * j                                                                                    # wide grin; jaw drops when roaring
    ctx.new_path(); ctx.move_to(2, 20); ctx.curve_to(14, 24, 32, 22, 46, 13)
    ctx.curve_to(44, 26 + dj, 30, 36 + dj, 16, 36 + dj * 0.9); ctx.curve_to(8, 34 + dj * 0.8, 3, 28, 2, 20); ctx.close_path()
    col((0.04, 0.01, 0.01)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
    for q in range(7):                                                                             # yellowed teeth, top and bottom
        bx_ = 6 + q * 5.6; by_ = 21 + 0.4 * q - 0.18 * q * q
        ctx.new_path(); ctx.move_to(bx_ - 2.6, by_); ctx.line_to(bx_, by_ + 7); ctx.line_to(bx_ + 2.6, by_); ctx.close_path(); col((0.85, 0.78, 0.55)); ctx.fill()
        ly_ = 33 + dj * 0.9 - 0.3 * q - (0.12 * q * q if q > 3 else 0)
        ctx.new_path(); ctx.move_to(bx_ - 2.4, ly_); ctx.line_to(bx_ + 0.4, ly_ - 6); ctx.line_to(bx_ + 2.6, ly_); ctx.close_path(); col((0.78, 0.7, 0.48)); ctx.fill()
    ellipse(-6, -16, 6, 4, (0.36, 0.2, 0.1), a=0.85)                                               # sore on the scalp
    ctx.restore()
    # near limbs + rags
    _o_leg(hip, r["kn"], r["fn"], SK)
    ctx.new_path(); a0, a1 = tp(0.3, -42), tp(0.3, 40); ctx.move_to(*a0); ctx.line_to(*a1)     # tattered loincloth
    for q in range(9):
        bx_ = a1[0] - (a1[0] - a0[0]) * q / 8; ctx.line_to(bx_ + (6 if q % 2 else -4), hip[1] + (62 if q % 2 else 40) + (q * 7) % 13)
    ctx.close_path(); grad_fill((0.17, 0.15, 0.13), (0.08, 0.07, 0.06), a0[1], hip[1] + 70, lw=2.2)
    rlimb([sh, r["en"], r["hn"]], [26, 19, 13], SK, 2.4); _knob(r["en"], 11, SK); _claw_hand(r["en"], r["hn"], SK)
    for i_, src in enumerate((r["hn"], r["hf"], tp(0.05, 14), (head[0] + 16, head[1] + 40), r["en"], tp(0.7, 40))):   # dripping black mucus
        for q in range(2):
            k2 = (tt * 0.9 + i_ * 0.37 + q * 0.5) % 1
            px_, py_ = src[0] + (i_ % 3 - 1) * 4, src[1] + 6 + k2 * k2 * 110
            ctx.new_path(); ctx.move_to(src[0] - 5, src[1]); ctx.curve_to(src[0] - 5, py_ - 10, px_ - 6, py_ - 4, px_, py_ + 6)
            ctx.curve_to(px_ + 6, py_ - 4, src[0] + 5, py_ - 10, src[0] + 5, src[1]); ctx.close_path()
            col((0.02, 0.015, 0.01), 0.9 * (1 - k2 * 0.6)); ctx.fill()
    ctx.restore()
    if r["lift"] < -1: ctx.restore()
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.7))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 - 120)

# ===================================================================== PLAGUE DOCTOR (SCP-049 style: robes grown into the body, ceramic beak mask)
D_STAND = dict(L_STAND, hip=(0, -318), lean=0.05, nk=0.15, hn=(70, -300), hf=(40, -312), fn=(18, 0), ff=(-22, 0), jaw=0.0, trem=0.0)
def d_pose(who, emo, t, tt):
    if emo in ("point", "talk"):
        p = dict(D_STAND, hn=(185, -470 + math.sin(tt * 3) * 8))
    elif emo == "reach":
        p = dict(D_STAND, lean=0.12, hn=(310, -470), hf=(40, -320))
    elif emo == "grab":      # quick step and a touch
        p = _keys([(0, D_STAND), (0.14, dict(D_STAND, hip=(45, -300), lean=0.38, nk=0.05, hn=(390, -380), hf=(60, -330), fn=(90, 0), ff=(-40, 0)))], t)
    elif emo == "dodge":
        p = _keys([(0, D_STAND), (0.12, dict(D_STAND, hip=(-55, -308), lean=-0.22, nk=0.3, hn=(60, -430), hf=(-30, -440), fn=(30, 0), ff=(-70, 0))), (0.55, D_STAND)], t)
    elif emo == "hit":
        p = _keys([(0, D_STAND), (0.07, dict(D_STAND, hip=(-40, -312), lean=-0.15, nk=-0.2)), (0.4, D_STAND)], t)
    elif emo == "bow":
        p = dict(D_STAND, lean=0.28, nk=0.35)
    elif emo in ("mean", "angry", "determined"):
        p = dict(D_STAND, lean=0.16, nk=0.25, hn=(150, -380), hf=(110, -390))
    else:
        p = dict(D_STAND)
    p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 1.6) * 2.5)
    return p

def doctor(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    RB, RB2, GL, MK = (0.06, 0.055, 0.065), (0.15, 0.14, 0.16), (0.22, 0.15, 0.1), (0.88, 0.84, 0.74)
    soft_shadow(r["x"], GROUND + 4, 115 * r["sc"], 22 * r["sc"])
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(230 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    def sleeve(s_, e_, h_, c):
        rlimb([s_, e_, h_], [34, 32, 30], c, 2.2)
        a_ = math.atan2(h_[1] - e_[1], h_[0] - e_[0]); cx_, cy_ = h_[0] - math.cos(a_) * 10, h_[1] - math.sin(a_) * 10   # wide cuff
        ctx.save(); ctx.translate(cx_, cy_); ctx.rotate(a_); ctx.new_path(); ctx.save(); ctx.scale(14, 36); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke(); ctx.restore()
    gf = tuple(v * 0.7 for v in GL)
    _hand(r["ef"], r["hf"], gf, 1.2); sleeve(shf, r["ef"], r["hf"], RB)
    # robe: shoulders to the floor, the hem swings with the steps
    lo, hi = min(r["fn"][0], r["ff"][0]), max(r["fn"][0], r["ff"][0])
    hl, hr = lo - 100, hi + 105
    back = [tp(1.04, -22), tp(0.86, -60), tp(0.55, -54), tp(0.12, -58), (hl + 30, -170), (hl, -4)]
    hem = [(hl + (hr - hl) * q / 8, 4 + (7 if q % 2 else -3) + math.sin(tt * 3 + q) * 3) for q in range(1, 8)]
    front = [(hr, -4), (hr - 25, -170), tp(0.12, 54), tp(0.55, 50), tp(0.86, 56), tp(1.04, 24)]
    smooth_path(back + hem + front)
    g = cairo.LinearGradient(*tp(0.5, -60), *tp(0.5, 60)); g.add_color_stop_rgb(0, *RB); g.add_color_stop_rgb(0.55, *RB2); g.add_color_stop_rgb(1, *RB)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    for q in range(5):                                                        # long folds
        x0_ = tp(0.1, -40 + q * 22); x1_ = (hl + 30 + (hr - hl - 60) * q / 4, -10)
        ctx.new_path(); ctx.move_to(*x0_); ctx.curve_to(x0_[0], x0_[1] + 90, x1_[0], x1_[1] - 120, *x1_); col((0, 0, 0), 0.55); ctx.set_line_width(3); ctx.stroke()
        ctx.new_path(); ctx.move_to(x0_[0] + 6, x0_[1]); ctx.curve_to(x0_[0] + 6, x0_[1] + 90, x1_[0] + 8, x1_[1] - 120, x1_[0] + 8, x1_[1]); col((0.4, 0.4, 0.45), 0.08); ctx.set_line_width(4); ctx.stroke()
    line([tp(0.02, -56), tp(0.02, 52)], 13, (0.2, 0.13, 0.08)); line([tp(0.02, -56), tp(0.02, 52)], 2, (0.4, 0.3, 0.2), 0.6)   # belt
    bc_ = tp(0.02, 6); ctx.rectangle(bc_[0] - 9, bc_[1] - 10, 18, 20); col((0.6, 0.5, 0.3)); ctx.fill()
    px_, py_ = tp(0.0, 34)                                                     # doctor's bag at the hip
    ctx.new_path(); ctx.move_to(px_ - 26, py_ + 6); ctx.curve_to(px_ - 30, py_ + 70, px_ + 30, py_ + 70, px_ + 28, py_ + 6); ctx.close_path()
    grad_fill((0.36, 0.24, 0.14), (0.18, 0.11, 0.06), py_, py_ + 60, lw=2)
    line([(px_ - 20, py_ + 18), (px_ + 22, py_ + 18)], 3, (0.12, 0.07, 0.04))
    # high collar + hood + ceramic beak mask
    smooth_path([tp(0.86, -50), tp(1.08, -40), tp(1.12, 30), tp(0.86, 52)]); col(RB2); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    ctx.new_path(); ctx.move_to(-46, 52); ctx.curve_to(-62, -10, -40, -66, 4, -64); ctx.curve_to(40, -62, 50, -30, 44, 0)
    ctx.curve_to(30, 30, 20, 50, 16, 64); ctx.close_path()
    g = cairo.RadialGradient(-6, -30, 4, -6, -10, 80); g.add_color_stop_rgb(0, *RB2); g.add_color_stop_rgb(1, *RB); ctx.set_source(g); ctx.fill_preserve()
    col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(12, 2); ctx.scale(27, 34); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()        # face plate
    g = cairo.LinearGradient(-10, -30, 30, 30); g.add_color_stop_rgb(0, *MK); g.add_color_stop_rgb(1, *tuple(v * 0.7 for v in MK)); ctx.set_source(g); ctx.fill_preserve()
    col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    ctx.new_path(); ctx.move_to(26, -14); ctx.curve_to(60, -10, 92, 8, 108, 40); ctx.curve_to(92, 34, 64, 28, 30, 26); ctx.close_path()   # long curved beak
    g = cairo.LinearGradient(30, -10, 100, 40); g.add_color_stop_rgb(0, *MK); g.add_color_stop_rgb(1, *tuple(v * 0.62 for v in MK)); ctx.set_source(g); ctx.fill_preserve()
    col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    ctx.new_path(); ctx.move_to(30, 6); ctx.curve_to(60, 8, 86, 20, 106, 38); col((0.35, 0.3, 0.25), 0.7); ctx.set_line_width(1.6); ctx.stroke()   # seam
    line([(28, -14), (70, -4)], 3, (1, 1, 1), 0.35)                                                                             # glaze shine
    for (ex_, ey_, rr_) in ((34, -14, 7.5), (14, -12, 11)):                                                                   # dark glass lenses, brass rims
        circle(ex_, ey_, rr_ + 3.5, (0.55, 0.43, 0.22), EDGE, 1.6); circle(ex_, ey_, rr_, (0.04, 0.05, 0.06))
        circle(ex_ - rr_ * 0.35, ey_ - rr_ * 0.35, rr_ * 0.28, (0.8, 0.85, 0.9), a=0.7)
    ctx.restore()
    # near sleeve + glove (a faint glow when it touches)
    sleeve(sh, r["en"], r["hn"], RB2); _hand(r["en"], r["hn"], GL, 1.2)
    if r["emo"] == "grab" and 0.1 < tt - r["since"] < 0.9:
        k_ = 1 - abs((tt - r["since"]) - 0.35) / 0.55; hx_, hy_ = r["hn"]
        g_ = cairo.RadialGradient(hx_ + 20, hy_, 2, hx_ + 20, hy_, 70); g_.add_color_stop_rgba(0, 0.8, 1, 0.75, 0.55 * max(0, k_)); g_.add_color_stop_rgba(1, 0.4, 0.9, 0.5, 0)
        ctx.new_path(); ctx.arc(hx_ + 20, hy_, 70, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill()
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.6))
    hx, hy = l_world(r, head)
    return (hx, hy - 110 * r["sc"])

# ===================================================================== MIMIC (SCP-939 style: translucent red, eyeless, glowing fangs, four limbs)
M_STALK = dict(L_STAND, hip=(-60, -235), lean=1.2, nk=0.28, hn=(215, 0), hf=(180, 0), fn=(-110, 0), ff=(-150, 0), jaw=0.1, trem=0.0)
def m_pose(who, emo, t, tt):
    if emo in ("roar", "open", "scream"):
        p = _keys([(0, M_STALK), (0.15, dict(M_STALK, hip=(-70, -245), lean=1.0, nk=-0.35, hn=(250, -20), jaw=1.0))], t)
    elif emo == "speak":     # mimicking a voice: the jaw twitches open and shut
        p = dict(M_STALK, nk=0.1, jaw=0.25 + 0.35 * abs(math.sin(tt * 13)) * (math.sin(tt * 3.7) > -0.3))
    elif emo == "lunge":
        p = _keys([(0, M_STALK), (0.12, dict(M_STALK, hip=(10, -260), lean=1.1, nk=0.0, hn=(440, -210), hf=(400, -170), fn=(60, 0), jaw=1.0)), (0.55, M_STALK)], t)
    elif emo in ("punch", "swing", "swipe"):
        p = _keys([(0, M_STALK), (0.1, dict(M_STALK, hip=(-80, -240), lean=1.1, hn=(170, -440), jaw=0.7)),
                   (0.2, dict(M_STALK, hip=(-20, -225), lean=1.3, hn=(440, -160), jaw=1.0)), (0.5, M_STALK)], t)
    elif emo == "hit":
        p = _keys([(0, M_STALK), (0.07, dict(M_STALK, hip=(-120, -210), lean=1.0, nk=-0.45, jaw=0.7)), (0.4, M_STALK)], t)
    elif emo == "ko":
        p = _keys([(0, dict(M_STALK, hip=(-100, -230), lean=1.0, nk=-0.5, jaw=0.9)),
                   (0.35, dict(M_STALK, hip=(-70, -78), lean=1.5, nk=0.2, hn=(300, -6), hf=(250, 0), fn=(-160, -4), ff=(-215, 0), jaw=0.35))], t)
    elif emo == "dead":
        p = dict(M_STALK, hip=(-70, -78), lean=1.5, nk=0.2, hn=(300, -6), hf=(250, 0), fn=(-160, -4), ff=(-215, 0), jaw=0.35)
    else:
        p = dict(M_STALK, nk=0.28 + math.sin(tt * 1.7) * 0.08)
        p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 2.2) * 4)
    return p

def mimic(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    SK, SF, HI = (0.7, 0.09, 0.08), (0.42, 0.04, 0.04), (1.0, 0.5, 0.45)
    soft_shadow(r["x"] + r["f"] * 90 * r["sc"], GROUND + 4, 170 * r["sc"], 22 * r["sc"])
    if r["emo"] in ("punch", "swing", "swipe", "lunge"):
        for key in (("hn",) if r["emo"] != "lunge" else ("hn", "hf")):
            pts = [l_world(l_rig(who, tt - q * 0.011), l_rig(who, tt - q * 0.011)[key]) for q in range(9)]
            if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 100:
                for q in range(8): line([pts[q], pts[q + 1]], 22 * (1 - q / 8) * r["sc"], (1, 0.35, 0.3), 0.35 * (1 - q / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(230 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    def limb(a_, k_, f_, c, ws):
        rlimb([a_, k_, f_], ws, c, 2.0); _knob(k_, ws[1] * 0.55, c)
        for q in (-0.5, 0.0, 0.5):                                          # three long fingers + a thumb, curved claws
            tip = (f_[0] + 34 + q * 26, f_[1] + 2 - abs(q) * 6); rlimb([f_, tip], [ws[2], 3], c, 1.5)
            line([tip, (tip[0] + 12, tip[1] + 4)], 3.5, (0.95, 0.75, 0.7))
        rlimb([f_, (f_[0] - 26, f_[1] + 2)], [ws[2] * 0.8, 3], c, 1.5)
    limb(shf, r["ef"], r["hf"], SF, [30, 22, 13])
    limb((hip[0] - 8, hip[1]), r["kf"], r["ff"], SF, [48, 30, 15])
    back = [tp(-0.12, -50), tp(0.3, -62), tp(0.62, -74), tp(0.9, -62), tp(1.06, -28)]
    belly = [tp(1.02, 34), tp(0.8, 66), tp(0.56, 74), tp(0.32, 44), tp(0.0, 52)]
    smooth_path(back + belly)
    g = cairo.LinearGradient(*tp(0.5, -50), *tp(0.5, 50)); g.add_color_stop_rgba(0, *SF, 0.95); g.add_color_stop_rgba(0.5, *SK, 0.9); g.add_color_stop_rgba(1, 0.85, 0.25, 0.2, 0.85)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    for q in range(7):                                                      # ribs and spine showing through the skin
        a_, b_ = tp(0.42 + q * 0.075, -60), tp(0.42 + q * 0.075 - 0.04, 64)
        ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(*_lp(a_, b_, 0.3), b_[0] + 4, b_[1] - 10, *b_); col((0.28, 0.02, 0.03), 0.55); ctx.set_line_width(4); ctx.stroke()
    for q in range(10): _knob(tp(0.02 + q * 0.1, -54 - 10 * math.sin(q / 9 * math.pi)), 6, (0.5, 0.06, 0.06))
    for q in range(4):                                                      # dark veins
        a_ = tp(0.1 + q * 0.2, 10); ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(a_[0] + 20, a_[1] - 14, a_[0] + 34, a_[1] + 8, a_[0] + 52, a_[1] - 6)
        col((0.2, 0.0, 0.02), 0.5); ctx.set_line_width(1.6); ctx.stroke()
    line([tp(0.1, -26), tp(0.85, -36)], 5, HI, 0.22)                        # wet sheen
    rlimb([tp(0.92, 0), head], [44, 34], SK, 2)
    # long eyeless head, lower jaw hinges open, fangs glow
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"] - 1.5); ctx.scale(1.35, 1.35)
    j = r["jaw"]
    ctx.save(); ctx.translate(-22, 8); ctx.rotate(0.62 * j)
    ctx.new_path(); ctx.move_to(0, -6); ctx.curve_to(40, -6, 90, -4, 120, 4); ctx.curve_to(100, 22, 40, 28, 2, 18); ctx.close_path()
    col(SF, 0.95); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
    if j > 0.08:
        g_ = cairo.LinearGradient(0, 0, 120, 0); g_.add_color_stop_rgba(0, 1, 0.25, 0.3, 0.35 * j); g_.add_color_stop_rgba(1, 1, 0.25, 0.3, 0.05)
        ctx.rectangle(0, -26, 120, 26); ctx.set_source(g_); ctx.fill()
    for q in range(9):
        bx_ = 14 + q * 11.5; ctx.new_path(); ctx.move_to(bx_ - 3, -4); ctx.line_to(bx_, -16 - (5 if q % 3 == 0 else 0)); ctx.line_to(bx_ + 3, -4); ctx.close_path(); col((1, 0.55, 0.55)); ctx.fill()
    ctx.restore()
    if j > 0.05:                                                            # inside of the mouth
        ctx.new_path(); ctx.move_to(-18, 4); ctx.line_to(110, 2); ctx.line_to(-18 + 120 * math.cos(0.62 * j), 8 + 120 * math.sin(0.62 * j)); ctx.close_path(); col((0.2, 0.0, 0.02)); ctx.fill()
    ctx.new_path(); ctx.move_to(-44, 6); ctx.curve_to(-50, -26, -10, -40, 30, -34); ctx.curve_to(70, -28, 108, -16, 124, 0)
    ctx.curve_to(110, 8, 60, 10, -22, 12); ctx.close_path()
    g = cairo.LinearGradient(0, -40, 0, 14); g.add_color_stop_rgba(0, 0.85, 0.22, 0.18, 0.95); g.add_color_stop_rgba(1, *SF, 0.95); ctx.set_source(g); ctx.fill_preserve()
    col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for q in range(4): _knob((-18 + q * 22, -32 + q * 2), 4, (0.5, 0.06, 0.06))                     # bumps, no eyes at all
    line([(-10, -30), (80, -20)], 4, HI, 0.3)
    for q in range(10):                                                     # upper fangs, faintly luminescent
        bx_ = -6 + q * 12.5; L_ = 14 + (7 if q % 3 == 1 else 0)
        g_ = cairo.RadialGradient(bx_, 12, 0, bx_, 12, 16); g_.add_color_stop_rgba(0, 1, 0.3, 0.35, 0.45); g_.add_color_stop_rgba(1, 1, 0.3, 0.35, 0)
        ctx.new_path(); ctx.arc(bx_, 12, 16, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill()
        ctx.new_path(); ctx.move_to(bx_ - 3.2, 8); ctx.line_to(bx_, 8 + L_ * (0.6 + 0.4 * min(1, j * 3))); ctx.line_to(bx_ + 3.2, 8); ctx.close_path(); col((1, 0.62, 0.6)); ctx.fill()
    ctx.restore()
    limb(hip, r["kn"], r["fn"], SK, [52, 32, 16])
    limb(sh, r["en"], r["hn"], SK, [34, 24, 14])
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.6))
    hx, hy = l_world(r, head)
    return (hx, hy - 90 * r["sc"])

# ===================================================================== LLANOS (Venezuelan plains at night)
def _moriche(x, base, h, c):
    """Moriche palm silhouette: thin trunk, round fan crown."""
    line([(x, base), (x + h * 0.03, base - h)], 9 + h * 0.012, c)
    cx_, cy_ = x + h * 0.03, base - h
    for k_ in range(15):
        a_ = math.pi * (1.05 + k_ / 14 * 0.9); L_ = h * (0.2 + 0.05 * math.sin(k_ * 1.7))
        tip = (cx_ + math.cos(a_) * L_, cy_ + math.sin(a_) * L_ * 0.85)
        ctx.new_path(); ctx.move_to(cx_, cy_); ctx.line_to(tip[0] - 6, tip[1]); ctx.line_to(tip[0] + 6, tip[1] + 4); ctx.close_path(); col(c); ctx.fill()
    for k_ in range(6):                                                                          # drooping old fronds
        a_ = math.pi * (0.15 + k_ / 5 * 0.7); L_ = h * 0.16
        line([(cx_, cy_), (cx_ + math.cos(a_) * L_, cy_ + math.sin(a_) * L_)], 5, c)

def draw_llanos(tt):
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -200, 0, 1200); g.add_color_stop_rgb(0, 0.015, 0.02, 0.06); g.add_color_stop_rgb(0.75, 0.06, 0.08, 0.16); g.add_color_stop_rgb(1, 0.14, 0.15, 0.22)
    ctx.set_source(g); ctx.fill()
    rnd = random.Random(23)
    for _ in range(140):                                                                         # stars
        sx_, sy_ = rnd.uniform(-800, W + 800), rnd.uniform(-600, 1050); tw_ = 0.5 + 0.5 * math.sin(tt * rnd.uniform(1, 4) + rnd.uniform(0, 6))
        circle(sx_, sy_, rnd.uniform(0.8, 2.4), (0.9, 0.92, 1.0), a=0.25 + 0.6 * tw_ * (1 - sy_ / 1300))
    mx, my = 790, 300                                                                            # big moon
    g = cairo.RadialGradient(mx, my, 40, mx, my, 520); g.add_color_stop_rgba(0, 0.85, 0.82, 0.65, 0.35); g.add_color_stop_rgba(1, 0.6, 0.6, 0.7, 0)
    ctx.new_path(); ctx.arc(mx, my, 520, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.arc(mx, my, 105, 0, 2 * math.pi)
    g = cairo.RadialGradient(mx - 30, my - 30, 10, mx, my, 110); g.add_color_stop_rgb(0, 1, 0.98, 0.88); g.add_color_stop_rgb(1, 0.85, 0.82, 0.7); ctx.set_source(g); ctx.fill()
    for (dx_, dy_, r_) in ((-30, -20, 18), (25, 30, 24), (40, -35, 12), (-45, 40, 10)): circle(mx + dx_, my + dy_, r_, (0.75, 0.72, 0.6), a=0.45)
    for (cx_, cy_, rx_, ry_, sp_) in ((700, 330, 280, 26, 9), (1000, 260, 240, 20, 6), (260, 420, 330, 34, 7), (-250, 300, 300, 30, 5)):   # thin drifting clouds
        x_ = (cx_ + tt * sp_ + 900) % (W + 1800) - 900
        ctx.save(); ctx.translate(x_, cy_); ctx.scale(rx_, ry_); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0.1, 0.11, 0.17), 0.75); ctx.fill()
    HZ = 1190
    ctx.rectangle(-900, HZ, W + 1800, H + 900)
    g = cairo.LinearGradient(0, HZ, 0, H); g.add_color_stop_rgb(0, 0.07, 0.09, 0.1); g.add_color_stop_rgb(0.3, 0.06, 0.09, 0.07); g.add_color_stop_rgb(1, 0.03, 0.045, 0.035)
    ctx.set_source(g); ctx.fill()
    for (x_, h_) in ((-560, 260), (-430, 200), (60, 150), (230, 120), (1170, 230), (1330, 300), (1500, 190)):   # distant palms
        _moriche(x_, HZ + 8, h_, (0.02, 0.03, 0.05))
    hx_ = -20                                                                                    # ranch house with a lit window
    ctx.new_path(); ctx.rectangle(hx_, HZ - 52, 170, 60); col((0.12, 0.12, 0.14)); ctx.fill()
    ctx.new_path(); ctx.move_to(hx_ - 18, HZ - 50); ctx.line_to(hx_ + 85, HZ - 100); ctx.line_to(hx_ + 188, HZ - 50); ctx.close_path(); col((0.06, 0.05, 0.06)); ctx.fill()
    fl_ = 0.85 + 0.15 * math.sin(tt * 9) * math.sin(tt * 3.7)
    g = cairo.RadialGradient(hx_ + 120, HZ - 26, 2, hx_ + 120, HZ - 26, 90); g.add_color_stop_rgba(0, 1, 0.75, 0.35, 0.5 * fl_); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    ctx.new_path(); ctx.arc(hx_ + 120, HZ - 26, 90, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.rectangle(hx_ + 108, HZ - 38, 26, 22); col((1, 0.78, 0.4), fl_); ctx.fill()
    for (x_, h_, base_) in ((-380, 640, 1340), (1250, 720, 1360)):                               # near palms
        _moriche(x_, base_, h_, (0.015, 0.02, 0.03))
    FY = 1395                                                                                    # fence: posts + sagging wire
    for i_ in range(-6, 16):
        px_ = i_ * 150 + 20; lean_ = math.sin(i_ * 2.3) * 6
        ctx.new_path(); ctx.move_to(px_ - 7, FY); ctx.line_to(px_ - 5 + lean_, FY - 125); ctx.line_to(px_ + 6 + lean_, FY - 128); ctx.line_to(px_ + 8, FY); ctx.close_path()
        col((0.1, 0.085, 0.07)); ctx.fill()
        for wy_ in (FY - 100, FY - 60):
            ctx.new_path(); ctx.move_to(px_, wy_); ctx.curve_to(px_ + 50, wy_ + 9, px_ + 100, wy_ + 9, px_ + 150, wy_); col((0.35, 0.36, 0.4), 0.55); ctx.set_line_width(2); ctx.stroke()
    for k_ in range(3):                                                                          # low ground fog
        y_ = 1300 + k_ * 110; x_ = (tt * (14 + k_ * 6)) % 900
        for j_ in range(-2, 4):
            cx_ = j_ * 900 + x_ - 450
            g = cairo.RadialGradient(cx_, y_, 10, cx_, y_, 520); g.add_color_stop_rgba(0, 0.55, 0.6, 0.72, 0.13); g.add_color_stop_rgba(1, 0.55, 0.6, 0.72, 0)
            ctx.save(); ctx.translate(cx_, y_); ctx.scale(1, 0.22); ctx.translate(-cx_, -y_); ctx.new_path(); ctx.arc(cx_, y_, 520, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    rnd = random.Random(5)
    for _ in range(90):                                                                          # tall grass tufts, swaying
        gx_, gy_ = rnd.uniform(-800, W + 800), rnd.uniform(1330, 1700); h_ = rnd.uniform(30, 80) * (gy_ / 1500)
        sw_ = math.sin(tt * 1.4 + gx_ * 0.01) * 8
        for b_ in (-1, 0, 1):
            line([(gx_ + b_ * 6, gy_), (gx_ + b_ * 14 + sw_, gy_ - h_)], 3, (0.07, 0.11, 0.08), 0.9)
    for i_ in range(14):                                                                         # fireflies
        fx_ = (i_ * 173 + math.sin(tt * 0.7 + i_) * 60) % (W + 400) - 200; fy_ = 1250 + (i_ * 97) % 260 + math.sin(tt * 1.1 + i_ * 2) * 30
        a_ = max(0.0, math.sin(tt * 2.2 + i_ * 1.9))
        g = cairo.RadialGradient(fx_, fy_, 0, fx_, fy_, 14); g.add_color_stop_rgba(0, 0.85, 1, 0.45, 0.9 * a_); g.add_color_stop_rgba(1, 0.7, 1, 0.3, 0)
        ctx.new_path(); ctx.arc(fx_, fy_, 14, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

# ===================================================================== EL SILBÓN (Llanos legend) — lanky rig, his own look
# Legend (Venezuela/Colombia): a tall, thin specter in a wide-brimmed hat with a sack of his father's bones; whistles
# do-re-mi-fa-sol-la-si; when the whistle sounds far he is near. Tracks: "grow" (size x), "ghost" (alpha), "sack" (wiggle),
# "sackhead" (0..1, a captured head peeks out of the sack).
def s_pose(who, emo, t, tt):
    p = l_pose(who, emo, t, tt)
    if emo in ("normal", "stand"):
        p = dict(p, lean=0.12, nk=0.32, hf=(5, -185), hn=(40, -175))
    elif emo == "grab":      # closer scoop than the lanky grab (he is huge when he grabs)
        p = dict(p, lean=0.62, hn=(250 + math.sin(tt * 9) * 10, -120), hf=(215, -95))
    return p

def silbon(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    r["sc"] *= track_at("grow", tt, 1.0)
    al_ = track_at("ghost", tt, 1.0)
    if al_ <= 0.01: return None
    SKN = (0.42, 0.4, 0.36); SKF = tuple(v * 0.75 for v in SKN)
    SH = lk.get("shirt", (0.4, 0.36, 0.3)); SHF = tuple(v * 0.72 for v in SH); PA = (0.15, 0.13, 0.12); PAF = (0.1, 0.09, 0.08)
    soft_shadow(r["x"], GROUND + 4, 110 * r["sc"], 22 * r["sc"], a=0.45 * al_)
    if al_ < 0.999: ctx.push_group()
    if r["emo"] in ("punch", "swing", "kick"):                                                  # swipe trails
        for key in (("hn",) if r["emo"] == "punch" else ("hf",) if r["emo"] == "swing" else ("hn", "hf")):
            def wp(q):
                rr = l_rig(who, tt - q * 0.011); rr["sc"] *= track_at("grow", tt - q * 0.011, 1.0); return l_world(rr, rr[key])
            pts = [wp(q) for q in range(9)]
            if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 120:
                for q in range(8): line([pts[q], pts[q + 1]], 26 * (1 - q / 8) * r["sc"], (0.85, 0.88, 0.95), 0.35 * (1 - q / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(330 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    def arm(s_, e_, h_, sk, cl):
        rlimb([e_, h_], [11, 8], sk, 2); _hand(e_, h_, sk)
        rlimb([s_, e_], [27, 23], cl, 2.2); m_ = _lp(e_, h_, 0.42); rlimb([e_, m_], [23, 19], cl, 2.2)
        ang_ = math.atan2(h_[1] - e_[1], h_[0] - e_[0])
        for k_ in (-1, 0, 1):                                                                   # ragged cuff
            bx_, by_ = m_[0] + math.cos(ang_ + 1.57) * k_ * 13, m_[1] + math.sin(ang_ + 1.57) * k_ * 13
            ctx.new_path(); ctx.move_to(bx_ - 6, by_); ctx.line_to(bx_ + math.cos(ang_) * 20, by_ + math.sin(ang_) * 20); ctx.line_to(bx_ + 6, by_); ctx.close_path(); col(cl); ctx.fill()
    def leg(h_, k_, f_, sk, pa):
        ank = (f_[0] - 6, f_[1] - 20)
        _leg(h_, k_, f_, sk)
        cuff = _lp(k_, ank, 0.78); rlimb([h_, k_, cuff], [38, 30, 27], pa, 2.2)
        for q in (-1, 0, 1): ctx.new_path(); ctx.move_to(cuff[0] + q * 14 - 6, cuff[1]); ctx.line_to(cuff[0] + q * 14, cuff[1] + 24); ctx.line_to(cuff[0] + q * 14 + 6, cuff[1]); ctx.close_path(); col(pa); ctx.fill()
    # far arm + leg
    arm(shf, r["ef"], r["hf"], SKF, SHF)
    leg((hip[0] - 6, hip[1]), r["kf"], r["ff"], SKF, PAF)
    # the sack of bones on his back
    sx_, sy_ = tp(0.74, -60); wg_ = track_at("sack", tt, 0.0); wob = math.sin(tt * 13) * 10 * wg_
    ctx.save(); ctx.translate(sx_, sy_); ctx.rotate(le * 0.5 + wob * 0.01); ctx.scale(0.72, 0.72)
    ctx.new_path(); ctx.move_to(-10, -120); ctx.curve_to(-95 - wob, -90, -110, 60, -40, 110); ctx.curve_to(10, 130, 70, 100, 62, 20); ctx.curve_to(55, -60, 25, -110, 10, -120); ctx.close_path()
    g = cairo.LinearGradient(-100, 0, 70, 0); g.add_color_stop_rgb(0, 0.2, 0.16, 0.11); g.add_color_stop_rgb(0.6, 0.38, 0.31, 0.2); g.add_color_stop_rgb(1, 0.27, 0.22, 0.15)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    for q in range(5): line([(-70 + q * 25, -40 + q * 8), (-60 + q * 25, 80)], 1.5, (0.15, 0.12, 0.08), 0.5)      # burlap weave
    for q in range(3): line([(-40 + q * 8, 20 + q * 30), (30, 30 + q * 25)], 1.5, (0.15, 0.12, 0.08), 0.4)
    for (bx_, by_, ba_) in ((-12, -128, -0.5), (8, -132, 0.3)):                                # bones sticking out
        ctx.save(); ctx.translate(bx_, by_); ctx.rotate(ba_); rrect(-5, -40, 10, 40, 4); col((0.82, 0.78, 0.66)); ctx.fill()
        circle(-6, -42, 7, (0.86, 0.82, 0.7)); circle(6, -42, 7, (0.86, 0.82, 0.7)); ctx.restore()
    hd_ = track_at("sackhead", tt, 0.0)
    if hd_ > 0.01:                                                                              # a captured Chupacabra peeks out
        ctx.save(); ctx.translate(0, -120 - 70 * hd_); ctx.rotate(-0.3); ctx.scale(1.5, 1.5)
        for q in range(4): ctx.new_path(); ctx.move_to(-20 + q * 12, -20); ctx.line_to(-14 + q * 12, -48 - q * 4); ctx.line_to(-8 + q * 12, -20); ctx.close_path(); col((0.25, 0.12, 0.3)); ctx.fill()
        ctx.new_path(); ctx.save(); ctx.scale(34, 28); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0.32, 0.38, 0.3)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
        for ex_ in (-12, 12): ellipse(ex_, -4, 9, 6, (0.9, 0.1, 0.08)); ellipse(ex_, -4, 2, 5, (0.05, 0, 0))
        ctx.restore()
    ctx.new_path(); ctx.move_to(-22, -118); ctx.curve_to(-10, -108, 14, -108, 24, -118); col((0.3, 0.24, 0.15)); ctx.set_line_width(9); ctx.stroke()   # tied neck
    ctx.restore()
    # ragged shirt over a skeletal torso
    back = [tp(-0.12, -36), tp(0.3, -30), tp(0.6, -34), tp(0.85, -36), tp(1.0, -20)]
    front = [tp(1.0, 18), tp(0.8, 36), tp(0.5, 32), tp(0.2, 30), tp(-0.12, 40)]
    smooth_path(back + front)
    g = cairo.LinearGradient(*tp(0.5, -40), *tp(0.5, 42)); g.add_color_stop_rgb(0, *SHF); g.add_color_stop_rgb(0.65, *SH); g.add_color_stop_rgb(1, *tuple(v * 0.85 for v in SH))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for q in range(6):                                                                         # torn hem strips
        a_ = _lp(tp(-0.12, -36), tp(-0.12, 40), q / 5); L_ = 26 + (q * 17) % 22 + math.sin(tt * 3 + q) * 3
        ctx.new_path(); ctx.move_to(a_[0] - 7, a_[1] - 4); ctx.line_to(a_[0] + math.sin(le) * 0 + 2, a_[1] + L_); ctx.line_to(a_[0] + 7, a_[1] - 4); ctx.close_path(); col(SH); ctx.fill()
    for (t_, w_) in ((0.45, 12), (0.7, -8)):                                                    # holes showing ribs
        ellipse(*tp(t_, w_), 9, 6, (0.07, 0.06, 0.05)); line([tp(t_, w_ - 6), tp(t_, w_ + 6)], 2, SKN, 0.8)
    line([sh, tp(0.72, -50)], 7, (0.3, 0.24, 0.15))                                            # sack rope across the chest
    # neck + head under the hat
    rlimb([tp(0.92, 0), head], [15, 12], SKN, 2)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    j = r["jaw"]
    if j > 0.02:
        ctx.new_path(); ctx.move_to(6, 22); ctx.line_to(40, 16); ctx.curve_to(40, 30 + 50 * j, 18, 40 + 50 * j, 6, 30 + 40 * j); ctx.close_path()
        col((0.05, 0.02, 0.02)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
        for q in range(5): line([(10 + q * 6, 20), (11 + q * 6, 27)], 3, (0.8, 0.76, 0.62))
    ctx.new_path(); ctx.save(); ctx.scale(32, 44); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(10, 10, 4, 0, 0, 48); g.add_color_stop_rgb(0, 0.3, 0.28, 0.25); g.add_color_stop_rgb(1, 0.1, 0.09, 0.08)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    for q in range(3): line([(8 + q * 8, 26), (9 + q * 8, 34)], 2, (0.5, 0.47, 0.4), 0.7)     # gaunt cheek lines
    for (ex_, ey_, s_) in ((18, -6, 1.0), (31, -4, 0.75)):                                      # glowing eyes in the hat's shadow
        g_ = cairo.RadialGradient(ex_, ey_, 0, ex_, ey_, 14 * s_); g_.add_color_stop_rgba(0, 0.85, 0.95, 1, 0.95); g_.add_color_stop_rgba(1, 0.4, 0.7, 1, 0)
        ctx.new_path(); ctx.arc(ex_, ey_, 14 * s_, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill(); circle(ex_, ey_, 3.2 * s_, (1, 1, 1))
    HAT = (0.5, 0.42, 0.27); HATD = (0.28, 0.23, 0.14)
    ctx.new_path(); ctx.move_to(-30, -26); ctx.curve_to(-32, -70, -18, -86, 4, -86); ctx.curve_to(28, -86, 40, -70, 38, -26); ctx.close_path()   # crown
    g = cairo.LinearGradient(-30, 0, 40, 0); g.add_color_stop_rgb(0, *HATD); g.add_color_stop_rgb(0.6, *HAT); g.add_color_stop_rgb(1, *HATD)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    ctx.new_path(); ctx.rectangle(-31, -40, 70, 10); col((0.12, 0.09, 0.06)); ctx.fill()              # band
    ctx.new_path(); ctx.save(); ctx.translate(4, -28); ctx.scale(98, 17); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()   # wide brim
    g = cairo.LinearGradient(0, -45, 0, -11); g.add_color_stop_rgb(0, *HAT); g.add_color_stop_rgb(1, *HATD); ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for q in range(16):                                                                         # frayed straw
        a_ = q / 16 * 2 * math.pi; bx_, by_ = 4 + math.cos(a_) * 98, -28 + math.sin(a_) * 17
        line([(bx_, by_), (bx_ + math.cos(a_) * 9, by_ + math.sin(a_) * 4 + 2)], 1.6, HAT, 0.8)
    ctx.restore()
    # near leg + arm
    leg(hip, r["kn"], r["fn"], SKN, PA)
    arm(sh, r["en"], r["hn"], SKN, SH)
    ctx.restore()
    if al_ < 0.999:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(al_)
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.7))
    hx, hy = l_world(r, head)
    return (hx, hy - 150 * r["sc"])

# ===================================================================== CHUPACABRA (Puerto Rico, 1995 reports) — oldman rig, own look
# Reptilian biped with a row of spines down its back, big red eyes, fangs, three-clawed hands and a tail.
def _three_claws(el, h, c):
    ang = math.atan2(h[1] - el[1], h[0] - el[0])
    for k_ in (-0.4, 0.0, 0.4):
        a_ = ang + k_; tip = (h[0] + math.cos(a_ + 0.3) * 40, h[1] + math.sin(a_ + 0.3) * 40)
        rlimb([h, _lp(h, tip, 0.5), tip], [7, 5, 2], c, 1.6)
        line([tip, (tip[0] + math.cos(a_ + 1.0) * 12, tip[1] + math.sin(a_ + 1.0) * 12)], 3.5, (0.85, 0.82, 0.7))
    circle(h[0], h[1], 11, c, EDGE, 2)

def chupa(who, tt):
    r = o_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    SK = (0.33, 0.39, 0.31); SF = tuple(v * 0.7 for v in SK); BEL = (0.5, 0.52, 0.4); SP = (0.26, 0.11, 0.3)
    soft_shadow(r["x"], GROUND + 4, 80 * r["sc"], 18 * r["sc"])
    if r["emo"] in ("punch", "swing", "kick", "lunge"):
        for key in (("hn",) if r["emo"] == "punch" else ("hf",) if r["emo"] == "swing" else ("hn", "hf")):
            pts = [l_world(o_rig(who, tt - q * 0.011), o_rig(who, tt - q * 0.011)[key]) for q in range(9)]
            if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 100:
                for q in range(8): line([pts[q], pts[q + 1]], 20 * (1 - q / 8) * r["sc"], (0.95, 0.4, 0.4), 0.35 * (1 - q / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(230 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    sw_ = math.sin(tt * 3) * 18                                                                # tail
    tail = [tp(0.05, -20), (hip[0] - 90, hip[1] + 40 + sw_ * 0.3), (hip[0] - 170, hip[1] + 120 + sw_), (hip[0] - 220, hip[1] + 215 + sw_ * 1.4)]
    rlimb(tail, [26, 18, 10, 3], SF, 2.2)
    for q in range(1, 3):
        a_, b_ = tail[q], tail[q + 1]; m_ = _lp(a_, b_, 0.5)
        ctx.new_path(); ctx.move_to(m_[0] - 8, m_[1]); ctx.line_to(m_[0] - 16, m_[1] - 22); ctx.line_to(m_[0] + 6, m_[1] - 4); ctx.close_path(); col(SP); ctx.fill()
    rlimb([shf, r["ef"], r["hf"]], [17, 12, 8], SF, 2); _three_claws(r["ef"], r["hf"], SF)
    def cleg(h_, k_, f_, c):
        ank = (f_[0] - 4, f_[1] - 26)
        rlimb([h_, k_, ank], [30, 18, 11], c, 2.2)
        for q in (-0.35, 0.0, 0.35):
            tip = (ank[0] + math.cos(q) * 40, ank[1] + 24 + math.sin(q) * 4); rlimb([ank, tip], [9, 3], c, 1.6)
    cleg((hip[0] - 8, hip[1]), r["kf"], r["ff"], SF)
    back = [tp(0.0, -30), tp(0.35, -34), tp(0.7, -40), tp(1.02, -20)]
    front = [tp(1.0, 18), tp(0.75, 30), tp(0.4, 28), tp(0.05, 30)]
    smooth_path(back + front)
    g = cairo.LinearGradient(*tp(0.5, -44), *tp(0.5, 32)); g.add_color_stop_rgb(0, *SF); g.add_color_stop_rgb(0.55, *SK); g.add_color_stop_rgb(1, *BEL)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for q in range(10):                                                                        # scales
        c_ = tp(0.1 + (q % 5) * 0.18, -18 + (q // 5) * 22); arc_line(c_[0], c_[1], 6, 0.2, 2.9, 1.4, tuple(v * 0.6 for v in SK))
    for q in range(8):                                                                         # spines down the back, quivering
        b_ = tp(0.08 + q * 0.13, -32 - 6 * math.sin(q / 7 * math.pi)); L_ = 30 + 18 * math.sin(q / 7 * math.pi) + math.sin(tt * 11 + q) * 3
        tip = (b_[0] - ux * L_ - uy * 10, b_[1] - uy * L_ + ux * 10)
        ctx.new_path(); ctx.move_to(b_[0] - uy * 8, b_[1] + ux * 8); ctx.line_to(*tip); ctx.line_to(b_[0] + uy * 8, b_[1] - ux * 8); ctx.close_path()
        col(SP); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.5); ctx.stroke()
    rlimb([tp(0.92, 0), head], [20, 16], SK, 2)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"] + 0.15)
    j = r["jaw"]
    for q in range(4):                                                                         # head crest spines
        ctx.new_path(); ctx.move_to(-30 + q * 12, -26 + q * 3); ctx.line_to(-44 + q * 10, -58 + q * 6); ctx.line_to(-18 + q * 12, -28 + q * 2); ctx.close_path(); col(SP); ctx.fill()
    ctx.new_path(); ctx.move_to(-30, 0); ctx.curve_to(-30, -36, 10, -40, 34, -18); ctx.curve_to(52, -6, 56, 10, 48, 20); ctx.curve_to(30, 34, -20, 34, -30, 0); ctx.close_path()
    g = cairo.RadialGradient(0, -14, 4, 6, 0, 56); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.25) for v in SK)); g.add_color_stop_rgb(1, *SF); ctx.set_source(g); ctx.fill_preserve()
    col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    ctx.save(); ctx.translate(16, -12); ctx.rotate(-0.35)                                       # huge red almond eye
    g_ = cairo.RadialGradient(0, 0, 2, 0, 0, 30); g_.add_color_stop_rgba(0, 1, 0.2, 0.1, 0.6); g_.add_color_stop_rgba(1, 1, 0, 0, 0)
    ctx.new_path(); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.set_source(g_); ctx.fill()
    ctx.new_path(); ctx.save(); ctx.scale(19, 10); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col((0.85, 0.08, 0.05)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
    ellipse(2, 0, 2.5, 8, (0.05, 0, 0)); circle(-6, -3, 2.5, (1, 0.8, 0.7), a=0.8); ctx.restore()
    line([(44, 2), (48, 4)], 2.5, (0.05, 0.03, 0.03))                                           # nostril
    dj = 30 * j                                                                                # fanged mouth
    ctx.new_path(); ctx.move_to(4, 18); ctx.curve_to(20, 20, 36, 16, 46, 14); ctx.curve_to(42, 22 + dj, 26, 28 + dj, 8, 24 + dj * 0.8); ctx.close_path()
    col((0.25, 0.03, 0.05) if j > 0.05 else (0.06, 0.03, 0.03)); ctx.fill()
    for q in range(5):
        bx_ = 10 + q * 7.5; ctx.new_path(); ctx.move_to(bx_ - 2.5, 18 - q * 0.5); ctx.line_to(bx_, 26 + (4 if q in (0, 3) else 0) - q * 0.5); ctx.line_to(bx_ + 2.5, 18 - q * 0.5); ctx.close_path(); col((0.95, 0.92, 0.85)); ctx.fill()
    ctx.restore()
    cleg(hip, r["kn"], r["fn"], SK)
    rlimb([sh, r["en"], r["hn"]], [19, 14, 9], SK, 2); _three_claws(r["en"], r["hn"], SK)
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.6))
    hx, hy = l_world(r, head)
    return (hx, hy - 110 * r["sc"])

# ===================================================================== MOUNTAIN PEAK IN A STORM (scene "peak")
def _karst(x, base, w, h, c, seed):
    rnd = random.Random(seed)
    ctx.new_path(); ctx.move_to(x - w / 2, base)
    ctx.curve_to(x - w * 0.45, base - h * 0.5, x - w * 0.3 + rnd.uniform(-10, 10), base - h * 0.95, x - w * 0.05, base - h)
    ctx.curve_to(x + w * 0.2, base - h * 1.02, x + w * 0.35, base - h * 0.6, x + w / 2, base); ctx.close_path(); col(c); ctx.fill()
    for k_ in range(2):                                                                            # pine tufts on top
        px_ = x - w * 0.1 + k_ * w * 0.15
        ellipse(px_, base - h - 4, w * 0.08, 10, c)

def draw_peak(tt):
    fl_ = track_at("skyflash", tt, 0.0)
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -300, 0, 1300)
    g.add_color_stop_rgb(0, 0.05 + 0.3 * fl_, 0.05 + 0.3 * fl_, 0.1 + 0.35 * fl_); g.add_color_stop_rgb(0.6, 0.18 + 0.3 * fl_, 0.14 + 0.3 * fl_, 0.24 + 0.3 * fl_)
    g.add_color_stop_rgb(1, 0.5, 0.3, 0.25); ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(820, 1150, 20, 820, 1150, 700); g.add_color_stop_rgba(0, 1, 0.55, 0.25, 0.55); g.add_color_stop_rgba(1, 1, 0.4, 0.2, 0)   # sunset glow low behind the storm
    ctx.new_path(); ctx.arc(820, 1150, 700, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for (cy_, sp_, dk_, n_) in ((80, 12, 0.07, 7), (330, 20, 0.1, 6), (560, 30, 0.14, 6)):        # rolling storm clouds
        for k_ in range(n_):
            x_ = (k_ * (W + 1200) / n_ + tt * sp_) % (W + 1600) - 800; r_ = 230 + (k_ * 53) % 120
            ctx.save(); ctx.translate(x_, cy_ + math.sin(k_ * 2.1) * 50); ctx.scale(1.6, 0.55); ctx.new_path(); ctx.arc(0, 0, r_, 0, 2 * math.pi); ctx.restore()
            c_ = (dk_ + 0.25 * fl_, dk_ + 0.25 * fl_, dk_ * 1.5 + 0.3 * fl_); col(c_, 0.85); ctx.fill()
    for (x_, h_, w_, c_) in ((-420, 520, 260, (0.17, 0.14, 0.2)), (-130, 380, 200, (0.2, 0.16, 0.22)), (1180, 560, 300, (0.17, 0.14, 0.2)),
                             (1450, 420, 220, (0.2, 0.16, 0.22)), (300, 250, 160, (0.24, 0.19, 0.25)), (900, 300, 170, (0.24, 0.19, 0.25))):
        _karst(x_, 1300, w_, h_, c_, int(x_))
    SEA = 1260                                                                                     # sea of clouds below the peak
    for k_ in range(3):
        y_ = SEA + k_ * 45
        for j_ in range(-3, 9):
            x_ = j_ * 260 + (tt * (8 + k_ * 5)) % 260 - 200
            ctx.save(); ctx.translate(x_, y_ + math.sin(j_ * 1.7 + k_) * 12); ctx.scale(1.7, 0.6); ctx.new_path(); ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.restore()
            v_ = 0.55 + k_ * 0.08; col((v_ + 0.2 * fl_, v_ * 0.8 + 0.2 * fl_, v_ * 0.85 + 0.2 * fl_), 0.9); ctx.fill()
    TOP = 1420                                                                                     # rocky summit plateau
    ctx.new_path(); ctx.move_to(-900, TOP + 30); ctx.curve_to(-300, TOP - 10, 200, TOP + 5, 540, TOP)
    ctx.curve_to(900, TOP - 5, 1300, TOP + 15, W + 900, TOP + 40); ctx.line_to(W + 900, H + 900); ctx.line_to(-900, H + 900); ctx.close_path()
    g = cairo.LinearGradient(0, TOP, 0, H); g.add_color_stop_rgb(0, 0.36 + 0.2 * fl_, 0.32 + 0.2 * fl_, 0.33 + 0.2 * fl_); g.add_color_stop_rgb(0.25, 0.2, 0.18, 0.2); g.add_color_stop_rgb(1, 0.1, 0.09, 0.1)
    ctx.set_source(g); ctx.fill()
    rnd = random.Random(8)
    for _ in range(26):                                                                            # cracks + stones
        x_, y_ = rnd.uniform(-600, W + 600), rnd.uniform(TOP + 20, H)
        line([(x_, y_), (x_ + rnd.uniform(-60, 60), y_ + rnd.uniform(10, 40)), (x_ + rnd.uniform(-90, 90), y_ + rnd.uniform(30, 70))], 2.2, (0.06, 0.05, 0.06), 0.6)
        ellipse(x_ + 40, y_ - 6, rnd.uniform(8, 22), rnd.uniform(5, 10), (0.3, 0.27, 0.28), (0.08, 0.07, 0.08), 1.5)
    for (px_, h_, br_) in ((-60, 420, 0.0), (1150, 300, 0.3)):                                     # broken ancient stone pillars
        ctx.save(); ctx.translate(px_, TOP + 30); ctx.rotate(br_ * 0.15)
        ctx.new_path(); ctx.move_to(-48, 0); ctx.line_to(-44, -h_); ctx.line_to(-10, -h_ - 30); ctx.line_to(20, -h_ + 10); ctx.line_to(44, -h_ - 15); ctx.line_to(48, 0); ctx.close_path()
        g = cairo.LinearGradient(-48, 0, 48, 0); g.add_color_stop_rgb(0, 0.15, 0.13, 0.15); g.add_color_stop_rgb(0.6, 0.38, 0.34, 0.35); g.add_color_stop_rgb(1, 0.2, 0.18, 0.2)
        ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.5); ctx.stroke()
        for k_ in range(int(h_ / 70)): line([(-46, -k_ * 70 - 40), (46, -k_ * 70 - 40)], 2, (0.08, 0.07, 0.08), 0.6)
        ctx.restore()
    for k_ in range(40):                                                                           # wind-blown dust + leaves
        x_ = (k_ * 211 + tt * (180 + k_ * 7)) % (W + 600) - 300; y_ = 700 + (k_ * 137) % 900 + math.sin(tt * 2 + k_) * 30
        line([(x_, y_), (x_ - 18, y_ + 2)], 2, (0.85, 0.75, 0.6), 0.35)
    if fl_ > 0.01:
        ctx.rectangle(-900, -900, W + 1800, H + 1800); col((0.85, 0.9, 1.0), 0.12 * fl_); ctx.fill()

# ===================================================================== FLOWER-FRUIT MOUNTAIN (scene "falls"): waterfall, cliffs, peach trees
def _peach_tree(x, base, s_, tt):
    rlimb([(x, base), (x + 10 * s_, base - 120 * s_), (x - 20 * s_, base - 220 * s_)], [26 * s_, 20 * s_, 14 * s_], (0.3, 0.2, 0.14), 2)
    rlimb([(x + 10 * s_, base - 120 * s_), (x + 80 * s_, base - 190 * s_)], [16 * s_, 10 * s_], (0.3, 0.2, 0.14), 2)
    rnd = random.Random(int(x))
    for k_ in range(14):
        cx_, cy_ = x + rnd.uniform(-120, 130) * s_, base - rnd.uniform(170, 300) * s_
        circle(cx_, cy_, rnd.uniform(40, 60) * s_, (0.25 + rnd.uniform(0, 0.08), 0.42 + rnd.uniform(0, 0.1), 0.2), a=0.95)
    for k_ in range(10):
        cx_, cy_ = x + rnd.uniform(-110, 120) * s_, base - rnd.uniform(160, 290) * s_
        circle(cx_, cy_, rnd.uniform(26, 40) * s_, (0.98, 0.7, 0.78), a=0.9)                    # blossoms
    for k_ in range(5):
        cx_, cy_ = x + rnd.uniform(-90, 100) * s_, base - rnd.uniform(160, 260) * s_
        circle(cx_, cy_, 12 * s_, (1, 0.6, 0.45), EDGE, 1.5); circle(cx_ - 3 * s_, cy_ - 4 * s_, 4 * s_, (1, 0.85, 0.75))   # peaches

def draw_falls(tt):
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -300, 0, 1300); g.add_color_stop_rgb(0, 0.35, 0.55, 0.85); g.add_color_stop_rgb(0.6, 0.95, 0.75, 0.55); g.add_color_stop_rgb(1, 1, 0.85, 0.6)
    ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(300, 700, 20, 300, 700, 600); g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.8); g.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
    ctx.new_path(); ctx.arc(300, 700, 600, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for (cx_, cy_, sp_) in ((200, 250, 10), (800, 400, 7), (-200, 500, 12)):
        x_ = (cx_ + tt * sp_ + 900) % (W + 1800) - 900
        for q in range(4): circle(x_ + q * 70, cy_ + math.sin(q) * 15, 60 - q * 6, (1, 0.97, 0.92), a=0.8)
    for (x_, h_, w_, c_) in ((-300, 560, 280, (0.55, 0.6, 0.7)), (40, 420, 220, (0.6, 0.65, 0.74)), (1250, 600, 300, (0.55, 0.6, 0.7)), (1500, 400, 220, (0.6, 0.65, 0.74))):
        _karst(x_, 1300, w_, h_, c_, int(x_))
    CL = (0.42, 0.36, 0.3); CLD = (0.25, 0.21, 0.18)                                              # big cliff with the waterfall
    ctx.new_path(); ctx.move_to(250, 1420); ctx.curve_to(260, 1000, 330, 520, 470, 420); ctx.line_to(760, 400); ctx.curve_to(900, 520, 980, 1000, 1000, 1420); ctx.close_path()
    g = cairo.LinearGradient(250, 0, 1000, 0); g.add_color_stop_rgb(0, *CLD); g.add_color_stop_rgb(0.5, *CL); g.add_color_stop_rgb(1, *CLD); ctx.set_source(g); ctx.fill()
    for q in range(8): line([(300 + q * 90, 560 + (q % 3) * 120), (320 + q * 85, 1380)], 3, CLD, 0.5)
    wx0, wx1 = 520, 720                                                                           # the water curtain
    g = cairo.LinearGradient(wx0, 0, wx1, 0); g.add_color_stop_rgba(0, 0.75, 0.88, 1, 0.85); g.add_color_stop_rgba(0.5, 0.95, 0.98, 1, 0.95); g.add_color_stop_rgba(1, 0.7, 0.85, 1, 0.85)
    ctx.new_path(); ctx.move_to(wx0, 410); ctx.line_to(wx1, 405); ctx.line_to(wx1 + 30, 1400); ctx.line_to(wx0 - 30, 1400); ctx.close_path(); ctx.set_source(g); ctx.fill()
    for q in range(14):
        x_ = wx0 + q * 15 - 5; o_ = (tt * 700 + q * 137) % 300
        for y_ in range(int(410 + o_ - 300), 1400, 300): line([(x_, max(410, y_)), (x_ + 3, min(1400, y_ + 160))], 3, (1, 1, 1), 0.55)
    for q in range(10):                                                                           # mist at the base
        x_ = 450 + q * 40 + math.sin(tt * 2 + q) * 20; r_ = 80 + 25 * math.sin(tt * 3 + q * 2)
        circle(x_, 1380 + math.sin(q) * 20, r_, (1, 1, 1), a=0.35)
    for (x_, b_, s_) in ((-40, 1440, 1.6), (1100, 1440, 1.5), (180, 1430, 1.0), (930, 1430, 0.95)):
        _peach_tree(x_, b_, s_, tt)
    TOP = 1420
    ctx.new_path(); ctx.move_to(-900, TOP + 20); ctx.curve_to(-200, TOP - 10, 300, TOP + 5, 540, TOP); ctx.curve_to(900, TOP - 5, 1300, TOP + 10, W + 900, TOP + 30)
    ctx.line_to(W + 900, H + 900); ctx.line_to(-900, H + 900); ctx.close_path()
    g = cairo.LinearGradient(0, TOP, 0, H); g.add_color_stop_rgb(0, 0.45, 0.58, 0.3); g.add_color_stop_rgb(0.2, 0.42, 0.4, 0.32); g.add_color_stop_rgb(1, 0.22, 0.2, 0.17)
    ctx.set_source(g); ctx.fill()
    rnd = random.Random(4)
    for _ in range(60):
        x_, y_ = rnd.uniform(-600, W + 600), rnd.uniform(TOP + 5, TOP + 60)
        for b_ in (-1, 0, 1): line([(x_ + b_ * 5, y_), (x_ + b_ * 10 + math.sin(tt * 2 + x_) * 4, y_ - rnd.uniform(14, 30))], 2.5, (0.3, 0.5, 0.2), 0.9)
    for _ in range(20):
        x_, y_ = rnd.uniform(-600, W + 600), rnd.uniform(TOP + 60, H)
        ellipse(x_, y_, rnd.uniform(10, 26), rnd.uniform(5, 11), (0.5, 0.46, 0.4), (0.2, 0.18, 0.15), 1.5)
    for k_ in range(18):                                                                          # falling petals
        x_ = (k_ * 191 + tt * 40) % (W + 400) - 200; y_ = (k_ * 263 + tt * 90) % 1500 + 200
        ellipse(x_ + math.sin(tt * 3 + k_) * 20, y_, 6, 3.5, (1, 0.75, 0.82), a=0.85)

# ===================================================================== MEXICAN VILLAGE RIVER AT NIGHT (scene "river")
def draw_river(tt):
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -300, 0, 1250); g.add_color_stop_rgb(0, 0.01, 0.02, 0.06); g.add_color_stop_rgb(0.7, 0.05, 0.08, 0.17); g.add_color_stop_rgb(1, 0.1, 0.14, 0.24)
    ctx.set_source(g); ctx.fill()
    rnd = random.Random(31)
    for _ in range(120):
        x_, y_ = rnd.uniform(-800, W + 800), rnd.uniform(-600, 1000); tw_ = 0.5 + 0.5 * math.sin(tt * rnd.uniform(1, 3) + rnd.uniform(0, 6))
        circle(x_, y_, rnd.uniform(0.8, 2.2), (0.9, 0.92, 1), a=0.2 + 0.6 * tw_)
    mx, my = 300, 330
    g = cairo.RadialGradient(mx, my, 30, mx, my, 450); g.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.3); g.add_color_stop_rgba(1, 0.5, 0.6, 0.9, 0)
    ctx.new_path(); ctx.arc(mx, my, 450, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.arc(mx, my, 85, 0, 2 * math.pi); g = cairo.RadialGradient(mx - 20, my - 20, 5, mx, my, 90); g.add_color_stop_rgb(0, 0.98, 0.98, 0.95); g.add_color_stop_rgb(1, 0.78, 0.8, 0.85); ctx.set_source(g); ctx.fill()
    HZ = 1230; DK = (0.03, 0.04, 0.07)
    ctx.new_path(); ctx.move_to(-900, HZ); ctx.curve_to(-300, HZ - 80, 300, HZ - 30, 700, HZ - 90); ctx.curve_to(1000, HZ - 130, 1400, HZ - 60, W + 900, HZ - 40); ctx.line_to(W + 900, HZ + 60); ctx.line_to(-900, HZ + 60); ctx.close_path(); col((0.05, 0.06, 0.1)); ctx.fill()   # hills
    for (x_, w_, h_, lit) in ((-120, 150, 90, True), (60, 120, 70, False), (720, 160, 95, True), (900, 130, 80, True), (1060, 140, 70, False)):   # adobe houses
        ctx.rectangle(x_, HZ - h_, w_, h_ + 10); col((0.16, 0.12, 0.12)); ctx.fill()
        ctx.rectangle(x_ - 8, HZ - h_ - 10, w_ + 16, 12); col((0.24, 0.12, 0.1)); ctx.fill()
        if lit:
            fl_ = 0.85 + 0.15 * math.sin(tt * 7 + x_)
            g = cairo.RadialGradient(x_ + w_ * 0.5, HZ - h_ * 0.5, 2, x_ + w_ * 0.5, HZ - h_ * 0.5, 70); g.add_color_stop_rgba(0, 1, 0.7, 0.3, 0.45 * fl_); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
            ctx.new_path(); ctx.arc(x_ + w_ * 0.5, HZ - h_ * 0.5, 70, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
            ctx.rectangle(x_ + w_ * 0.5 - 12, HZ - h_ * 0.62, 24, 22); col((1, 0.75, 0.35), fl_); ctx.fill()
    ctx.rectangle(560, HZ - 260, 70, 270); col((0.12, 0.1, 0.11)); ctx.fill()                                   # church bell tower
    ctx.new_path(); ctx.arc(595, HZ - 260, 35, math.pi, 0); col((0.12, 0.1, 0.11)); ctx.fill(); line([(595, HZ - 300), (595, HZ - 340)], 5, (0.12, 0.1, 0.11)); line([(580, HZ - 325), (610, HZ - 325)], 5, (0.12, 0.1, 0.11))
    ctx.new_path(); ctx.arc(595, HZ - 200, 16, math.pi, 0); ctx.line_to(611, HZ - 175); ctx.line_to(579, HZ - 175); ctx.close_path(); col((0.9, 0.7, 0.35), 0.7); ctx.fill()
    for (x_, h_) in ((-380, 420), (1250, 460), (380, 300)):                                                    # weeping willows
        line([(x_, HZ + 40), (x_ + 10, HZ - h_ * 0.6)], 26, DK)
        for k_ in range(22):
            a_ = k_ / 21; sx_ = x_ + (a_ - 0.5) * h_ * 0.9; sw_ = math.sin(tt * 1.2 + k_) * 10
            ctx.new_path(); ctx.move_to(x_ + 10, HZ - h_ * 0.75); ctx.curve_to(sx_, HZ - h_, sx_ + sw_, HZ - h_ * 0.4, sx_ + sw_ * 1.5, HZ - h_ * 0.05 + (k_ % 4) * 20)
            col(DK, 0.9); ctx.set_line_width(7); ctx.stroke()
    BY = 1330                                                                                              # old stone bridge on the left
    ctx.new_path(); ctx.move_to(-500, BY - 200); ctx.line_to(260, BY - 200); ctx.line_to(260, BY + 60); ctx.line_to(200, BY + 60)
    ctx.curve_to(190, BY - 60, 40, BY - 110, -60, BY - 110); ctx.curve_to(-160, BY - 110, -300, BY - 60, -310, BY + 60); ctx.line_to(-500, BY + 60); ctx.close_path()
    g = cairo.LinearGradient(0, BY - 200, 0, BY + 60); g.add_color_stop_rgb(0, 0.22, 0.2, 0.22); g.add_color_stop_rgb(1, 0.1, 0.09, 0.1); ctx.set_source(g); ctx.fill()
    for k_ in range(9): line([(-480 + k_ * 85, BY - 200), (-480 + k_ * 85, BY - 160)], 2, (0.08, 0.07, 0.08), 0.7)
    line([(-500, BY - 160), (260, BY - 160)], 2, (0.08, 0.07, 0.08), 0.7)
    ctx.new_path(); ctx.move_to(200, BY + 60); ctx.curve_to(190, BY - 60, 40, BY - 110, -60, BY - 110); ctx.curve_to(-160, BY - 110, -300, BY - 60, -310, BY + 60); ctx.close_path(); col((0, 0, 0.01), 0.85); ctx.fill()   # dark arch
    WY = 1360                                                                                              # the river (they stand in shallow water)
    ctx.rectangle(-900, WY, W + 1800, H + 900)
    g = cairo.LinearGradient(0, WY, 0, H); g.add_color_stop_rgb(0, 0.08, 0.13, 0.22); g.add_color_stop_rgb(0.4, 0.04, 0.07, 0.13); g.add_color_stop_rgb(1, 0.02, 0.03, 0.06)
    ctx.set_source(g); ctx.fill()
    for k_ in range(26):                                                                                  # moon reflection
        y_ = WY + 10 + k_ * 22; w_ = 40 + k_ * 6 + math.sin(tt * 3 + k_) * 15; x_ = mx + math.sin(tt * 1.5 + k_ * 0.7) * 12
        line([(x_ - w_, y_), (x_ + w_, y_)], 4, (0.8, 0.85, 1), 0.35 * (1 - k_ / 26))
    for k_ in range(30):                                                                                  # ripples
        x_ = (k_ * 157 + tt * 25) % (W + 600) - 300; y_ = WY + 30 + (k_ * 71) % 500
        line([(x_, y_), (x_ + 40 + (k_ % 3) * 20, y_)], 2, (0.6, 0.7, 0.9), 0.25)
    rnd = random.Random(9)
    for _ in range(26):                                                                                   # reeds at the edges
        x_ = rnd.choice([rnd.uniform(-500, 60), rnd.uniform(1020, W + 500)]); y_ = rnd.uniform(WY + 40, H); h_ = rnd.uniform(80, 180)
        sw_ = math.sin(tt * 1.5 + x_ * 0.02) * 10
        for b_ in (-1, 0, 1): line([(x_ + b_ * 7, y_), (x_ + b_ * 16 + sw_, y_ - h_ + abs(b_) * 30)], 3, (0.06, 0.1, 0.08))
        ellipse(x_ + sw_, y_ - h_ + 14, 5, 16, (0.15, 0.1, 0.06))
    for k_ in range(3):                                                                                   # mist on the water
        y_ = WY + k_ * 90; x_ = (tt * (12 + k_ * 5)) % 900
        for j_ in range(-2, 4):
            cx_ = j_ * 900 + x_ - 450
            g = cairo.RadialGradient(cx_, y_, 10, cx_, y_, 500); g.add_color_stop_rgba(0, 0.6, 0.7, 0.85, 0.14); g.add_color_stop_rgba(1, 0.6, 0.7, 0.85, 0)
            ctx.save(); ctx.translate(cx_, y_); ctx.scale(1, 0.2); ctx.translate(-cx_, -y_); ctx.new_path(); ctx.arc(cx_, y_, 500, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def _ripples(x, y, sc, tt):
    for q in range(3):
        k_ = ((tt * 0.8 + q / 3) % 1)
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.22); ctx.new_path(); ctx.arc(0, 0, (60 + 260 * k_) * sc, 0, 2 * math.pi); ctx.restore()
        col((0.75, 0.82, 1), 0.5 * (1 - k_)); ctx.set_line_width(3); ctx.stroke()

# ===================================================================== LA LLORONA (Mexican legend) — our design
# A weeping ghost in a long white dress with long black hair, floating over rivers. Emotions: normal (weeps, hands to face),
# float (arms down), scream (wail shockwave), reveal (lifts her face: hollow eyes), reach, drag (pulls down), hit (flickers),
# dash. Tracks: "lift_<who>", "ghost_<who>" (alpha).
LL = dict(lean=0.0, nk=0.4, hn=(46, -572), hf=(24, -566), jaw=0.0, hollow=0.0, hair=0.0)
def ll_pose(who, emo, t, tt):
    if emo == "float": p = dict(LL, nk=0.15, hn=(40, -300), hf=(-20, -305))
    elif emo == "scream":
        p = _keys([(0, dict(LL, nk=0.15, hn=(40, -300), hf=(-20, -305))), (0.25, dict(LL, lean=-0.12, nk=-0.45, hn=(-130, -650), hf=(-170, -610), jaw=1.0, hollow=1.0, hair=1.0))], t)
    elif emo == "reveal": p = _keys([(0, LL), (0.5, dict(LL, nk=-0.1, hn=(60, -330), hf=(10, -320), hollow=1.0))], t)
    elif emo == "reach": p = dict(LL, lean=0.18, nk=-0.05, hn=(250, -470), hf=(215, -450), jaw=0.6, hollow=1.0, hair=0.6)
    elif emo == "drag": p = dict(LL, lean=0.32, nk=0.1, hn=(200, -190), hf=(165, -175), jaw=0.4, hollow=1.0, hair=0.8)
    elif emo == "hit": p = _keys([(0, dict(LL, nk=0.15, hn=(40, -300), hf=(-20, -305), hollow=1.0)), (0.08, dict(LL, lean=-0.35, nk=-0.2, hn=(-60, -420), hf=(-100, -380), hollow=1.0, hair=1.0)), (0.5, dict(LL, nk=0.1, hn=(60, -330), hf=(10, -320), hollow=1.0))], t)
    elif emo == "dash": p = dict(LL, lean=0.5, nk=0.0, hn=(-120, -380), hf=(-160, -360), hollow=1.0, hair=1.0)
    else: p = dict(LL)
    return p

def llorona(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt); lk = CAST[who]["look"]
    if x < -600 or x > W + 600: return None
    al_ = track_at("ghost_" + who, tt, 1.0)
    if al_ <= 0.01: return None
    p = _prev_blend(who, tt, emo, since, ll_pose, 0.15)
    f = face_of(who, tt, CAST[who].get("facing", 1)); sc = lk.get("scale", 1.0)
    bob = math.sin(tt * 1.6) * 14; lift = 70 + bob + track_at("lift_" + who, tt, 0.0)
    if emo == "hit" and tt - since < 0.4: al_ *= 0.55 + 0.45 * (math.sin(tt * 70) > 0)
    yb = GROUND - lift * sc
    g = cairo.RadialGradient(x, yb - 330 * sc, 20, x, yb - 330 * sc, 520 * sc); g.add_color_stop_rgba(0, 0.7, 0.85, 1, 0.22 * al_); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
    ctx.new_path(); ctx.arc(x, yb - 330 * sc, 520 * sc, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    if emo == "scream" and tt - since > 0.2:                                                     # wail shockwave
        for q in range(3):
            k_ = ((tt - since) * 1.2 + q / 3) % 1
            ctx.new_path(); ctx.arc(x + f * 40 * sc, yb - 580 * sc, (80 + 700 * k_) * sc, 0, 2 * math.pi); col((0.8, 0.9, 1), 0.45 * (1 - k_)); ctx.set_line_width(10 * (1 - k_) + 2); ctx.stroke()
    ctx.push_group()
    ctx.save(); ctx.translate(x, yb); ctx.scale(f * sc, sc); ctx.rotate(p["lean"] * 0.35)
    sw_ = math.sin(tt * 2.4) * 18; hr_ = p["hair"]
    head = (10 + math.sin(p["nk"]) * 30, -580); sh = (20, -505); shf = (-10, -508)
    hair = [(head[0] - 30, head[1] - 30), (head[0] + 20, head[1] - 45), (head[0] + 30, head[1]), (head[0] - 10, head[1] + 40), (-40 - 60 * hr_ + sw_, -300 - 120 * hr_), (-90 - 120 * hr_ + sw_ * 1.5, -250 - 200 * hr_), (-60, -470)]
    smooth_path(hair); col((0.03, 0.03, 0.04)); ctx.fill()                                      # long black hair behind
    def arm(s_, h_, c_):
        e_, h2 = _ik(s_, h_, 128, 118, -1)
        rlimb([s_, e_, h2], [22, 17, 13], c_, 1.4, (0.55, 0.62, 0.75))
        ellipse(h2[0], h2[1], 12, 9, (0.85, 0.88, 0.92), (0.4, 0.45, 0.55), 1.5)
        for k_ in (-0.4, 0.0, 0.4):                                                               # long thin fingers
            a_ = math.atan2(h2[1] - e_[1], h2[0] - e_[0]) + k_; line([h2, (h2[0] + math.cos(a_) * 34, h2[1] + math.sin(a_) * 34)], 4, (0.82, 0.86, 0.9))
    arm(shf, p["hf"], (0.82, 0.85, 0.92))
    hem = [(-150 + 30 * math.sin(tt * 3 + q) + q * 50, 10 + 26 * math.sin(tt * 4 + q * 1.7)) for q in range(7)]   # flowing dress, fading at the hem
    ctx.new_path(); ctx.move_to(-40, -510); ctx.curve_to(-70, -400, -110 + sw_, -200, hem[0][0] + sw_, hem[0][1])
    for (hx_, hy_) in hem[1:]: ctx.line_to(hx_ + sw_ * 0.5, hy_ + (30 if int(hx_) % 2 else 0))
    ctx.curve_to(150 + sw_, -200, 90, -400, 50, -510); ctx.close_path()
    g = cairo.LinearGradient(0, -520, 0, 40); g.add_color_stop_rgba(0, 0.97, 0.98, 1, 1); g.add_color_stop_rgba(0.55, 0.85, 0.9, 0.98, 0.95); g.add_color_stop_rgba(1, 0.7, 0.8, 0.95, 0.0)
    ctx.set_source(g); ctx.fill()
    for q in range(5): line([(-30 + q * 18, -480), (-70 + q * 45 + sw_ * 0.6, -60)], 2, (0.65, 0.72, 0.85), 0.45)  # folds
    rlimb([(10, -510), head], [22, 18], (0.86, 0.89, 0.93), 1.5, (0.5, 0.56, 0.68))
    ctx.save(); ctx.translate(*head); ctx.rotate(p["nk"])
    ctx.new_path(); ctx.save(); ctx.scale(30, 40); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(10, -8, 3, 4, 0, 44); g.add_color_stop_rgb(0, 0.95, 0.97, 1); g.add_color_stop_rgb(1, 0.68, 0.74, 0.84); ctx.set_source(g); ctx.fill_preserve()
    col((0.4, 0.45, 0.55)); ctx.set_line_width(2); ctx.stroke()
    ho = p["hollow"]; j = p["jaw"]
    for (ex_, s_) in ((14, 1.0), (27, 0.7)):
        if ho > 0.5:
            ellipse(ex_, -6, 8 * s_, 10 * s_, (0.02, 0.02, 0.03)); circle(ex_ + 1, -6, 2 * s_, (0.85, 0.95, 1))
        else:
            arc_line(ex_, -6, 6 * s_, 0.3, 2.8, 2, (0.2, 0.22, 0.28))                              # closed, crying
            line([(ex_, -2), (ex_ - 2, 26), (ex_ + 1, 40)], 3, (0.2, 0.25, 0.35), 0.6)               # tear streaks
    if j > 0.05: ellipse(22, 22, 6 * s_ + 3, 4 + 14 * j, (0.02, 0.02, 0.03))
    else: arc_line(22, 26, 7, 3.4, 6.0, 2, (0.3, 0.32, 0.4))
    ctx.new_path(); ctx.move_to(-34, -20); ctx.curve_to(-30, -52, 20, -56, 32, -30); ctx.curve_to(10, -40, -10, -30, -20, 10); ctx.close_path(); col((0.03, 0.03, 0.04)); ctx.fill()   # hair on her face
    ctx.restore()
    ctx.new_path(); ctx.move_to(head[0] - 40, head[1] - 30); ctx.curve_to(head[0] - 10, head[1] - 70, head[0] + 40, head[1] - 60, head[0] + 46, head[1] - 20)   # white veil
    ctx.curve_to(head[0] + 20, head[1] + 10, -80 + sw_, -350, -110 + sw_, -300); ctx.close_path(); col((0.95, 0.97, 1), 0.45); ctx.fill()
    arm(sh, p["hn"], (0.93, 0.95, 0.99))
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(0.92 * al_)
    def wpt(q): 
        c_, s_ = math.cos(p["lean"] * 0.35), math.sin(p["lean"] * 0.35)
        return (x + f * sc * (q[0] * c_ - q[1] * s_), yb + sc * (q[0] * s_ + q[1] * c_))
    HITPTS[who] = wpt((0, -380))
    hx, hy = wpt(head)
    return (hx, hy - 140 * sc)

# ===================================================================== EL CUCUY (bogeyman legend) — oldman rig, shaggy shadow monster
# Big hunched shaggy black-furred creature with glowing red eyes, a wide fanged grin and long clawed arms. Tracks:
# "shade_<who>" (melts into shadow: alpha), "sink_<who>" (pulled down into the water, rig units).
def cucuy(who, tt):
    r = o_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    al_ = track_at("shade_" + who, tt, 1.0); sk_ = track_at("sink_" + who, tt, 0.0)
    if al_ <= 0.01: return None
    FUR = (0.1, 0.08, 0.08); FURL = (0.2, 0.16, 0.15)
    if sk_ < 10: soft_shadow(r["x"], GROUND + 4, 110 * r["sc"], 20 * r["sc"])
    else: _ripples(r["x"], GROUND - 10, r["sc"], tt)
    ctx.push_group()
    ctx.save()
    if sk_ > 0: ctx.rectangle(-3000, -3000, W + 6000, GROUND + 3000); ctx.clip()
    ctx.translate(r["x"], GROUND + r["dy"] + sk_ * r["sc"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(230 * math.sin(r["rot"]), -r["lift"]); ctx.rotate(-r["rot"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    def furlimb(pts, ws, c):
        rlimb(pts, ws, c, 2)
        for a_, b_ in zip(pts, pts[1:]):
            for q in range(5):
                m_ = _lp(a_, b_, (q + 0.5) / 5); an_ = math.atan2(b_[1] - a_[1], b_[0] - a_[0]) + 2.2 + math.sin(tt * 4 + q) * 0.2
                line([m_, (m_[0] + math.cos(an_) * 22, m_[1] + math.sin(an_) * 22)], 4, c)
    furlimb([shf, r["ef"], r["hf"]], [30, 24, 18], tuple(v * 0.7 for v in FUR)); _claw_hand(r["ef"], r["hf"], (0.12, 0.1, 0.1))
    furlimb([(hip[0] - 8, hip[1]), r["kf"], r["ff"]], [40, 30, 22], tuple(v * 0.7 for v in FUR))
    furlimb([hip, r["kn"], r["fn"]], [42, 32, 24], FUR)
    body = []
    for q in range(22):                                                                          # shaggy outline
        a_ = q / 22 * 2 * math.pi; t_ = 0.5 + 0.58 * math.cos(a_); w_ = (70 + 12 * math.sin(q * 2.7 + tt * 5)) * math.sin(a_) + (14 if q % 2 else -6) * (1 if math.sin(a_) > 0 else -1)
        body.append(tp(t_, -w_ - (30 if math.sin(a_) > 0.6 else 0)))
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -90), *tp(0.5, 80)); g.add_color_stop_rgb(0, *FUR); g.add_color_stop_rgb(0.6, *FURL); g.add_color_stop_rgb(1, *FUR)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
    for q in range(14):
        b_ = tp(0.05 + q * 0.07, -60 - 20 * math.sin(q / 13 * math.pi)); line([b_, (b_[0] - ux * 40 - uy * 10, b_[1] - uy * 40 + ux * 10)], 5, FURL, 0.8)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"] + 0.2); j = r["jaw"]
    ctx.new_path(); ctx.save(); ctx.scale(58, 50); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(10, -10, 4, 0, 0, 60); g.add_color_stop_rgb(0, *FURL); g.add_color_stop_rgb(1, *FUR); ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
    for q in range(12):
        a_ = q / 12 * 2 * math.pi + 0.2; line([(math.cos(a_) * 50, math.sin(a_) * 44), (math.cos(a_ + 0.15) * 64, math.sin(a_ + 0.15) * 56)], 9, FUR)
    dj = 34 * j                                                                                   # wide fanged grin
    ctx.new_path(); ctx.move_to(-8, 14); ctx.curve_to(14, 20, 40, 18, 56, 6); ctx.curve_to(52, 30 + dj, 24, 44 + dj, -4, 30 + dj * 0.6); ctx.close_path(); col((0.3, 0.02, 0.03) if j > 0.05 else (0.05, 0.02, 0.02)); ctx.fill()
    for q in range(7):
        bx_ = -2 + q * 8.5; ctx.new_path(); ctx.move_to(bx_ - 3, 15 + q * 0.3); ctx.line_to(bx_, 26 + (6 if q % 3 == 0 else 0)); ctx.line_to(bx_ + 3, 15 + q * 0.3); ctx.close_path(); col((0.95, 0.92, 0.8)); ctx.fill()
    for (ex_, s_) in ((22, 1.0), (42, 0.75)):                                                      # glowing red eyes
        g = cairo.RadialGradient(ex_, -12, 0, ex_, -12, 26 * s_); g.add_color_stop_rgba(0, 1, 0.15, 0.05, 1); g.add_color_stop_rgba(1, 1, 0, 0, 0)
        ctx.new_path(); ctx.arc(ex_, -12, 26 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ellipse(ex_, -12, 7 * s_, 4.5 * s_, (1, 0.55, 0.4))
    ctx.restore()
    furlimb([sh, r["en"], r["hn"]], [32, 26, 20], FUR); _claw_hand(r["en"], r["hn"], (0.14, 0.12, 0.12))
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(al_)
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.6))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 * r["sc"] + sk_ * r["sc"])

# ===================================================================== WARRIORS: Sun Wukong (kind "wukong") and Thor (kind "thor")
# Our own designs from the old texts: Sun Wukong ("Journey to the West", 16th c.) — golden fur, fiery golden eyes, golden
# headband, pheasant-feather cap, golden mail, tiger-skin kilt, cloud boots, iron staff with gold bands that grows/shrinks.
# Thor (Norse myths) — red beard, iron gloves, power belt, short-handled hammer, fur cloak (NOT the comic-book look).
# Tracks: "staff" (staff length x; tiny = needle), "lift_<who>" (raise), "cloud_<who>" (golden cloud under him),
#         "hammer_out" (thor's hammer is flying), "hfx"/"hfy" (flying hammer position), "bolt" (0..1) + "bolt_x"/"bolt_y".
# Emotions: normal, guard, punch (0.19), swing (0.23), kick (0.18), hit, fall, down, roar, throw (0.25), dash, block, parry,
#           blow (hair to the lips), slam (giant staff, contact 0.5), ear (tucks the needle in the ear), pop (clone appears), poof.
W_STAND = dict(hip=(0, -292), lean=0.04, nk=0.0, hn=(95, -250), hf=(-30, -235), fn=(30, 0), ff=(-35, 0), wa=-1.25, jaw=0.0, lift=0.0, glow=0.0)
W_GUARD = dict(W_STAND, hip=(0, -262), lean=0.12, nk=-0.05, hn=(125, -300), hf=(70, -290), fn=(95, 0), ff=(-85, 0), wa=-0.55)
W_DOWN = dict(W_STAND, hip=(0, -38), lean=-1.38, nk=0.25, hn=(-190, -25), hf=(-120, -15), fn=(240, 0), ff=(205, 0), wa=3.0, jaw=0.3)

def w_pose(who, emo, t, tt):
    G = W_GUARD
    if emo in ("guard", "angry", "mean", "determined", "pop"): p = dict(G)
    elif emo == "punch":
        p = _keys([(0, G), (0.1, dict(G, hip=(-15, -268), lean=-0.05, hn=(20, -300), wa=-0.25)),
                   (0.19, dict(G, hip=(55, -250), lean=0.35, hn=(225, -320), hf=(120, -300), wa=-0.12, fn=(160, 0))), (0.5, G)], t)
    elif emo == "swing":
        p = _keys([(0, G), (0.12, dict(G, hip=(-10, -282), lean=-0.14, nk=-0.2, hn=(30, -480), hf=(0, -460), wa=-2.35)),
                   (0.23, dict(G, hip=(60, -232), lean=0.45, hn=(210, -255), hf=(165, -250), wa=0.55, fn=(160, 0))), (0.6, G)], t)
    elif emo == "kick":
        p = _keys([(0, G), (0.1, dict(G, fn=(60, -140), lean=-0.1)), (0.18, dict(G, hip=(-25, -285), lean=-0.32, fn=(250, -210), hn=(60, -330), hf=(-80, -300))), (0.45, G)], t)
    elif emo == "hit":
        p = _keys([(0, G), (0.07, dict(G, hip=(-50, -282), lean=-0.32, nk=-0.3, hn=(40, -340), hf=(-70, -300), wa=-1.6, jaw=0.7)), (0.45, G)], t)
    elif emo == "fall":
        p = _keys([(0, dict(G, hip=(-50, -282), lean=-0.32, nk=-0.3, jaw=0.7)), (0.25, dict(G, hip=(-60, -170), lean=-0.85, nk=-0.2, hn=(-40, -320), hf=(-120, -280), jaw=0.6)), (0.5, W_DOWN)], t)
    elif emo == "down": p = dict(W_DOWN)
    elif emo == "rise":
        p = _keys([(0, W_DOWN), (0.45, dict(G, hip=(30, -180), lean=0.6, hn=(150, -120), hf=(100, -110), fn=(80, 0), ff=(-40, 0))), (0.9, G)], t)
    elif emo == "roar":
        p = _keys([(0, G), (0.3, dict(G, hip=(0, -300), lean=-0.1, nk=-0.32, hn=(60, -540), hf=(-120, -430), wa=-1.57, jaw=0.85, glow=1.0, fn=(70, 0), ff=(-70, 0)))], t)
    elif emo == "throw":
        p = _keys([(0, G), (0.15, dict(G, hip=(-20, -275), lean=-0.22, hn=(-130, -440), hf=(90, -320), wa=-2.6)),
                   (0.25, dict(G, hip=(50, -250), lean=0.38, hn=(215, -370), hf=(-60, -280), wa=-0.15, fn=(160, 0))), (0.7, G)], t)
    elif emo == "dash":
        p = dict(G, hip=(30, -248), lean=0.6, nk=-0.25, hn=(90, -235), hf=(-60, -265), wa=2.95, fn=(120, -10), ff=(-130, -30))
    elif emo in ("block", "parry"):
        blk = dict(G, hip=(0, -262), lean=0.05, hn=(130, -420), hf=(85, -405), wa=-0.12)
        p = blk if emo == "block" else _keys([(0, G), (0.07, blk), (0.14, dict(blk, hip=(-35, -258), lean=-0.12)), (0.5, blk)], t)
    elif emo == "blow":
        p = dict(W_STAND, hip=(0, -290), lean=0.02, nk=-0.05, hn=(95, -250), hf=(105, -470), wa=-1.3)
    elif emo == "slam":
        up = dict(G, hip=(0, -300), lean=-0.12, nk=-0.25, hn=(70, -520), hf=(40, -500), wa=-1.57, glow=1.0)
        p = _keys([(0, G), (0.35, up), (0.5, dict(G, hip=(50, -235), lean=0.42, hn=(200, -300), hf=(150, -290), wa=0.5, fn=(160, 0), glow=1.0)), (1.4, dict(G, hip=(50, -240), lean=0.38, hn=(200, -300), hf=(150, -290), wa=0.5, fn=(160, 0)))], t)
    elif emo == "slammed":
        p = dict(G, hip=(50, -240), lean=0.38, hn=(200, -300), hf=(150, -290), wa=0.5, fn=(160, 0))
    elif emo == "ear":
        p = dict(W_STAND, hn=(-5, -520), hf=(-30, -235), wa=-1.57, nk=0.05, jaw=0.25)
    else: p = dict(W_STAND)
    br = math.sin(tt * 2.6 + len(who))
    p["hip"] = (p["hip"][0], p["hip"][1] + br * 3)
    return p

def w_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    p = _prev_blend(who, tt, emo, since, w_pose, 0.1)
    if walking and emo in ("normal", "guard"):
        ph = tt * 9
        p = dict(p, hip=(8, -280 - abs(math.sin(ph)) * 10), lean=0.12,
                 fn=(20 + math.cos(ph) * 85, -max(0, math.sin(ph)) * 45), ff=(20 + math.cos(ph + math.pi) * 85, -max(0, math.sin(ph + math.pi)) * 45))
    hip = p["hip"]; le = p["lean"]
    neck = (hip[0] + math.sin(le) * H_SP, hip[1] - math.cos(le) * H_SP)
    sh = (hip[0] + math.sin(le) * (H_SP - 20), hip[1] - math.cos(le) * (H_SP - 20))
    ha = le + p["nk"]
    head = (neck[0] + math.sin(ha) * (H_NK + 32), neck[1] - math.cos(ha) * (H_NK + 32))
    shf = (sh[0] - 8, sh[1] - 3)
    en, hn = _ik(sh, p["hn"], H_UA, H_FA, 1); ef, hf = _ik(shf, p["hf"], H_UA, H_FA, 1)
    kn, fn = _ik(hip, p["fn"], H_TH, H_SH, -1); kf, ff = _ik((hip[0] - 6, hip[1]), p["ff"], H_TH, H_SH, -1)
    f = walking or face_of(who, tt, CAST[who].get("facing", 1)); sc = CAST[who]["look"].get("scale", 1.0)
    return dict(x=x, f=f, sc=sc, rot=0.0, jaw=p["jaw"], ha=ha, emo=emo, since=since, wa=p["wa"], glow=p["glow"],
                hip=hip, neck=neck, sh=sh, shf=shf, head=head, en=en, hn=hn, ef=ef, hf=hf, kn=kn, fn=fn, kf=kf, ff=ff,
                dy=0.0, lift=p["lift"] + track_at("lift_" + who, tt, 0.0))

def _puff(cx_, cy_, k_, sc):
    for q in range(9):
        a_ = q / 9 * 2 * math.pi; r_ = (40 + 150 * k_) * sc
        circle(cx_ + math.cos(a_) * r_ * 0.8, cy_ + math.sin(a_) * r_ * 0.6, (60 + 40 * k_) * sc * (1 - 0.6 * k_), (0.92, 0.9, 0.86), a=0.85 * (1 - k_))

def _gold_cloud(cx_, cy_, sc, tt, a=1.0):
    for q in range(7):
        x_ = cx_ + (q - 3) * 55 * sc + math.sin(tt * 3 + q) * 6 * sc; r_ = (52 - abs(q - 3) * 8) * sc
        g = cairo.RadialGradient(x_ - r_ * 0.3, cy_ - r_ * 0.4, 2, x_, cy_, r_); g.add_color_stop_rgba(0, 1, 1, 0.92, a); g.add_color_stop_rgba(1, 1, 0.78, 0.35, a * 0.85)
        ctx.new_path(); ctx.arc(x_, cy_ + abs(q - 3) * 6 * sc, r_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for q in range(3):                                                                            # swirl tail
        line([(cx_ - 180 * sc - q * 40 * sc, cy_ + 10 * sc), (cx_ - 230 * sc - q * 50 * sc, cy_ + (20 - q * 6) * sc)], (16 - q * 4) * sc, (1, 0.85, 0.45), a * 0.6)

def _bolt(x0, y0, x1, y1, seed, a=1.0, w=1.0):
    rnd = random.Random(seed); pts = [(x0, y0)]; n = 12
    for k in range(1, n):
        f_ = k / n; pts.append((_lp(x0, x1, f_) + rnd.uniform(-60, 60), _lp(y0, y1, f_) + rnd.uniform(-15, 15)))
    pts.append((x1, y1))
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    for (lw_, c_, al_) in ((60 * w, (0.4, 0.5, 1.0), 0.18), (24 * w, (0.6, 0.75, 1.0), 0.45), (8 * w, (0.95, 0.97, 1.0), 1.0)):
        ctx.new_path(); ctx.move_to(*pts[0])
        for p_ in pts[1:]: ctx.line_to(*p_)
        col(c_, al_ * a); ctx.set_line_width(lw_); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    for k in (3, 6, 9):                                                                           # forks
        bx_, by_ = pts[k]; ex_, ey_ = bx_ + rnd.uniform(-160, 160), by_ + rnd.uniform(80, 200)
        line([(bx_, by_), ((bx_ + ex_) / 2 + rnd.uniform(-30, 30), (by_ + ey_) / 2), (ex_, ey_)], 4 * w, (0.85, 0.9, 1.0), 0.7 * a)
    g = cairo.RadialGradient(x1, y1, 0, x1, y1, 260 * w); g.add_color_stop_rgba(0, 0.8, 0.9, 1, 0.7 * a); g.add_color_stop_rgba(1, 0.4, 0.5, 1, 0)
    ctx.new_path(); ctx.arc(x1, y1, 260 * w, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.restore()

def _staff(h, wa, L, tt, glow):
    """Wukong's iron staff with golden bands; grip at 35% from the back end."""
    d = (math.cos(wa), math.sin(wa)); b_ = (h[0] - d[0] * L * 0.35, h[1] - d[1] * L * 0.35); e_ = (h[0] + d[0] * L * 0.65, h[1] + d[1] * L * 0.65)
    th = max(3.0, min(60.0, 13 * (L / 520) ** (0.35 if L < 520 else 0.8)))
    if glow > 0.05:
        line([b_, e_], th * 3.2, (1, 0.8, 0.3), 0.25 * glow)
    line([b_, e_], th + 4, EDGE); line([b_, e_], th, (0.45, 0.08, 0.06)); line([_lp(b_, e_, 0.0), _lp(b_, e_, 1.0)], th * 0.3, (0.75, 0.25, 0.2), 0.6)
    bl = min(0.12, 70 / max(L, 1))
    for (s0, s1) in ((0.0, bl), (1 - bl, 1.0)):
        line([_lp(b_, e_, s0), _lp(b_, e_, s1)], th + 6, EDGE); line([_lp(b_, e_, s0), _lp(b_, e_, s1)], th + 2, (0.95, 0.75, 0.25))
        line([_lp(b_, e_, s0 + 0.2 * bl), _lp(b_, e_, s1 - 0.2 * bl)], (th + 2) * 0.3, (1, 0.95, 0.7), 0.8)
    return e_

def _hammer(h, wa, glow, tt, sc_=1.0):
    """Thor's short-handled hammer: handle along wa, square-ish head at the end."""
    d = (math.cos(wa), math.sin(wa)); q = (-d[1], d[0])
    b_ = (h[0] - d[0] * 22 * sc_, h[1] - d[1] * 22 * sc_); e_ = (h[0] + d[0] * 70 * sc_, h[1] + d[1] * 70 * sc_)
    line([b_, e_], 16 * sc_, EDGE); line([b_, e_], 12 * sc_, (0.35, 0.22, 0.12)); circle(b_[0], b_[1], 9 * sc_, (0.6, 0.6, 0.62), EDGE, 2)
    cx_, cy_ = e_[0] + d[0] * 34 * sc_, e_[1] + d[1] * 34 * sc_
    ctx.save(); ctx.translate(cx_, cy_); ctx.rotate(wa)
    ctx.new_path(); rrect(-36 * sc_, -62 * sc_, 72 * sc_, 124 * sc_, 10 * sc_)
    g = cairo.LinearGradient(-36 * sc_, 0, 36 * sc_, 0); g.add_color_stop_rgb(0, 0.25, 0.26, 0.3); g.add_color_stop_rgb(0.45, 0.72, 0.74, 0.8); g.add_color_stop_rgb(1, 0.3, 0.31, 0.36)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(3); ctx.stroke()
    for yy in (-40, 40): line([(-34 * sc_, yy * sc_), (34 * sc_, yy * sc_)], 3, (0.15, 0.15, 0.18), 0.8)
    for k_ in range(3): line([(-14 * sc_, (-22 + k_ * 22) * sc_), (14 * sc_, (-22 + k_ * 22) * sc_)], 2.2, (0.2, 0.2, 0.24), 0.7)   # knotwork marks
    ctx.restore()
    if glow > 0.05:
        rnd = random.Random(int(tt * 20))
        for _ in range(4):
            a_ = rnd.uniform(0, 6.28); L_ = rnd.uniform(60, 130) * sc_
            line([(cx_, cy_), (cx_ + math.cos(a_) * L_ * 0.5 + rnd.uniform(-15, 15), cy_ + math.sin(a_) * L_ * 0.5), (cx_ + math.cos(a_) * L_, cy_ + math.sin(a_) * L_)], 3, (0.75, 0.85, 1), 0.9 * glow)
    return (cx_, cy_)

def _glaive(h, wa, glow):
    """Erlang Shen's three-pointed, double-edged blade on a long shaft (grip 40% from the back)."""
    d = (math.cos(wa), math.sin(wa)); q = (-d[1], d[0]); L = 560
    b_ = (h[0] - d[0] * L * 0.4, h[1] - d[1] * L * 0.4); e_ = (h[0] + d[0] * L * 0.6, h[1] + d[1] * L * 0.6)
    if glow > 0.05: line([b_, e_], 40, (0.7, 0.85, 1), 0.2 * glow)
    line([b_, e_], 15, EDGE); line([b_, e_], 11, (0.18, 0.15, 0.25)); circle(b_[0], b_[1], 9, (0.85, 0.7, 0.3), EDGE, 2)
    line([_lp(b_, e_, 0.97), e_], 22, (0.85, 0.7, 0.3))
    def blade(off, ln, wd):
        bx_, by_ = e_[0] + q[0] * off, e_[1] + q[1] * off; tx_, ty_ = bx_ + d[0] * ln, by_ + d[1] * ln
        ctx.new_path(); ctx.move_to(bx_ + q[0] * wd, by_ + q[1] * wd); ctx.line_to(tx_, ty_); ctx.line_to(bx_ - q[0] * wd, by_ - q[1] * wd); ctx.close_path()
        g = cairo.LinearGradient(bx_ + q[0] * wd, by_ + q[1] * wd, bx_ - q[0] * wd, by_ - q[1] * wd); g.add_color_stop_rgb(0, 0.55, 0.58, 0.66); g.add_color_stop_rgb(0.5, 0.97, 0.98, 1); g.add_color_stop_rgb(1, 0.5, 0.53, 0.6)
        ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    line([(e_[0] + q[0] * 34, e_[1] + q[1] * 34), (e_[0] - q[0] * 34, e_[1] - q[1] * 34)], 12, (0.85, 0.7, 0.3))
    blade(30, 70, 8); blade(-30, 70, 8); blade(0, 140, 15)

def hound(who, tt):
    """Erlang's celestial hound: a lean black-and-white hunting dog. Emotions: normal/sit, run (or walking), bark, bite."""
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt); lk = CAST[who]["look"]
    if x < -500 or x > W + 500: return None
    f = walking or face_of(who, tt, CAST[who].get("facing", 1)); sc = lk.get("scale", 1.0)
    run = walking or emo in ("run", "bite"); ph = tt * 16
    BK, WH = (0.1, 0.1, 0.12), (0.9, 0.9, 0.88)
    soft_shadow(x, GROUND + 4, 120 * sc, 16 * sc)
    ctx.save(); ctx.translate(x, GROUND); ctx.scale(f * sc, sc)
    by = -150 - (abs(math.sin(ph)) * 14 if run else 0); jaw = 1.0 if emo in ("bark", "bite") and (emo == "bite" or math.sin(tt * 18) > 0) else 0.0
    def leg(hx_, ph_, c_):
        sw_ = math.sin(ph_) * 55 if run else 0; lf_ = max(0, math.cos(ph_)) * 30 if run else 0
        rlimb([(hx_, by + 10), (hx_ + sw_ * 0.5, by + 80 - lf_ * 0.5), (hx_ + sw_, -lf_)], [24, 15, 11], c_, 2)
        ellipse(hx_ + sw_ + 8, -6 - lf_, 15, 7, c_, EDGE, 1.5)
    leg(-70, ph + math.pi, tuple(v * 0.7 for v in BK)); leg(70, ph + 0.5, tuple(v * 0.7 for v in BK))
    tw_ = math.sin(tt * 10) * 20                                                                  # tail
    rlimb([(-105, by - 10), (-160, by - 50 + tw_), (-200, by - 60 + tw_ * 1.5)], [14, 9, 4], BK, 2)
    ctx.new_path(); ctx.move_to(-110, by - 30); ctx.curve_to(-60, by - 55, 60, by - 50, 100, by - 40); ctx.curve_to(120, by, 90, by + 40, 50, by + 30)
    ctx.curve_to(0, by + 50, -70, by + 40, -110, by + 20); ctx.curve_to(-125, by, -122, by - 22, -110, by - 30); ctx.close_path()
    g = cairo.LinearGradient(0, by - 55, 0, by + 50); g.add_color_stop_rgb(0, 0.2, 0.2, 0.23); g.add_color_stop_rgb(0.6, *BK); g.add_color_stop_rgb(1, 0.05, 0.05, 0.06)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    ellipse(70, by + 18, 34, 20, WH)                                                              # white chest
    leg(-50, ph, BK); leg(90, ph + math.pi + 0.5, BK)
    hx_, hy_ = 125, by - 60                                                                       # head
    rlimb([(90, by - 30), (hx_, hy_)], [40, 30], BK, 2)
    ctx.save(); ctx.translate(hx_, hy_)
    ctx.new_path(); ctx.move_to(-10, -30); ctx.line_to(-28, -78); ctx.line_to(8, -36); ctx.close_path(); col(BK); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()   # ear
    ctx.new_path(); ctx.save(); ctx.scale(36, 30); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col(BK); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    ctx.new_path(); ctx.move_to(20, -12); ctx.line_to(78, -4); ctx.curve_to(84, 0, 82, 8, 74, 8); ctx.line_to(26, 14); ctx.close_path(); col(BK); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()   # snout
    ellipse(30, -2, 18, 10, WH, None, 0, 0.9)
    if jaw > 0:
        ctx.new_path(); ctx.move_to(26, 12); ctx.line_to(72, 10); ctx.line_to(60, 36); ctx.close_path(); col((0.35, 0.05, 0.07)); ctx.fill()
        for q in range(4): line([(34 + q * 9, 11), (36 + q * 9, 18)], 3, (1, 1, 0.95))
    circle(78, -2, 5, (0.02, 0.02, 0.02))
    g = cairo.RadialGradient(10, -10, 0, 10, -10, 12); g.add_color_stop_rgba(0, 1, 0.8, 0.3, 1); g.add_color_stop_rgba(1, 1, 0.6, 0.1, 0)
    ctx.new_path(); ctx.arc(10, -10, 12, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); circle(11, -10, 3, (0.1, 0.05, 0))
    ctx.restore(); ctx.restore()
    HITPTS[who] = (x, GROUND + by * sc)
    return (x + f * hx_ * sc, GROUND + (hy_ - 80) * sc)

def w_tip_world(who, tt):
    r = w_rig(who, tt); kd = CAST[who]["kind"]
    L = (95 if kd == "thor" else 400 if kd == "erlang" else 520 * track_at("staff", tt, 1.0) * 0.65)
    return l_world(r, (r["hn"][0] + math.cos(r["wa"]) * L, r["hn"][1] + math.sin(r["wa"]) * L))

def warrior(who, tt):
    r = w_rig(who, tt); lk = CAST[who]["look"]; kd = CAST[who]["kind"]; WK = kd == "wukong"; ER = kd == "erlang"
    em = r["emo"]
    if WK and em == "temple":                                                                    # 72 transformations: a little temple...
        k_ = (tt - r["since"]) / 0.45; tx_ = r["x"]; f_ = r["f"]; sc_ = r["sc"]
        ctx.save(); ctx.translate(tx_, GROUND); ctx.scale(sc_, sc_)
        fx_ = -f_ * 170; sw_ = math.sin(tt * 2) * 4                                              # ...his tail sticks up BEHIND it as a "flagpole"
        rlimb([(fx_, 0), (fx_ + sw_, -260), (fx_ + sw_ * 1.5, -470)], [14, 11, 8], (0.62, 0.43, 0.22), 2)
        ctx.new_path(); ctx.move_to(fx_ + sw_ * 1.5, -470); ctx.line_to(fx_ + sw_ * 1.5 + 90 * (-f_) * -1, -440 + math.sin(tt * 6) * 8); ctx.line_to(fx_ + sw_ * 1.5, -405); ctx.close_path(); col((0.75, 0.15, 0.1)); ctx.fill()
        ctx.rectangle(-150, -40, 300, 40); grad_fill((0.6, 0.58, 0.55), (0.4, 0.38, 0.36), -40, 0, lw=2.5)             # base
        for px_ in (-115, 115): ctx.rectangle(px_ - 14, -260, 28, 220); grad_fill((0.8, 0.18, 0.12), (0.55, 0.1, 0.08), -260, -40, lw=2)   # red pillars
        ctx.rectangle(-100, -250, 200, 210); grad_fill((0.45, 0.3, 0.2), (0.3, 0.2, 0.13), -250, -40, lw=2)
        ctx.rectangle(-40, -170, 80, 130); col((0.12, 0.07, 0.05)); ctx.fill()                       # door
        ctx.new_path(); ctx.move_to(-210, -240); ctx.curve_to(-150, -270, -90, -300, 0, -330); ctx.curve_to(90, -300, 150, -270, 210, -240); ctx.line_to(170, -262); ctx.line_to(-170, -262); ctx.close_path()   # roof
        grad_fill((0.2, 0.45, 0.35), (0.1, 0.25, 0.2), -330, -240, lw=2.5)
        for (ex_, ey_) in ((-22, -110), (22, -110)): circle(ex_, ey_, 7, (1, 0.8, 0.2))               # the windows look like golden eyes...
        ctx.restore()
        if k_ < 1: _puff(tx_, GROUND - 250 * sc_, k_, sc_)
        HITPTS[who] = (tx_, GROUND - 200 * sc_)
        return (tx_, GROUND - 420 * sc_)
    if r["x"] < -700 or r["x"] > W + 700: return None
    if em == "poof":
        k_ = (tt - r["since"]) / 0.45
        if k_ < 1: c_ = l_world(r, _lp(r["hip"], r["neck"], 0.5)); _puff(c_[0], c_[1], k_, r["sc"])
        return None
    sc, f = r["sc"], r["f"]
    cl_ = track_at("cloud_" + who, tt, 0.0)
    if r["lift"] < 150: soft_shadow(r["x"], GROUND + 4, 95 * sc * (1 - r["lift"] / 200), 18 * sc)
    if em in ("punch", "swing", "slam", "dash", "throw", "kick"):                                   # weapon trail
        pts = [w_tip_world(who, tt - k * 0.012) for k in range(9)]
        if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 120:
            tc_ = (1, 0.75, 0.3) if WK else (0.6, 0.75, 1)
            for k in range(8): line([pts[k], pts[k + 1]], 34 * (1 - k / 8) * sc, tc_, 0.45 * (1 - k / 8))
    if cl_ > 0.01: _gold_cloud(r["x"] - f * 10 * sc, GROUND - r["lift"] * sc + 10 * sc, sc, tt, cl_)
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(f * sc, sc); ctx.translate(0, -r["lift"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    if WK:
        FUR = (0.72, 0.5, 0.26); FURD = tuple(v * 0.72 for v in FUR); FACE = (0.94, 0.8, 0.64); RED = (0.75, 0.12, 0.1)
        ARM, ARMD = (0.95, 0.76, 0.3), (0.7, 0.5, 0.16); TW = 36
    else:
        SK = (0.86, 0.66, 0.54); SKD = tuple(v * 0.8 for v in SK); BEARD = (0.72, 0.26, 0.1); TUN = (0.2, 0.25, 0.36); TUND = tuple(v * 0.7 for v in TUN)
        CLK = (0.36, 0.25, 0.16); IRON = (0.3, 0.31, 0.35); TW = 50
        if ER:      # Erlang Shen: silver armour, white-blue cape, black hair, gold gauntlets, third eye
            SK = (0.92, 0.76, 0.64); SKD = tuple(v * 0.82 for v in SK); BEARD = (0.07, 0.06, 0.08); TUN = (0.66, 0.69, 0.76); TUND = tuple(v * 0.68 for v in TUN)
            CLK = (0.82, 0.86, 0.95); IRON = (0.78, 0.62, 0.28); TW = 44
    # cape / cloak behind
    sw_ = math.sin(tt * 4) * 14
    if WK:
        ctx.new_path(); ctx.move_to(*tp(0.95, -20)); ctx.curve_to(*tp(0.6, -80), -150 + sw_, -170, -210 + sw_, -120)
        ctx.line_to(-190 + sw_, -90); ctx.curve_to(-120, -150, *tp(0.5, -30), *tp(0.9, 10)); ctx.close_path(); grad_fill(RED, tuple(v * 0.6 for v in RED), -400, -100, lw=2)
        tl = [tp(0.0, -30), (hip[0] - 90, hip[1] + 30 + sw_ * 0.4), (hip[0] - 150, hip[1] - 40 + sw_), (hip[0] - 130, hip[1] - 110 + sw_ * 1.3)]   # tail
        rlimb(tl, [14, 11, 9, 6], FURD, 2)
    else:
        ctx.new_path(); ctx.move_to(*tp(1.0, -40)); ctx.curve_to(*tp(0.5, -110), -120 + sw_, -60, -110 + sw_, -10)
        ctx.line_to(-20 + sw_ * 0.5, -20); ctx.curve_to(*tp(0.2, -20), *tp(0.6, 10), *tp(1.0, 30)); ctx.close_path(); grad_fill(CLK, tuple(v * 0.55 for v in CLK), -460, 0, lw=2.2)
        for q in range(0 if ER else 6): line([_lp((-110 + sw_, -10), (-20 + sw_ * 0.5, -20), q / 5), _lp((-110 + sw_, 4), (-20 + sw_ * 0.5, -6), q / 5)], 6, (0.25, 0.17, 0.1))
    # far arm
    if WK:
        rlimb([shf, r["ef"], r["hf"]], [26, 22, 18], FURD, 2.2); rlimb([_lp(r["ef"], r["hf"], 0.3), _lp(r["ef"], r["hf"], 0.8)], [22, 20], ARMD, 2)
        circle(r["hf"][0], r["hf"][1], 14, FURD, EDGE, 2)
    else:
        rlimb([shf, r["ef"], r["hf"]], [36, 32, 27], SKD, 2.2); rlimb([shf, _lp(shf, r["ef"], 0.6)], [40, 36], TUND, 2.2); _glove(r["ef"], r["hf"], IRON)
    # legs
    for (hp_, kk, ft, near) in (((hip[0] - 6, hip[1]), r["kf"], r["ff"], False), (hip, r["kn"], r["fn"], True)):
        ank = _lp(kk, ft, 0.86)
        if WK:
            c_ = (0.55, 0.1, 0.08) if near else (0.4, 0.07, 0.06)
            rlimb([hp_, kk, ank], [42, 32, 26], c_, 2.2)
            _boot(ank, ft, (0.15, 0.12, 0.1) if near else (0.1, 0.08, 0.07))
            ctx.new_path(); ctx.move_to(ft[0] + 40, ft[1] - 6); ctx.curve_to(ft[0] + 60, ft[1] - 10, ft[0] + 62, ft[1] - 30, ft[0] + 50, ft[1] - 34); col((0.95, 0.75, 0.25)); ctx.set_line_width(5); ctx.stroke()
        else:
            c_ = ((0.18, 0.22, 0.4) if near else (0.12, 0.15, 0.28)) if ER else (0.3, 0.27, 0.24) if near else (0.22, 0.2, 0.18)
            rlimb([hp_, kk, ank], [56, 44, 34], c_, 2.2)
            for q in range(4): line([_lp(kk, ank, 0.25 + q * 0.17), _lp(kk, ank, 0.33 + q * 0.17)], 30, ((0.75, 0.77, 0.83) if near else (0.5, 0.52, 0.58)) if ER else (0.45, 0.36, 0.25) if near else (0.32, 0.26, 0.18), 0.8)   # leg wraps / greaves
            _boot(ank, ft, (0.28, 0.18, 0.1) if near else (0.2, 0.13, 0.08))
    # torso
    body = [tp(-0.1, -TW), tp(0.45, -TW + 2), tp(0.88, -TW - 6), tp(1.0, -TW * 0.5), tp(1.02, TW * 0.55), tp(0.86, TW + 8), tp(0.55, TW + 6), tp(0.15, TW + 2), tp(-0.1, TW)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -TW - 8), *tp(0.5, TW + 8))
    if WK:
        g.add_color_stop_rgb(0, *ARMD); g.add_color_stop_rgb(0.6, 1, 0.92, 0.55); g.add_color_stop_rgb(1, *ARM)
    else:
        g.add_color_stop_rgb(0, *TUND); g.add_color_stop_rgb(0.6, *tuple(min(1, v * 1.3) for v in TUN)); g.add_color_stop_rgb(1, *TUN)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    if WK:
        for rr_ in range(5):                                                                     # golden mail scales
            for cc_ in range(4):
                c_ = tp(0.2 + rr_ * 0.16, -TW + 14 + cc_ * 18 + (rr_ % 2) * 9); arc_line(c_[0], c_[1], 9, 0.2, 2.9, 1.6, ARMD)
        kl = [tp(0.12, -TW - 4), tp(0.12, TW + 6), (max(r["kn"][0], hip[0]) + 50, _lp(hip, r["kn"], 0.75)[1]), (min(r["kf"][0], hip[0]) - 50, _lp(hip, r["kf"], 0.75)[1])]   # tiger-skin kilt
        smooth_path(kl); grad_fill((0.95, 0.6, 0.2), (0.8, 0.42, 0.12), kl[0][1], kl[2][1], lw=2.2)
        for q in range(5):
            a_ = _lp(kl[0], kl[1], 0.1 + q * 0.2); b_ = _lp(kl[3], kl[2], 0.1 + q * 0.2)
            line([a_, _lp(a_, b_, 0.45), (_lp(a_, b_, 0.6)[0] + 8, _lp(a_, b_, 0.6)[1])], 6, (0.12, 0.07, 0.05), 0.9)
        line([tp(0.14, -TW - 2), tp(0.14, TW + 4)], 10, RED); line([tp(0.14, -TW - 2), tp(0.14, TW + 4)], 3, (1, 0.5, 0.4), 0.6)   # sash
        line([tp(0.98, -TW * 0.4), tp(0.98, TW * 0.6)], 14, RED)                                  # red scarf at the neck
    else:
        line([tp(0.62, -TW), tp(0.97, TW * 0.4)], 4, TUND, 0.8)                                  # tunic seams
        if ER:
            for q in range(4): line([tp(0.3 + q * 0.17, -TW), tp(0.3 + q * 0.17, TW + 4)], 2.5, TUND, 0.8)                  # armour plates
            circle(*tp(0.72, TW * 0.2), 14, (0.85, 0.7, 0.3), EDGE, 2)                                                    # chest disc
        for w_, c_ in (((26, (0.6, 0.45, 0.15)), (18, (0.9, 0.75, 0.35))) if ER else ((26, (0.3, 0.2, 0.12)), (18, (0.45, 0.3, 0.17)))): line([tp(0.1, -TW - 2), tp(0.1, TW + 4)], w_, c_)   # belt
        b_ = tp(0.1, TW - 6); ctx.save(); ctx.translate(*b_); ctx.rectangle(-14, -16, 28, 32); col((0.9, 0.72, 0.3)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke(); ctx.restore()
        ctx.new_path(); ctx.move_to(*tp(1.05, -TW - 14)); ctx.curve_to(*tp(1.2, -10), *tp(1.15, 30), *tp(0.95, TW + 10)); ctx.line_to(*tp(0.85, TW - 5)); ctx.line_to(*tp(0.85, -TW)); ctx.close_path()   # fur collar
        grad_fill((0.85, 0.88, 0.94) if ER else (0.55, 0.42, 0.3), TUND if ER else CLK, tp(1.2, 0)[1], tp(0.85, 0)[1], lw=2)
    # neck + head
    if WK: rlimb([tp(0.95, 0), head], [24, 22], FURD, 2)
    else: rlimb([tp(0.95, 0), head], [34, 32], SKD, 2)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"]); j = r["jaw"]
    if WK:
        for q in range(2):                                                                       # pheasant feathers on the cap
            ph_ = math.sin(tt * 3 + q) * 8
            ctx.new_path(); ctx.move_to(-4 - q * 8, -40); ctx.curve_to(-40 - q * 30, -170, -150 - q * 30, -210 + ph_, -230 - q * 35, -150 + ph_)
            ctx.curve_to(-150 - q * 30, -196 + ph_, -50 - q * 20, -160, 6 - q * 8, -42); ctx.close_path(); col((0.75, 0.35, 0.12)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.5); ctx.stroke()
            for k_ in range(8):
                f2 = k_ / 8; px_, py_ = -10 - q * 8 + (-220 - q * 35) * f2, -45 + (-140 + 30 * f2) * f2
                line([(px_ - 8, py_ - 4), (px_ + 6, py_ + 6)], 3, (0.98, 0.9, 0.7) if k_ % 2 else (0.3, 0.15, 0.05), 0.8)
        ellipse(-6, -2, 13, 15, FURD, EDGE, 2); ellipse(-6, -2, 6, 8, (0.85, 0.55, 0.5))           # ear
        ctx.new_path(); ctx.save(); ctx.scale(40, 44); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        g = cairo.RadialGradient(-10, -15, 4, 0, 0, 48); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.2) for v in FUR)); g.add_color_stop_rgb(1, *FURD); ctx.set_source(g); ctx.fill_preserve()
        col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
        for q in range(7):                                                                       # fur tufts around the face
            a_ = 2.2 + q * 0.45; line([(math.cos(a_) * 38, math.sin(a_) * 42), (math.cos(a_) * 52, math.sin(a_) * 54)], 5, FURD)
        ctx.new_path(); ctx.move_to(8, -30); ctx.curve_to(30, -40, 46, -24, 44, -6); ctx.curve_to(56, 4, 58, 22, 46, 34 + 10 * j)       # face mask + muzzle
        ctx.curve_to(30, 42 + 10 * j, 12, 34, 10, 18); ctx.curve_to(2, 4, 0, -18, 8, -30); ctx.close_path()
        g = cairo.RadialGradient(30, 0, 3, 26, 6, 44); g.add_color_stop_rgb(0, *FACE); g.add_color_stop_rgb(1, *tuple(v * 0.85 for v in FACE)); ctx.set_source(g); ctx.fill_preserve()
        col(EDGE); ctx.set_line_width(2); ctx.stroke()
        if j > 0.05:
            ctx.new_path(); ctx.move_to(30, 24); ctx.curve_to(40, 22, 50, 22, 54, 20); ctx.curve_to(50, 30 + 14 * j, 38, 36 + 12 * j, 30, 30 + 6 * j); ctx.close_path(); col((0.35, 0.05, 0.05)); ctx.fill()
            for q in range(4): line([(34 + q * 5, 23), (34 + q * 5, 28)], 2.5, (1, 1, 0.95))
        else:
            ctx.new_path(); ctx.move_to(30, 26); ctx.curve_to(40, 30, 48, 28, 54, 22); col((0.3, 0.12, 0.08)); ctx.set_line_width(2.5); ctx.stroke()   # smirk
        circle(52, 12, 2.2, (0.25, 0.12, 0.08)); circle(47, 13, 1.8, (0.25, 0.12, 0.08))
        for (ex_, s_) in ((28, 1.0), (42, 0.7)):                                                 # fiery golden eyes
            g = cairo.RadialGradient(ex_, -6, 0, ex_, -6, 16 * s_); g.add_color_stop_rgba(0, 1, 0.85, 0.2, 0.9); g.add_color_stop_rgba(1, 1, 0.5, 0, 0)
            ctx.new_path(); ctx.arc(ex_, -6, 16 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
            ellipse(ex_, -6, 7 * s_, 5 * s_, (1, 0.82, 0.2), EDGE, 1.4); circle(ex_ + 2 * s_, -6, 2.4 * s_, (0.1, 0.05, 0)); circle(ex_ + 3 * s_, -7.5, 0.9, (1, 1, 1))
        line([(18, -16), (44, -18)], 5, FURD)                                                    # brow
        ctx.new_path(); ctx.arc(0, -2, 41, math.pi * 1.06, math.pi * 1.94); col((0.98, 0.78, 0.25)); ctx.set_line_width(9); ctx.stroke()   # golden headband
        ctx.new_path(); ctx.arc(0, -2, 41, math.pi * 1.06, math.pi * 1.94); col((0.6, 0.4, 0.1)); ctx.set_line_width(2); ctx.stroke()
        ctx.new_path(); ctx.move_to(-22, -36); ctx.curve_to(-20, -56, 14, -60, 20, -38); ctx.close_path(); col((0.15, 0.1, 0.08)); ctx.fill()   # small cap
        circle(0, -50, 6, (0.98, 0.78, 0.25))
    else:
        if not ER: ctx.new_path(); ctx.move_to(-20, -44); ctx.curve_to(-62, -30, -70, 30, -60, 100); ctx.curve_to(-40, 104, -26, 90, -22, 60); ctx.line_to(-14, 0); ctx.close_path()   # long red hair
        if not ER: grad_fill(BEARD, tuple(v * 0.6 for v in BEARD), -40, 100, lw=2)
        else:
            ctx.new_path(); ctx.move_to(-20, -44); ctx.curve_to(-55, -30, -55, 20, -40, 46); ctx.curve_to(-30, 40, -24, 20, -16, 0); ctx.close_path(); grad_fill(BEARD, (0.02, 0.02, 0.03), -40, 46, lw=2)
        P = [(-30, -30), (-6, -44), (20, -40), (33, -24), (36, -10), (38, -4), (46, 8), (39, 12), (40, 17), (37, 20), (39, 24 + 9 * j), (35, 34 + 9 * j), (20, 42 + 7 * j), (4, 40 + 4 * j), (-10, 32), (-24, 22), (-33, 4)]
        smooth_path(P); g = cairo.RadialGradient(14, -10, 6, 4, 0, 52); g.add_color_stop_rgb(0, *SK); g.add_color_stop_rgb(1, *SKD); ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
        ctx.new_path(); ctx.move_to(-36, -12); ctx.curve_to(-40, -50, 10, -64, 34, -30); ctx.curve_to(20, -38, 0, -36, -16, -22); ctx.line_to(-24, 6); ctx.close_path(); grad_fill(BEARD, tuple(v * 0.7 for v in BEARD), -60, 6, lw=2)   # hair top
        ellipse(23, -6, 6.5, 4.2, (0.97, 0.96, 0.94), (0.25, 0.15, 0.1), 1.4); circle(25.5, -6, 3.2, (0.25, 0.45, 0.75)); circle(25.8, -6, 1.5, (0.02, 0.02, 0.02)); circle(26.5, -7.2, 0.9, (1, 1, 1))
        line([(12, -17), (34, -15)], 4 if ER else 6, tuple(v * 0.8 for v in BEARD) if not ER else (0.05, 0.04, 0.05))  # brow
        if ER:
            e3 = track_at("eye3", tt, 0.0)                                                         # the vertical third eye
            if e3 > 0.01:
                ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
                for k_ in range(10):
                    a_ = k_ / 10 * 2 * math.pi + tt; L_ = (90 + 40 * math.sin(tt * 5 + k_)) * e3
                    line([(22, -30), (22 + math.cos(a_) * L_, -30 + math.sin(a_) * L_)], 5, (1, 0.6, 0.2), 0.35 * e3)
                g = cairo.RadialGradient(22, -30, 0, 22, -30, 60 * e3 + 1); g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.9 * e3); g.add_color_stop_rgba(1, 1, 0.4, 0.1, 0)
                ctx.new_path(); ctx.arc(22, -30, 60 * e3 + 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
            ctx.save(); ctx.translate(22, -31); ctx.scale(3.5, 8.5); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            col((1, 0.85, 0.4) if e3 > 0.1 else (0.85, 0.2, 0.15)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.4); ctx.stroke()
            circle(22, -31, 1.8, (0.1, 0.02, 0.0))
        circle(39.5, 9, 1.8, (0.3, 0.15, 0.12))
        bj = 12 * j
        if not ER: ctx.new_path(); ctx.move_to(-10, 6); ctx.curve_to(4, 20, 26, 18, 44, 18); ctx.curve_to(48, 40 + bj, 40, 80 + bj, 24, 112 + bj); ctx.curve_to(16, 96 + bj, 6, 80 + bj, -6, 60); ctx.curve_to(-16, 40, -18, 20, -10, 6); ctx.close_path()
        if not ER: grad_fill(BEARD, tuple(v * 0.65 for v in BEARD), 0, 110, lw=2.2)
        for q in range(0 if ER else 4): line([(4 + q * 8, 30 + q * 4 + bj * 0.5), (14 + q * 6, 70 + q * 8 + bj)], 2, tuple(v * 0.55 for v in BEARD), 0.7)
        if not ER: circle(24, 100 + bj, 6, (0.85, 0.7, 0.3), EDGE, 1.5)                                       # braid ring
        if j > 0.05: ellipse(38, 24 + 5 * j, 4 + 2 * j, 2 + 6 * j, (0.2, 0.05, 0.05))
        if not ER: line([(22, 18), (46, 16)], 5, tuple(v * 0.8 for v in BEARD))                              # moustache
        if ER:                                                                                   # silver crown + topknot
            ellipse(-14, -50, 16, 13, BEARD, EDGE, 2)
            ctx.new_path(); ctx.move_to(-30, -38); ctx.line_to(-24, -66); ctx.line_to(-8, -52); ctx.line_to(6, -74); ctx.line_to(16, -50); ctx.line_to(30, -62); ctx.line_to(32, -36); ctx.close_path(); grad_fill((0.95, 0.85, 0.5), (0.7, 0.55, 0.2), -74, -36, lw=2)
            line([(14, 14), (30, 15)], 2.5, (0.55, 0.3, 0.25))
    ctx.restore()
    # near arm + weapon
    if WK:
        L = 520 * track_at("staff", tt, 1.0)
        if em == "ear": L = 520 * 0.06
        _staff(r["hn"], r["wa"], L, tt, r["glow"])
        rlimb([sh, r["en"], r["hn"]], [28, 24, 19], FUR, 2.2); rlimb([_lp(r["en"], r["hn"], 0.3), _lp(r["en"], r["hn"], 0.8)], [24, 22], ARM, 2)
        ellipse(sh[0], sh[1], 30, 22, ARM, EDGE, 2)                                               # pauldron
        circle(r["hn"][0], r["hn"][1], 15, FUR, EDGE, 2)
    else:
        rlimb([sh, r["en"], r["hn"]], [38, 34, 28], SK, 2.2); rlimb([sh, _lp(sh, r["en"], 0.6)], [44, 38], TUN, 2.2)
        for q in range(2): line([_lp(r["en"], r["hn"], 0.35 + q * 0.2), _lp(r["en"], r["hn"], 0.45 + q * 0.2)], 34, (0.4, 0.27, 0.15), 0.9)   # bracer
        if ER: _glaive(r["hn"], r["wa"], r["glow"])
        elif track_at("hammer_out", tt, 0.0) < 0.5: _hammer(r["hn"], r["wa"], r["glow"], tt)
        _glove(r["en"], r["hn"], IRON)
    ctx.restore()
    if not WK:
        if track_at("hammer_out", tt, 0.0) >= 0.5:                                                 # the thrown hammer, spinning
            hx_, hy_ = track_at("hfx", tt, 0.0), track_at("hfy", tt, 0.0)
            for k in range(5):
                px_, py_ = track_at("hfx", tt - k * 0.02, hx_), track_at("hfy", tt - k * 0.02, hy_)
                line([(px_, py_), (track_at("hfx", tt - (k + 1) * 0.02, px_), track_at("hfy", tt - (k + 1) * 0.02, py_))], 60 * (1 - k / 5) * sc, (0.6, 0.75, 1), 0.3 * (1 - k / 5))
            ctx.save(); ctx.translate(hx_, hy_); ctx.scale(sc, sc); _hammer((0, 0), tt * 18, 1.0, tt); ctx.restore()
        b_ = track_at("bolt", tt, 0.0)
        if b_ > 0.01:
            _bolt(track_at("bolt_x", tt, 540) + 40, -300, track_at("bolt_x", tt, 540), track_at("bolt_y", tt, GROUND - 300), int(tt * 14), b_)
    if em == "pop" and tt - r["since"] < 0.45:
        c_ = l_world(r, _lp(hip, neck, 0.5)); _puff(c_[0], c_[1], (tt - r["since"]) / 0.45, sc)
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.6))
    hx, hy = l_world(r, head)
    return (hx, hy - 130 * sc)

# ===================================================================== REPTILE (SCP-682 style)
R_BASE = dict(sx=0.0, sy=0.0, pitch=0.0, na=-0.34, ne=150.0, ja=0.08, paw=(0.0, 0.0), trem=0.0, kneel=0.0, eye=1.0)
R_MEAN = dict(R_BASE, sy=20.0, pitch=0.03, na=-0.2, ne=140.0, ja=0.32, trem=0.3)
R_ROAR = dict(R_BASE, sy=-34.0, pitch=-0.14, na=-0.65, ne=175.0, ja=0.9, trem=1.0)
R_KO = dict(R_BASE, sy=150.0, pitch=0.07, na=0.42, ne=120.0, ja=0.22, kneel=1.0, eye=0.0)

def r_pose(who, emo, t, tt):
    if emo == "roar": p = _keys([(0, R_MEAN), (0.2, R_ROAR)], t)
    elif emo in ("angry", "mean", "guard", "determined"): p = dict(R_MEAN)
    elif emo == "punch":     # bite lunge
        p = _keys([(0, R_MEAN), (0.14, dict(R_MEAN, sx=-55.0, sy=8.0, na=-0.5, ne=118.0, ja=0.95)),
                   (0.26, dict(R_MEAN, sx=120.0, sy=26.0, na=0.15, ne=225.0, ja=0.04)), (0.62, R_MEAN)], t)
    elif emo == "swing":     # claw swipe with the near front leg
        p = _keys([(0, R_MEAN), (0.12, dict(R_MEAN, sx=-25.0, paw=(-40.0, -230.0), ja=0.6)),
                   (0.24, dict(R_MEAN, sx=70.0, paw=(200.0, -110.0), ja=0.7)), (0.52, R_MEAN)], t)
    elif emo == "hit":
        p = _keys([(0, R_MEAN), (0.07, dict(R_MEAN, sx=-75.0, sy=-12.0, pitch=-0.16, na=-0.75, ja=0.55, eye=0.3)),
                   (0.45, dict(R_MEAN, sx=-20.0))], t)
    elif emo == "ko":
        p = _keys([(0, dict(R_MEAN, sx=-60.0, na=-0.7, ja=0.5)), (0.45, R_KO), (0.55, dict(R_KO, sy=138.0)), (0.68, R_KO)], t)
    elif emo == "rise":
        p = _keys([(0, R_KO), (0.5, dict(R_MEAN, sy=80.0, kneel=0.5, eye=1.0, trem=0.8)), (1.0, dict(R_MEAN, trem=0.6))], t)
    else: p = dict(R_BASE)
    p["sy"] += math.sin(tt * 2.0) * 4
    return p

def r_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    p = _prev_blend(who, tt, emo, since, r_pose, 0.2)
    m = speaking(who, tt)
    if m > 0.05: p["ja"] = max(p["ja"], 0.1 + m * 0.5)
    ph = tt * 7.5 if walking else None
    cx, cy = p["sx"], -235 + p["sy"] + (math.sin(2 * ph) * 6 if walking else 0)
    def body_pt(px, py):        # rotate a body point by the pitch around the body centre
        c, s = math.cos(p["pitch"]), math.sin(p["pitch"])
        return (cx + px * c - py * s, cy + px * s + py * c)
    S = body_pt(175, -10); P = body_pt(-190, 0)
    feet = {"fn": (235, 0), "ff": (180, 0), "hn": (-150, 0), "hf": (-205, 0)}
    offs = {"fn": 0.0, "ff": math.pi, "hn": math.pi, "hf": 0.0}
    for k_ in feet:
        fx, fy = feet[k_]
        if walking: fx += math.cos(ph + offs[k_]) * 65; fy -= max(0, math.sin(ph + offs[k_])) * 50
        feet[k_] = (fx, fy)
    if p["paw"] != (0.0, 0.0): feet["fn"] = (feet["fn"][0] + p["paw"][0], feet["fn"][1] + p["paw"][1])
    legs = {}
    for k_, root, l1, l2, bend in (("fn", S, 135, 140, 1), ("ff", (S[0] - 18, S[1] - 8), 135, 140, 1),
                                   ("hn", P, 150, 150, -1), ("hf", (P[0] - 18, P[1] - 8), 150, 150, -1)):
        j_, e_ = _ik(root, feet[k_], l1, l2, bend); legs[k_] = (root, j_, e_)
    na = p["na"] + p["pitch"]
    nb = body_pt(225, -55)
    N = (nb[0] + math.cos(na) * p["ne"], nb[1] + math.sin(na) * p["ne"])
    f = walking or CAST[who].get("facing", -1); sc = CAST[who]["look"].get("scale", 1.0)
    tr = p["trem"] * 4
    return dict(x=x + _jit(tt, 3, tr), dy=_jit(tt, 4, tr * 0.5), f=f, sc=sc, p=p, body_pt=body_pt, S=S, P=P, legs=legs, nb=nb, N=N, na=na,
                emo=emo, walking=walking)

def r_world(r, q):
    return (r["x"] + r["f"] * r["sc"] * q[0], GROUND + r["dy"] + r["sc"] * q[1])

def _claws(e, c=(0.85, 0.82, 0.72)):
    for q_ in (-1, 0, 1):
        ctx.new_path(); ctx.move_to(e[0] + 34 + q_ * 20, e[1] - 6); ctx.curve_to(e[0] + 56 + q_ * 20, e[1] - 4, e[0] + 64 + q_ * 20, e[1] + 6, e[0] + 60 + q_ * 20, e[1] + 10)
        ctx.line_to(e[0] + 34 + q_ * 20, e[1] + 6); ctx.close_path(); col(c); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()

def _rleg(leg, c, front, thick=1.0):
    root, j_, e_ = leg
    rlimb([root, j_, e_], [110 * thick, 58 * thick, 40 * thick] if not front else [92 * thick, 52 * thick, 38 * thick], c, 3.0)
    _knob(j_, 30 * thick, c)
    ellipse(e_[0] + 18, e_[1] - 4, 44 * thick, 18 * thick, c, EDGE, 3); _claws(e_)

def reptile(who, tt):
    r = r_rig(who, tt); lk = CAST[who]["look"]; p = r["p"]
    if r["x"] < -900 or r["x"] > W + 900: return None
    BODY = lk.get("body", (0.31, 0.33, 0.21)); BELLY = lk.get("belly", (0.6, 0.55, 0.38)); DK = tuple(v * 0.62 for v in BODY)
    soft_shadow(r["x"] + r["f"] * r["sc"] * 10, GROUND + 6, 420 * r["sc"], 34 * r["sc"], 0.55)
    if r["emo"] == "swing" and 0.08 < tt - emo_at(who, tt)[1] < 0.32:          # claw trail
        pts = [r_world(r_rig(who, tt - k * 0.012), r_rig(who, tt - k * 0.012)["legs"]["fn"][2]) for k in range(9)]
        for k in range(8): line([pts[k], pts[k + 1]], 30 * (1 - k / 8) * r["sc"], (1, 0.95, 0.85), 0.4 * (1 - k / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"])
    bp = r["body_pt"]
    # far legs
    _rleg(r["legs"]["hf"], DK, False); _rleg(r["legs"]["ff"], DK, True)
    # tail (S-wave)
    base = bp(-250, 10); pts = [base]; ang = math.pi + 0.18; seg = 72
    for k_ in range(8):
        ang += math.sin(tt * 2.4 - k_ * 0.7) * 0.07 + 0.02
        pts.append((pts[-1][0] + math.cos(ang) * seg, min(-12.0, pts[-1][1] + math.sin(ang) * seg)))
    rlimb(pts, [150, 120, 95, 74, 56, 40, 28, 18, 9], BODY, 3.5)
    for k_ in range(1, 7):
        tx_, ty_ = pts[k_]; h_ = 46 - k_ * 5
        ctx.new_path(); ctx.move_to(tx_ - 16, ty_ - 40 + k_ * 5); ctx.line_to(tx_ - 4, ty_ - 40 - h_ + k_ * 5); ctx.line_to(tx_ + 14, ty_ - 38 + k_ * 5); ctx.close_path()
        grad_fill((0.78, 0.74, 0.62), (0.45, 0.42, 0.34), ty_ - 90, ty_ - 30, lw=2)
    # body mass
    top = [bp(-280, 30), bp(-250, -75), bp(-150, -120), bp(-20, -135), bp(110, -125), bp(220, -95), bp(270, -40)]
    bot = [bp(260, 60), bp(160, 115), bp(0, 135), bp(-150, 120), bp(-270, 80)]
    def body_path():
        ctx.new_path(); ctx.move_to(*top[0])
        for i_ in range(1, len(top) - 1, 2): ctx.curve_to(*top[i_], *top[i_], *top[i_ + 1])
        ctx.curve_to(*bp(300, 10), *bp(290, 40), *bot[0])
        for i_ in range(1, len(bot) - 1, 2): ctx.curve_to(*bot[i_], *bot[i_], *bot[i_ + 1])
        ctx.curve_to(*bp(-300, 70), *bp(-300, 40), *top[0]); ctx.close_path()
    body_path(); g = cairo.LinearGradient(0, bp(0, -140)[1], 0, bp(0, 140)[1])
    g.add_color_stop_rgb(0, *tuple(v * 0.75 for v in BODY)); g.add_color_stop_rgb(0.35, *BODY); g.add_color_stop_rgb(0.72, *tuple(v * 0.95 for v in BELLY)); g.add_color_stop_rgb(1, *tuple(v * 0.6 for v in BELLY))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(4); ctx.stroke()
    ctx.save(); body_path(); ctx.clip()
    for row in range(7):                                         # scale texture
        for k_ in range(14):
            sx_, sy_ = bp(-300 + k_ * 44 + (row % 2) * 22, -130 + row * 34)
            ctx.new_path(); ctx.arc(sx_, sy_, 17, 0.15 * math.pi, 0.85 * math.pi); col(DK, 0.35); ctx.set_line_width(2.5); ctx.stroke()
    for k_ in range(7):                                          # belly plates
        a_, b_ = bp(-200 + k_ * 62, 70), bp(-195 + k_ * 62, 130); line([a_, b_], 3, tuple(v * 0.7 for v in BELLY), 0.6)
    for (q0, q1) in (((-120, -70), (-40, -20)), ((20, -100), (90, -60)), ((140, -20), (200, 30))):   # scars
        a_, b_ = bp(*q0), bp(*q1); line([a_, b_], 7, (0.55, 0.32, 0.3), 0.8); line([a_, b_], 2.5, (0.85, 0.6, 0.55), 0.8)
    if lk.get("armor"):                                          # adapted: overlapping metallic scutes
        for row, (y0_, n_, w_) in enumerate(((-118, 7, 74), (-72, 8, 70), (-26, 7, 66))):
            for k_ in range(n_):
                cx_, cy_ = bp(-250 + k_ * w_ + (row % 2) * 34, y0_)
                ctx.save(); ctx.translate(cx_, cy_); ctx.rotate(p["pitch"])
                ctx.new_path(); ctx.move_to(-w_ * 0.5, -18); ctx.line_to(0, -34); ctx.line_to(w_ * 0.5, -18); ctx.line_to(w_ * 0.42, 22); ctx.line_to(0, 30); ctx.line_to(-w_ * 0.42, 22); ctx.close_path()
                g = cairo.LinearGradient(-w_ * 0.5, -34, w_ * 0.3, 30); g.add_color_stop_rgb(0, 0.62, 0.66, 0.7); g.add_color_stop_rgb(0.45, 0.33, 0.36, 0.4); g.add_color_stop_rgb(1, 0.13, 0.14, 0.16)
                ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.5); ctx.stroke()
                line([(0, -30), (0, 26)], 3, (0.1, 0.1, 0.12), 0.6); line([(-w_ * 0.36, -16), (-4, -28)], 3, (0.9, 0.93, 0.97), 0.55)
                ctx.restore()
        gl_ = (tt * 0.6) % 1
        if gl_ < 0.3:
            a_, b_ = bp(-300 + gl_ * 2000, -140), bp(-240 + gl_ * 2000, 60); line([a_, b_], 22, (1, 1, 1), 0.22)
    ctx.restore()
    for k_ in range(9):                                          # dorsal spikes
        tx_, ty_ = bp(-240 + k_ * 58, -122 - math.sin((k_ + 0.5) / 9 * math.pi) * 14)
        h_ = 70 + math.sin(k_ / 8 * math.pi) * 45
        ctx.new_path(); ctx.move_to(tx_ - 22, ty_ + 14); ctx.line_to(tx_ + 6, ty_ - h_); ctx.line_to(tx_ + 24, ty_ + 14); ctx.close_path()
        grad_fill((0.86, 0.82, 0.7) if lk.get("armor") else (0.62, 0.6, 0.5), (0.35, 0.33, 0.27), ty_ - h_, ty_ + 14, lw=2.5)
    # near hind leg
    _rleg(r["legs"]["hn"], BODY, False, 1.08)
    # neck + head
    N = r["N"]; nb = r["nb"]
    rlimb([bp(170, -40), nb, N], [200, 170, 140], BODY, 4)
    ctx.save(); ctx.translate(*N); ctx.rotate(r["na"])
    ja = p["ja"]
    # mouth interior, lower jaw (hinged), skull
    ctx.save(); ctx.translate(10, 18); ctx.rotate(ja * 0.9)
    ctx.new_path(); ctx.move_to(-10, -6); ctx.line_to(230, -6); ctx.line_to(220, 30); ctx.line_to(30, 40); ctx.close_path(); col((0.32, 0.05, 0.07)); ctx.fill()
    ctx.new_path(); ctx.move_to(-20, 0); ctx.line_to(222, -4); ctx.curve_to(236, 2, 232, 20, 210, 30); ctx.curve_to(150, 44, 60, 50, -10, 42); ctx.close_path()
    grad_fill(tuple(v * 0.95 for v in BELLY), tuple(v * 0.55 for v in BODY), -4, 50)
    for k_ in range(8):
        tx_ = 40 + k_ * 23; ctx.new_path(); ctx.move_to(tx_, 0); ctx.line_to(tx_ + 6, -24 + (k_ % 2) * 6); ctx.line_to(tx_ + 12, 0); ctx.close_path(); col((0.95, 0.93, 0.84)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.5); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.move_to(-20, -52); ctx.curve_to(30, -78, 110, -70, 190, -36); ctx.curve_to(230, -22, 250, -6, 246, 10)
    ctx.curve_to(240, 20, 200, 22, 60, 22); ctx.curve_to(20, 28, -20, 30, -36, 10); ctx.curve_to(-44, -14, -36, -40, -20, -52); ctx.close_path()
    grad_fill(tuple(v * 0.8 for v in BODY), tuple(v * 0.9 for v in BELLY), -70, 26, lw=3.5)
    for k_ in range(8):
        tx_ = 56 + k_ * 23; ctx.new_path(); ctx.move_to(tx_, 20); ctx.line_to(tx_ + 6, 44 - (k_ % 2) * 6); ctx.line_to(tx_ + 12, 20); ctx.close_path(); col((0.95, 0.93, 0.84)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(1.5); ctx.stroke()
    ctx.new_path(); ctx.move_to(10, -50); ctx.curve_to(50, -72, 110, -66, 130, -48); col(DK); ctx.set_line_width(9); ctx.stroke()   # brow ridge
    for k_ in range(4):
        sx_ = -10 + k_ * 26; ctx.new_path(); ctx.move_to(sx_, -56 + k_ * 2); ctx.line_to(sx_ + 8, -92 + k_ * 6); ctx.line_to(sx_ + 18, -54 + k_ * 2); ctx.close_path(); grad_fill((0.62, 0.6, 0.5), DK, -92, -54, lw=2)
    eo = p["eye"]
    ellipse(82, -34, 22, 15, (0.08, 0.06, 0.05))
    if eo > 0.1:
        g = cairo.RadialGradient(82, -34, 2, 82, -34, 40); g.add_color_stop_rgba(0, 1, 0.6, 0.1, 0.55); g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        ctx.new_path(); ctx.arc(82, -34, 40, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        ctx.new_path(); ctx.save(); ctx.translate(82, -34); ctx.scale(15, 11 * eo); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        g = cairo.RadialGradient(78, -38, 1, 82, -34, 15); g.add_color_stop_rgb(0, 1, 0.92, 0.45); g.add_color_stop_rgb(1, 0.95, 0.45, 0.05)
        ctx.set_source(g); ctx.fill()
        ellipse(84, -34, 3, 9 * eo, (0.05, 0.02, 0.01)); circle(78, -38, 2.5, (1, 1, 1), a=0.9)
    else: line([(66, -34), (98, -33)], 3, (0.05, 0.03, 0.02))
    ellipse(228, -10, 6, 4, (0.08, 0.05, 0.04))
    ctx.restore()
    # near front leg
    _rleg(r["legs"]["fn"], BODY, True, 1.05)
    ctx.restore()
    HITPTS[who] = r_world(r, (N[0] + 60, N[1] - 10))
    hx, hy = r_world(r, (N[0] + 110, N[1] - 30))
    return (hx, hy - 170)

# ===================================================================== realistic hit effect
def draw_real_impact(px, py, k, big, metal, seed, fx=None):
    rnd = random.Random(seed)
    if fx == "spark": metal = True
    if fx == "lightpillar":                                                    # Excalibur: a column of white-blue light
        a_ = 1.0 - max(0.0, k - 0.5) / 0.5; hgt = 1500 * min(1.0, k * 5)
        g = cairo.LinearGradient(0, py + 420, 0, py + 420 - hgt); g.add_color_stop_rgba(0, 1, 1, 1, 0.95 * a_); g.add_color_stop_rgba(0.5, 0.6, 0.82, 1, 0.7 * a_); g.add_color_stop_rgba(1, 0.4, 0.6, 1, 0)
        ctx.new_path(); ctx.move_to(px - 150, py + 420); ctx.curve_to(px - 190, py + 100, px - 70, py + 420 - hgt * 0.7, px, py + 420 - hgt)
        ctx.curve_to(px + 70, py + 420 - hgt * 0.7, px + 190, py + 100, px + 150, py + 420); ctx.close_path(); ctx.set_source(g); ctx.fill()
        rr_ = random.Random(seed)
        for i_ in range(18):
            a2_ = rr_.uniform(0, 2 * math.pi); L_ = (300 + rr_.uniform(0, 500)) * min(1, k * 4)
            line([(px, py), (px + math.cos(a2_) * L_, py + math.sin(a2_) * L_)], 6, (0.85, 0.93, 1), 0.5 * a_)
        fx = None; metal = True
    if fx == "pillar":                                                         # column of holy fire from the ground
        a_ = 1.0 - max(0.0, k - 0.5) / 0.5; hgt = 1100 * min(1.0, k * 5)
        g = cairo.LinearGradient(0, py + 420, 0, py + 420 - hgt); g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.95 * a_); g.add_color_stop_rgba(0.5, 1, 0.6, 0.15, 0.7 * a_); g.add_color_stop_rgba(1, 1, 0.4, 0.05, 0)
        ctx.new_path(); ctx.move_to(px - 120, py + 420); ctx.curve_to(px - 160, py + 100, px - 60, py + 420 - hgt * 0.7, px, py + 420 - hgt)
        ctx.curve_to(px + 60, py + 420 - hgt * 0.7, px + 160, py + 100, px + 120, py + 420); ctx.close_path(); ctx.set_source(g); ctx.fill()
        _flames(px, py + 330, 130, 260, k * 3, a_, seed); fx = "fire"
    s_ = 1.5 if big else 1.0
    if k < 0.25:
        g = cairo.RadialGradient(px, py, 0, px, py, 170 * s_)
        g.add_color_stop_rgba(0, 1, 0.97, 0.9, 0.9 * (1 - k / 0.25)); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        ctx.new_path(); ctx.arc(px, py, 170 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    r_ = (40 + 300 * k) * s_
    ctx.new_path(); ctx.arc(px, py, r_, 0, 2 * math.pi); col((1, 1, 1), 0.7 * (1 - k)); ctx.set_line_width(16 * (1 - k) * s_ + 1); ctx.stroke()
    for i_ in range(14):
        a_ = rnd.uniform(0, 2 * math.pi); r0 = (30 + 200 * k) * s_; r1 = r0 + rnd.uniform(60, 160) * s_ * (1 - k)
        line([(px + math.cos(a_) * r0, py + math.sin(a_) * r0), (px + math.cos(a_) * r1, py + math.sin(a_) * r1)], 5 * (1 - k) + 1, (1, 1, 0.95), 0.8 * (1 - k))
    for i_ in range(22 if metal else 14):
        a_ = rnd.uniform(0, 2 * math.pi); v_ = rnd.uniform(300, 900) * s_; t_ = k * 0.45
        qx, qy = px + math.cos(a_) * v_ * t_, py + math.sin(a_) * v_ * t_ + 900 * t_ * t_
        c_ = (1, rnd.uniform(0.55, 0.85), 0.2) if metal else (0.85, 0.82, 0.78)
        if fx == "goo": c_ = (0.03, 0.02, 0.015)
        if fx == "fire": c_ = (1, rnd.uniform(0.45, 0.85), 0.1)
        if metal or fx == "fire": line([(qx, qy), (qx - math.cos(a_) * 26, qy - math.sin(a_) * 26)], 4, c_, 1 - k)
        else: circle(qx, qy, rnd.uniform(4, 10) * s_ * (1 - k * 0.5) * (1.6 if fx == "goo" else 1), c_, a=0.85 * (1 - k))
    if fx == "fire" and k < 0.6:
        g = cairo.RadialGradient(px, py, 0, px, py, 220 * s_); g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.8 * (1 - k / 0.6)); g.add_color_stop_rgba(1, 1, 0.35, 0.05, 0)
        ctx.new_path(); ctx.arc(px, py, 220 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

# ===================================================================== realistic facility + cinematic grade
HITPTS = {}

def _pipe(y, r, c=(0.3, 0.31, 0.33)):
    ctx.rectangle(-800, y - r, W + 1600, 2 * r)
    g = cairo.LinearGradient(0, y - r, 0, y + r); g.add_color_stop_rgb(0, *tuple(v * 0.6 for v in c)); g.add_color_stop_rgb(0.35, *tuple(min(1, v * 1.5) for v in c)); g.add_color_stop_rgb(1, *tuple(v * 0.35 for v in c))
    ctx.set_source(g); ctx.fill()
    for x_ in range(-760, W + 800, 330):
        ctx.rectangle(x_, y - r - 5, 22, 2 * r + 10); g = cairo.LinearGradient(0, y - r, 0, y + r); g.add_color_stop_rgb(0, 0.2, 0.2, 0.22); g.add_color_stop_rgb(0.4, 0.55, 0.56, 0.58); g.add_color_stop_rgb(1, 0.12, 0.12, 0.13)
        ctx.set_source(g); ctx.fill()

def _blast_door(cx_, label, state, tt):
    """state: closed / open (dark, empty cell) / torn (bent slab, claw gouges)."""
    x0, x1, y0, y1 = cx_ - 230, cx_ + 230, 560, 1340
    ctx.rectangle(x0 - 50, y0 - 50, x1 - x0 + 100, y1 - y0 + 50)                     # frame
    grad_fill((0.22, 0.23, 0.25), (0.15, 0.15, 0.17), y0 - 50, y1, lw=4)
    ctx.save(); ctx.rectangle(x0 - 50, y0 - 50, x1 - x0 + 100, 40); ctx.clip()
    for i in range(int(x0) - 120, int(x1) + 120, 46):
        ctx.new_path(); ctx.move_to(i, y0 - 10); ctx.line_to(i + 23, y0 - 10); ctx.line_to(i + 63, y0 - 50); ctx.line_to(i + 40, y0 - 50); ctx.close_path(); col((0.85, 0.66, 0.08)); ctx.fill()
    ctx.restore()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); col((0.02, 0.02, 0.025)); ctx.fill()           # recess
    if state == "closed":
        for s_, (a_, b_) in enumerate(((x0, cx_), (cx_, x1))):
            ctx.rectangle(a_ + 4, y0 + 4, b_ - a_ - 8, y1 - y0 - 4)
            g = cairo.LinearGradient(a_, 0, b_, 0); g.add_color_stop_rgb(0, 0.36, 0.38, 0.41); g.add_color_stop_rgb(0.5, 0.5, 0.52, 0.55); g.add_color_stop_rgb(1, 0.3, 0.31, 0.34)
            ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(3); ctx.stroke()
            for q_ in range(5): line([(a_ + 30, y0 + 90 + q_ * 150), (b_ - 30, y0 + 90 + q_ * 150)], 5, (0.24, 0.25, 0.27), 0.8)
            for q_ in range(5): line([(a_ + 30, y0 + 94 + q_ * 150), (b_ - 30, y0 + 94 + q_ * 150)], 2, (0.65, 0.67, 0.7), 0.5)
        txt(label, cx_, y0 + 360, 120, (0.75, 0.15, 0.12), 0, None, alpha=0.75)
    else:
        g = cairo.RadialGradient(cx_, y1 - 200, 20, cx_, y1 - 200, 420)
        g.add_color_stop_rgba(0, 0.55, 0.05, 0.04, 0.55 if state == "torn" else 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()
        if state == "goo":                                                               # corroded by SCP-106: black rot dripping down
            for k_ in range(14):
                rnd = random.Random(k_ * 7 + int(cx_)); gx_ = rnd.uniform(x0 - 60, x1 + 60); gl_ = rnd.uniform(80, 420) * (0.85 + 0.15 * math.sin(tt * 1.3 + k_))
                ctx.new_path(); ctx.move_to(gx_ - 14, y0 - 50); ctx.curve_to(gx_ - 12, y0 + gl_ * 0.6, gx_ - 8, y0 + gl_, gx_, y0 + gl_ + 10)
                ctx.curve_to(gx_ + 8, y0 + gl_, gx_ + 12, y0 + gl_ * 0.6, gx_ + 14, y0 - 50); ctx.close_path(); col((0.03, 0.02, 0.015), 0.85); ctx.fill()
            for k_ in range(5):
                rnd = random.Random(k_ + 99); ex_, ey_, er_ = rnd.uniform(x0 - 120, x1 + 120), rnd.uniform(y0, y1 - 100), rnd.uniform(30, 70)
                g = cairo.RadialGradient(ex_, ey_, 0, ex_, ey_, er_); g.add_color_stop_rgba(0, 0.03, 0.02, 0.01, 0.8); g.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 0)
                ctx.new_path(); ctx.arc(ex_, ey_, er_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        if state == "open":
            ctx.rectangle(x0 + 4, y0 + 4, 40, y1 - y0 - 4); grad_fill((0.36, 0.38, 0.41), (0.25, 0.26, 0.28), y0, y1, lw=3)
            ctx.rectangle(x1 - 44, y0 + 4, 40, y1 - y0 - 4); grad_fill((0.36, 0.38, 0.41), (0.25, 0.26, 0.28), y0, y1, lw=3)
        elif state == "torn":
            for k_ in range(4):                                                         # claw gouges on the frame and wall
                a_ = (x1 + 20 + k_ * 26, y0 + 40 + k_ * 12); b_ = (x1 + 120 + k_ * 26, y0 + 380 + k_ * 12)
                line([a_, b_], 14, (0.06, 0.06, 0.07)); line([(a_[0] + 5, a_[1]), (b_[0] + 5, b_[1])], 3, (0.6, 0.62, 0.66), 0.7)
            ctx.save(); ctx.translate(x0 - 40, y1); ctx.rotate(-0.42)                    # door slab ripped out, leaning
            ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(0, -700); ctx.curve_to(120, -720, 200, -600, 240, -650); ctx.line_to(250, 0); ctx.close_path()
            g = cairo.LinearGradient(0, 0, 250, 0); g.add_color_stop_rgb(0, 0.3, 0.31, 0.34); g.add_color_stop_rgb(0.6, 0.5, 0.52, 0.55); g.add_color_stop_rgb(1, 0.26, 0.27, 0.3)
            ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(4); ctx.stroke()
            ctx.new_path(); ctx.arc(150, -420, 60, 0, 2 * math.pi); col((0.2, 0.2, 0.22)); ctx.fill()
            ctx.restore()
        for i_ in range(6):                                                              # debris
            rnd = random.Random(i_ + int(cx_))
            dx_, s_ = rnd.uniform(-260, 260), rnd.uniform(10, 26)
            ctx.new_path(); ctx.move_to(cx_ + dx_ - s_, 1362); ctx.line_to(cx_ + dx_, 1362 - s_ * 1.2); ctx.line_to(cx_ + dx_ + s_ * 1.3, 1362); ctx.close_path()
            grad_fill((0.42, 0.43, 0.45), (0.2, 0.2, 0.22), 1362 - s_ * 1.2, 1362, lw=2)
    rrect(cx_ - 120, y0 - 150, 240, 70, 6); grad_fill((0.1, 0.1, 0.11), (0.05, 0.05, 0.06), y0 - 150, y0 - 80, lw=3)
    txt("CELL " + label, cx_, y0 - 115, 36, (1, 0.3, 0.25) if state != "closed" else (0.85, 0.86, 0.82))

def draw_site(tt, breach, doors=None, sign=None):
    ctx.rectangle(-800, -800, W + 1600, H + 1600)
    g = cairo.LinearGradient(0, 0, 0, 1360); g.add_color_stop_rgb(0, 0.08, 0.085, 0.1); g.add_color_stop_rgb(0.55, 0.2, 0.21, 0.23); g.add_color_stop_rgb(1, 0.26, 0.27, 0.29)
    ctx.set_source(g); ctx.fill()
    for i in range(-720, W + 800, 360):                                                  # concrete panels
        line([(i, 0), (i, 1360)], 5, (0.06, 0.06, 0.07), 0.8); line([(i + 4, 0), (i + 4, 1360)], 2, (0.4, 0.41, 0.43), 0.35)
        for j in (420, 900): line([(i, j), (i + 360, j)], 4, (0.07, 0.07, 0.08), 0.6)
        for j in (40, 470, 950): circle(i + 30, j, 6, (0.1, 0.1, 0.11)); circle(i + 330, j, 6, (0.1, 0.1, 0.11))
    rnd = random.Random(7)
    for _ in range(22):                                                                  # stains
        sx_, sy_, r_ = rnd.uniform(-700, W + 700), rnd.uniform(300, 1300), rnd.uniform(40, 160)
        g = cairo.RadialGradient(sx_, sy_, 0, sx_, sy_, r_); g.add_color_stop_rgba(0, 0.02, 0.02, 0.02, 0.22); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.new_path(); ctx.arc(sx_, sy_, r_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    _pipe(170, 34); _pipe(250, 20, (0.36, 0.2, 0.16))
    for (lb_, cx_, st_) in (doors or (("096", 170, "open" if breach else "closed"), ("682", 880, "torn" if breach else "closed"))):
        _blast_door(cx_, lb_, st_, tt)
    if sign:                                                                             # sector sign on the wall
        rrect(395, 250, 290, 96, 8); grad_fill((0.85, 0.68, 0.1), (0.7, 0.54, 0.06), 250, 346, lw=4); txt(sign, 540, 298, 54, (0.08, 0.08, 0.08))
    ctx.rectangle(-800, 1290, W + 1600, 70)                                               # hazard band
    col((0.78, 0.6, 0.07)); ctx.fill()
    ctx.save(); ctx.rectangle(-800, 1290, W + 1600, 70); ctx.clip()
    for i in range(-860, W + 860, 80):
        ctx.new_path(); ctx.move_to(i, 1360); ctx.line_to(i + 40, 1360); ctx.line_to(i + 110, 1290); ctx.line_to(i + 70, 1290); ctx.close_path(); col((0.08, 0.08, 0.09)); ctx.fill()
    ctx.restore()
    ctx.rectangle(-800, 1290, W + 1600, 70); g = cairo.LinearGradient(0, 1290, 0, 1360); g.add_color_stop_rgba(0, 1, 1, 1, 0.15); g.add_color_stop_rgba(1, 0, 0, 0, 0.45); ctx.set_source(g); ctx.fill()
    ctx.rectangle(-800, 1360, W + 1600, H + 1600)                                         # floor
    g = cairo.LinearGradient(0, 1360, 0, 2100); g.add_color_stop_rgb(0, 0.13, 0.135, 0.15); g.add_color_stop_rgb(1, 0.22, 0.225, 0.24); ctx.set_source(g); ctx.fill()
    vx, vy = 540, 700
    for i in range(-14, 15):
        x_ = 540 + i * 190; k_ = (1360 - vy) / (2300 - vy)
        line([(vx + (x_ - vx) * k_, 1360), (x_, 2300)], 3, (0.06, 0.06, 0.07), 0.7)
    for j, y_ in enumerate((1400, 1460, 1545, 1665, 1830, 2060)): line([(-800, y_), (W + 800, y_)], 3, (0.06, 0.06, 0.07), 0.55)
    flick = 1.0
    if breach: flick = 0.35 if (int(tt * 9) % 13 in (0, 3)) else 0.8
    for lx in (170, 880):                                                                # ceiling lights + cones
        rrect(lx - 110, 60, 220, 24, 6); col((0.85, 0.9, 0.95) if flick > 0.5 else (0.4, 0.42, 0.45)); ctx.fill()
        ctx.new_path(); ctx.move_to(lx - 100, 84); ctx.line_to(lx + 100, 84); ctx.line_to(lx + 430, 1560); ctx.line_to(lx - 430, 1560); ctx.close_path()
        g = cairo.LinearGradient(0, 84, 0, 1560); g.add_color_stop_rgba(0, 0.85, 0.92, 1, 0.16 * flick); g.add_color_stop_rgba(1, 0.85, 0.92, 1, 0.02 * flick); ctx.set_source(g); ctx.fill()
        ctx.save(); ctx.translate(lx, 1500); ctx.scale(430, 110)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0.8, 0.88, 1, 0.12 * flick); g.add_color_stop_rgba(1, 0.8, 0.88, 1, 0)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    if breach:
        for bx in (520, -150, 1230):                                                    # rotating alarm beacons + beams
            ctx.save(); ctx.translate(bx, 330)
            rrect(-34, -10, 68, 30, 6); col((0.12, 0.12, 0.13)); ctx.fill()
            ctx.new_path(); ctx.arc(0, -10, 30, math.pi, 2 * math.pi); col((0.9, 0.1, 0.06)); ctx.fill()
            a_ = tt * 5.5 + bx
            for s_ in (0, math.pi):
                ang = a_ + s_; dx_ = math.cos(ang)
                if dx_ > -0.2:
                    ctx.new_path(); ctx.move_to(0, -12); ctx.line_to(math.sin(ang) * 1400 - 160, 1300); ctx.line_to(math.sin(ang) * 1400 + 160, 1300); ctx.close_path()
                    g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgba(0, 1, 0.12, 0.05, 0.3 * (dx_ + 0.2)); g.add_color_stop_rgba(1, 1, 0.1, 0.05, 0.0); ctx.set_source(g); ctx.fill()
            g = cairo.RadialGradient(0, -10, 0, 0, -10, 130); g.add_color_stop_rgba(0, 1, 0.2, 0.1, 0.6); g.add_color_stop_rgba(1, 1, 0.1, 0.05, 0)
            ctx.new_path(); ctx.arc(0, -10, 130, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
        for q_ in range(36):                                                             # smoke / dust drifting
            rnd = random.Random(q_ * 13)
            px_ = (rnd.uniform(-600, W + 600) + tt * rnd.uniform(8, 30)) % (W + 1200) - 600
            py_ = rnd.uniform(300, 1500) - (tt * rnd.uniform(5, 18)) % 300
            r_ = rnd.uniform(60, 220)
            g = cairo.RadialGradient(px_, py_, 0, px_, py_, r_); g.add_color_stop_rgba(0, 0.5, 0.45, 0.45, 0.05); g.add_color_stop_rgba(1, 0.5, 0.45, 0.45, 0)
            ctx.new_path(); ctx.arc(px_, py_, r_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

_GRAIN = []
def cine_grade(tt, red=False):
    if not _GRAIN:
        for s_ in range(6):
            a = (np.random.RandomState(s_).rand(H // 3, W // 3) * 255).astype(np.uint8)
            argb = np.zeros((H // 3, W // 3, 4), np.uint8); argb[..., 0] = a; argb[..., 1] = a; argb[..., 2] = a; argb[..., 3] = 255
            _GRAIN.append(cairo.ImageSurface.create_for_data(memoryview(argb.copy()), cairo.FORMAT_ARGB32, W // 3, H // 3))
    if red:
        ctx.set_source_rgba(0.8, 0.02, 0.02, 0.07 + 0.06 * (0.5 + 0.5 * math.sin(tt * 5.5))); ctx.paint()
    g = cairo.RadialGradient(W / 2, H * 0.55, min(W, H) * 0.35, W / 2, H * 0.55, max(W, H) * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.72)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.scale(3, 3); ctx.set_source_surface(_GRAIN[int(tt * 30) % 6], 0, 0); ctx.paint_with_alpha(0.045); ctx.restore()

# ===================================================================== GUARDIAN (SCP-001 "The Gate Guardian" style)
# Winged humanoid of light with a flaming sword. Same skeleton as "lanky"; upright poses; look: scale.
# Emotions: normal, guard, roar (sword raised), punch (horizontal slash, contact 0.20 s), swing (overhead chop, 0.24 s),
#           hit, kneel, rise, descend (lands from the sky in 1.0 s), ascend (flies up).
G_STAND = dict(L_STAND, hip=(0, -340), lean=0.03, nk=0.0, hn=(150, -300), hf=(-40, -250), fn=(45, 0), ff=(-45, 0), sa=-1.25, wing=0.35, glow=1.0, jaw=0.0, trem=0.0)
G_GUARD = dict(G_STAND, hip=(0, -322), lean=0.1, hn=(150, -420), hf=(105, -395), sa=-1.62, fn=(85, 0), ff=(-75, 0), wing=0.7)
G_KNEEL = dict(G_GUARD, hip=(-10, -200), lean=0.25, nk=0.15, hn=(170, -150), hf=(60, -170), sa=0.25, fn=(150, 0), ff=(-170, 0), wing=0.4, glow=0.7)

def g_pose(who, emo, t, tt):
    if emo in ("guard", "angry", "mean", "determined"): p = dict(G_GUARD)
    elif emo == "roar":
        p = _keys([(0, G_GUARD), (0.3, dict(G_GUARD, hip=(0, -345), lean=-0.05, nk=-0.25, hn=(90, -660), hf=(-120, -420), sa=-1.6, wing=1.0, glow=1.5))], t)
    elif emo == "punch":
        p = _keys([(0, G_GUARD), (0.10, dict(G_GUARD, hip=(-20, -330), lean=-0.05, hn=(-60, -560), hf=(-40, -520), sa=-2.6, wing=0.9)),
                   (0.20, dict(G_GUARD, hip=(60, -300), lean=0.35, hn=(300, -360), hf=(160, -330), sa=0.1, fn=(150, 0), ff=(-60, 0), wing=1.0, glow=1.3)),
                   (0.5, G_GUARD)], t)
    elif emo == "swing":
        p = _keys([(0, G_GUARD), (0.13, dict(G_GUARD, hip=(-10, -345), lean=-0.1, nk=-0.2, hn=(0, -720), hf=(-20, -700), sa=-2.9, wing=1.0)),
                   (0.24, dict(G_GUARD, hip=(70, -280), lean=0.45, hn=(290, -260), hf=(240, -260), sa=0.55, fn=(160, 0), wing=1.0, glow=1.5)),
                   (0.6, G_GUARD)], t)
    elif emo == "hit":
        p = _keys([(0, G_GUARD), (0.07, dict(G_GUARD, hip=(-60, -325), lean=-0.25, nk=-0.3, hn=(30, -500), hf=(-120, -420), sa=-2.0, glow=0.7)), (0.45, G_GUARD)], t)
    elif emo == "kneel":
        p = _keys([(0, dict(G_GUARD, hip=(-60, -325), lean=-0.25, sa=-2.0)), (0.3, G_KNEEL)], t)
    elif emo == "rise":
        p = _keys([(0, G_KNEEL), (0.6, dict(G_GUARD, glow=1.4, wing=1.0)), (0.9, G_GUARD)], t)
    elif emo == "descend":
        p = _keys([(0, dict(G_GUARD, lift=1900.0, wing=1.0, glow=1.6, hn=(120, -520), sa=-1.6)), (0.9, dict(G_GUARD, lift=0.0, wing=1.0, glow=1.6)),
                   (1.05, dict(G_KNEEL, wing=1.0, glow=1.6)), (1.5, dict(G_GUARD, wing=0.8, glow=1.2))], t)
    elif emo == "parry":     # blocks with the blade (contact 0.1 s)
        blk = dict(G_GUARD, hn=(175, -430), hf=(140, -410), sa=-1.8, lean=0.02)
        p = _keys([(0, G_GUARD), (0.07, blk), (0.14, dict(blk, hip=(-35, -318), lean=-0.12, sa=-2.0, glow=1.4)), (0.5, blk)], t)
    elif emo == "dash":      # flies forward low, sword trailing (pair it with a dash MOVE)
        p = dict(G_GUARD, hip=(30, -300), lean=0.5, nk=-0.2, hn=(70, -250), hf=(-10, -260), sa=2.5, wing=1.0, glow=1.5)
    elif emo == "slam":      # leaps and drives the sword into the ground (contact 0.42 s)
        dn = dict(G_KNEEL, hip=(30, -215), lean=0.42, hn=(230, -215), hf=(200, -225), sa=0.95, wing=1.0, glow=1.9)
        p = _keys([(0, G_GUARD), (0.25, dict(G_GUARD, lift=320.0, hip=(0, -345), lean=-0.08, hn=(60, -700), hf=(20, -690), sa=-1.57, wing=1.0, glow=1.5)),
                   (0.42, dn), (1.4, dict(dn, wing=0.8, glow=1.4))], t)
    elif emo == "ascend":
        p = _keys([(0, G_GUARD), (0.3, dict(G_GUARD, hip=(0, -280), wing=1.0, glow=1.4)), (1.6, dict(G_STAND, lift=2400.0, wing=1.0, glow=1.6))], t)
    elif emo == "throw":     # far hand hurls what it holds (release 0.3 s)
        p = _keys([(0, G_GUARD), (0.15, dict(G_GUARD, hip=(-15, -330), lean=-0.12, hf=(-190, -470))),
                   (0.3, dict(G_GUARD, hip=(40, -308), lean=0.32, hf=(250, -430), fn=(140, 0))), (0.75, G_GUARD)], t)
    elif emo == "present":   # holds the far hand up (a flaming pumpkin), sword low
        p = dict(G_GUARD, hf=(120, -560), hn=(120, -300), sa=0.9, lean=0.0)
    elif emo == "fall":      # knocked down to one knee, head/torso slumped
        p = _keys([(0, dict(G_GUARD, hip=(-60, -325), lean=-0.25, sa=-2.0)), (0.35, dict(G_KNEEL, lean=0.55, hn=(150, -60), hf=(60, -90), sa=0.6, glow=0.4))], t)
    else: p = dict(G_STAND)
    fl = math.sin(tt * 2.3) * 0.08
    p["wing"] = min(1.0, p["wing"] + fl * p["wing"])
    p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 1.9) * 3)
    return p

GOLD, GOLD_D, GOLD_E = (0.99, 0.93, 0.72), (0.86, 0.68, 0.36), (0.5, 0.34, 0.12)

def _wing(A, ang, length, shade, tt, seed):
    d = (math.cos(ang), math.sin(ang)); perp = (d[1], -d[0])
    if perp[1] < 0: perp = (-perp[0], -perp[1])
    E = (A[0] + d[0] * length * 0.42, A[1] + d[1] * length * 0.42)
    T = (A[0] + d[0] * length, A[1] + d[1] * length)
    body = tuple(v * shade for v in GOLD); dk = tuple(v * shade for v in GOLD_D)
    mid = _lp(A, T, 0.55); g = cairo.RadialGradient(mid[0], mid[1], 10, mid[0], mid[1], length * 0.75)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.35 * shade); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.new_path(); ctx.arc(mid[0], mid[1], length * 0.75, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for row, (n_, lk_, w_) in enumerate(((10, 0.9, 46), (8, 0.55, 48), (6, 0.32, 44))):   # primaries, secondaries, coverts
        for i in range(n_ - 1, -1, -1):
            u = 0.12 + 0.88 * i / max(1, n_ - 1)
            R = _lp(A, T, u) if u > 0.42 else _lp(A, E, u / 0.42)
            fd = (perp[0] * 0.85 - d[0] * 0.25 * (1 - u), perp[1] * 0.85 - d[1] * 0.25 * (1 - u))
            fl_ = (90 + 170 * u) * lk_ * (1 + 0.04 * math.sin(tt * 3 + i + seed))
            tip = (R[0] + fd[0] * fl_, R[1] + fd[1] * fl_)
            q = (fd[1], -fd[0])
            ctx.new_path(); ctx.move_to(R[0] + q[0] * w_ * 0.5, R[1] + q[1] * w_ * 0.5)
            ctx.curve_to(R[0] + q[0] * w_ * 0.6 + fd[0] * fl_ * 0.6, R[1] + q[1] * w_ * 0.6 + fd[1] * fl_ * 0.6, tip[0] + q[0] * 6, tip[1] + q[1] * 6, tip[0], tip[1])
            ctx.curve_to(tip[0] - q[0] * 8, tip[1] - q[1] * 8, R[0] - q[0] * w_ * 0.5 + fd[0] * fl_ * 0.5, R[1] - q[1] * w_ * 0.5 + fd[1] * fl_ * 0.5, R[0] - q[0] * w_ * 0.5, R[1] - q[1] * w_ * 0.5)
            ctx.close_path()
            g = cairo.LinearGradient(R[0], R[1], tip[0], tip[1]); g.add_color_stop_rgb(0, *body); g.add_color_stop_rgb(1, *dk)
            ctx.set_source(g); ctx.fill_preserve(); col(tuple(v * shade for v in GOLD_E), 0.45); ctx.set_line_width(1.4); ctx.stroke()
            line([R, _lp(R, tip, 0.8)], 1.2, tuple(v * shade for v in GOLD_E), 0.5)
    rlimb([A, E, T], [30, 20, 8], body, 2.0, tuple(v * shade for v in GOLD_E))

def _sword(h, sa, tt, scale_glow=1.0):
    d = (math.cos(sa), math.sin(sa)); q = (-d[1], d[0]); L = 330
    tip = (h[0] + d[0] * L, h[1] + d[1] * L)
    g = cairo.RadialGradient(*_lp(h, tip, 0.55), 10, *_lp(h, tip, 0.55), 260 * scale_glow)
    g.add_color_stop_rgba(0, 1, 0.6, 0.15, 0.45); g.add_color_stop_rgba(1, 1, 0.4, 0.05, 0)
    ctx.new_path(); ctx.arc(*_lp(h, tip, 0.55), 260 * scale_glow, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for k in range(13):                                                  # flames rise along the blade
        b = _lp(h, tip, 0.15 + 0.85 * k / 12)
        hh = (34 + 34 * abs(math.sin(tt * 13 + k * 1.7))) * (1.15 - 0.5 * k / 12)
        sw = math.sin(tt * 9 + k) * 10
        for (cc, sz) in (((1, 0.42, 0.05), 1.0), ((1, 0.88, 0.35), 0.55)):
            ctx.new_path(); ctx.move_to(b[0] - 13 * sz, b[1]); ctx.curve_to(b[0] - 12 * sz, b[1] - hh * 0.5 * sz, b[0] + sw - 4, b[1] - hh * 0.8 * sz, b[0] + sw, b[1] - hh * sz)
            ctx.curve_to(b[0] + sw + 4, b[1] - hh * 0.8 * sz, b[0] + 12 * sz, b[1] - hh * 0.5 * sz, b[0] + 13 * sz, b[1]); ctx.close_path()
            col(cc, 0.85); ctx.fill()
    ctx.new_path(); ctx.move_to(h[0] + q[0] * 11, h[1] + q[1] * 11); ctx.line_to(tip[0], tip[1]); ctx.line_to(h[0] - q[0] * 11, h[1] - q[1] * 11); ctx.close_path()
    g = cairo.LinearGradient(h[0] + q[0] * 11, h[1] + q[1] * 11, h[0] - q[0] * 11, h[1] - q[1] * 11)
    g.add_color_stop_rgb(0, 1, 0.75, 0.3); g.add_color_stop_rgb(0.5, 1, 1, 0.92); g.add_color_stop_rgb(1, 1, 0.6, 0.2); ctx.set_source(g); ctx.fill()
    line([(h[0] + q[0] * 38, h[1] + q[1] * 38), (h[0] - q[0] * 38, h[1] - q[1] * 38)], 12, (0.55, 0.38, 0.12))      # cross-guard
    line([(h[0] + q[0] * 38, h[1] + q[1] * 38), (h[0] - q[0] * 38, h[1] - q[1] * 38)], 5, (1, 0.85, 0.45))
    line([h, (h[0] - d[0] * 60, h[1] - d[1] * 60)], 12, (0.4, 0.26, 0.1))                                           # grip
    circle(h[0] - d[0] * 66, h[1] - d[1] * 66, 9, (1, 0.8, 0.35), (0.45, 0.3, 0.1), 2)
    return tip

def _sleeve(sh, el, c):
    d = (el[0] - sh[0], el[1] - sh[1]); L = math.hypot(*d) or 1; d = (d[0] / L, d[1] / L); q = (-d[1], d[0])
    cuff = (el[0] + d[0] * 40, el[1] + d[1] * 40)
    ctx.new_path(); ctx.move_to(sh[0] + q[0] * 30, sh[1] + q[1] * 30); ctx.curve_to(*_lp(sh, cuff, 0.5), *(cuff[0] + q[0] * 34, cuff[1] + q[1] * 34), *(cuff[0] + q[0] * 36, cuff[1] + q[1] * 36))
    ctx.line_to(cuff[0] - q[0] * 33, cuff[1] - q[1] * 33); ctx.curve_to(*(cuff[0] - q[0] * 30, cuff[1] - q[1] * 30), *_lp(sh, cuff, 0.4), sh[0] - q[0] * 30, sh[1] - q[1] * 30); ctx.close_path()
    g = cairo.LinearGradient(sh[0], sh[1], cuff[0], cuff[1]); g.add_color_stop_rgb(0, 1, 0.98, 0.9); g.add_color_stop_rgb(1, *c)
    ctx.set_source(g); ctx.fill_preserve(); col(GOLD_E); ctx.set_line_width(2.2); ctx.stroke()
    line([(cuff[0] + q[0] * 35, cuff[1] + q[1] * 35), (cuff[0] - q[0] * 32, cuff[1] - q[1] * 32)], 6, (0.8, 0.55, 0.18))

def g_tip_world(who, tt):
    r = l_rig(who, tt); d = (math.cos(r["sa"]), math.sin(r["sa"]))
    return l_world(r, (r["hn"][0] + d[0] * 330, r["hn"][1] + d[1] * 330))

def guardian(who, tt):
    r = l_rig(who, tt)
    if r["x"] < -700 or r["x"] > W + 700: return None
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    cw = l_world(r, _lp(hip, neck, 0.7))
    gl = r["glow"]
    g = cairo.RadialGradient(cw[0], cw[1], 20, cw[0], cw[1], 720 * r["sc"])                  # holy light around it
    g.add_color_stop_rgba(0, 1, 0.93, 0.65, min(0.6, 0.32 * gl)); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.new_path(); ctx.arc(cw[0], cw[1], 720 * r["sc"], 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    if r["lift"] < 400: soft_shadow(r["x"], GROUND + 4, 130 * r["sc"] * (1 - r["lift"] / 500), 22 * r["sc"], 0.5)
    em = r["emo"]
    if em in ("punch", "swing", "slam", "dash"):                                           # trail of fire behind the blade
        pts = [g_tip_world(who, tt - k * 0.012) for k in range(10)]
        if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 150:
            for k in range(9):
                line([pts[k], pts[k + 1]], 46 * (1 - k / 9) * r["sc"], (1, 0.5, 0.1), 0.55 * (1 - k / 9))
                line([pts[k], pts[k + 1]], 18 * (1 - k / 9) * r["sc"], (1, 0.95, 0.7), 0.7 * (1 - k / 9))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(0, -r["lift"])
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    A = tp(0.86, -26); ws_ = r["wing"]
    for (base_f, base_s, shade, dx_) in ((-2.55, -2.0, 0.72, 14), (2.25, 2.78, 0.72, 14), (-2.6, -2.08, 1.0, 0), (2.2, 2.7, 1.0, 0)):
        ang = _lp(base_f, base_s, ws_) + math.sin(tt * 2.3 + dx_) * 0.06
        _wing((A[0] + dx_, A[1] - dx_ * 0.5), ang, (300 + 260 * ws_) * (0.92 if shade < 1 else 1.0), shade, tt, dx_)
    rlimb([shf, r["ef"], r["hf"]], [32, 26, 20], GOLD_D, 2.2, GOLD_E); ellipse(r["hf"][0], r["hf"][1], 17, 15, GOLD_D, GOLD_E, 2)    # far arm
    _sleeve(shf, r["ef"], GOLD_D)
    rlimb([(hip[0] - 8, hip[1]), r["kf"], r["ff"]], [46, 32, 22], GOLD_D, 2.2, GOLD_E)                                            # far leg
    rlimb([hip, r["kn"], r["fn"]], [48, 34, 24], GOLD, 2.2, GOLD_E)                                                                # near leg
    for ft in (r["ff"], r["fn"]): ellipse(ft[0] + 14, ft[1] - 6, 32, 11, GOLD_D, GOLD_E, 2)
    hem_y = max(r["kn"][1], r["kf"][1]) + 70
    xs = [r["kn"][0], r["kf"][0], hip[0]]
    robe = [tp(0.0, -62), tp(0.0, 66), (max(xs) + 70, hem_y - 10), (_lp(r["kn"], r["kf"], 0.5)[0], hem_y + 14), (min(xs) - 70, hem_y)]
    smooth_path(robe); g = cairo.LinearGradient(min(xs) - 70, 0, max(xs) + 70, 0); g.add_color_stop_rgb(0, *GOLD_D); g.add_color_stop_rgb(0.55, 1, 0.98, 0.9); g.add_color_stop_rgb(1, *GOLD)
    ctx.set_source(g); ctx.fill_preserve(); col(GOLD_E); ctx.set_line_width(2.5); ctx.stroke()
    for k_ in range(4):                                                                                # robe folds
        a_ = _lp(tp(0.0, -40), tp(0.0, 50), k_ / 3); b_ = (_lp(robe[4], robe[2], k_ / 3)[0], hem_y - 6)
        line([a_, b_], 2.2, GOLD_E, 0.35)
    body = [tp(0.02, -48), tp(0.5, -46), tp(0.92, -58), tp(1.0, -24), tp(1.0, 30), tp(0.9, 62), tp(0.55, 52), tp(0.02, 50)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -60), *tp(0.5, 64)); g.add_color_stop_rgb(0, *GOLD_D); g.add_color_stop_rgb(0.6, 1, 0.99, 0.93); g.add_color_stop_rgb(1, *GOLD)
    ctx.set_source(g); ctx.fill_preserve(); col(GOLD_E); ctx.set_line_width(2.5); ctx.stroke()
    line([tp(0.08, -46), tp(0.08, 50)], 10, (0.8, 0.55, 0.18)); line([tp(0.08, -46), tp(0.08, 50)], 3, (1, 0.9, 0.6))   # sash
    line([tp(0.98, 30), tp(0.45, -40)], 8, (0.8, 0.55, 0.18), 0.9)
    rlimb([tp(0.92, 4), head], [30, 26], GOLD, 2.2, GOLD_E)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    for k_ in range(12):                                                                            # crown of light
        a_ = k_ / 12 * 2 * math.pi + tt * 0.3; L_ = 150 + 30 * math.sin(tt * 2 + k_ * 1.3)
        ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(math.cos(a_ - 0.06) * L_, math.sin(a_ - 0.06) * L_); ctx.line_to(math.cos(a_ + 0.06) * L_, math.sin(a_ + 0.06) * L_); ctx.close_path()
        g = cairo.RadialGradient(0, 0, 30, 0, 0, L_); g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.45 * min(1.2, gl)); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.save(); ctx.scale(36, 48); ctx.arc(4, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(18, -4, 2, 8, 0, 52); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.7, 1, 0.97, 0.85); g.add_color_stop_rgb(1, 1, 0.88, 0.6)
    ctx.set_source(g); ctx.fill()
    for (ex_, s_) in ((24, 1.0), (38, 0.7)):                                                        # eyes of white fire
        g = cairo.RadialGradient(ex_, -6, 0, ex_, -6, 18 * s_); g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(1, 0.8, 0.9, 1, 0)
        ctx.new_path(); ctx.arc(ex_, -6, 18 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        line([(ex_ - 6 * s_, -6), (ex_ + 6 * s_, -7)], 3, (0.55, 0.75, 1.0), 0.9)
    ctx.new_path(); ctx.move_to(30, -58); ctx.curve_to(-10, -78, -62, -52, -62, 6); ctx.curve_to(-62, 50, -52, 76, -36, 92)    # hood
    ctx.line_to(14, 86); ctx.curve_to(-8, 60, -20, 30, -18, 0); ctx.curve_to(-16, -30, 0, -46, 30, -58); ctx.close_path()
    g = cairo.LinearGradient(-62, 0, 30, 0); g.add_color_stop_rgb(0, *GOLD_D); g.add_color_stop_rgb(0.7, 1, 0.98, 0.9); g.add_color_stop_rgb(1, *GOLD)
    ctx.set_source(g); ctx.fill_preserve(); col(GOLD_E); ctx.set_line_width(2.5); ctx.stroke()
    line([(28, -56), (-14, 2)], 3, (0.8, 0.55, 0.18), 0.6)
    g = cairo.RadialGradient(20, 0, 0, 20, 0, 110); g.add_color_stop_rgba(0, 1, 1, 0.95, 0.55 * min(1.2, gl)); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.new_path(); ctx.arc(20, 0, 110, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.restore()
    rlimb([sh, r["en"], r["hn"]], [34, 28, 21], GOLD, 2.2, GOLD_E)                                    # near arm + sword
    _sleeve(sh, r["en"], GOLD)
    _sword(r["hn"], r["sa"], tt, gl)
    ellipse(r["hn"][0], r["hn"][1], 19, 16, GOLD, GOLD_E, 2)
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.65))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 - 170)

# ===================================================================== static SCP portraits for slot cards (kind="icon")
def scp_icon(who, tt):
    lk = CAST[who]["look"]; ic = lk.get("icon"); x = char_x(who, tt)[0]; cy = GROUND - 372
    ctx.save(); ctx.translate(x, cy)
    if ic == "3812":      # a figure behind reality: black silhouette, white eyes, RGB glitch
        def sil(dx, c, a):
            ctx.new_path(); ctx.move_to(-190 + dx, 230); ctx.curve_to(-170 + dx, 120, -90 + dx, 70, -40 + dx, 60); ctx.line_to(-34 + dx, 20)
            ctx.curve_to(-80 + dx, -10, -82 + dx, -150, dx, -160); ctx.curve_to(82 + dx, -150, 80 + dx, -10, 34 + dx, 20); ctx.line_to(40 + dx, 60)
            ctx.curve_to(90 + dx, 70, 170 + dx, 120, 190 + dx, 230); ctx.close_path(); col(c, a); ctx.fill()
        j_ = 10 + 8 * math.sin(tt * 23)
        sil(-j_, (0.1, 0.9, 1.0), 0.55); sil(j_, (1.0, 0.1, 0.35), 0.55); sil(0, (0.02, 0.01, 0.04), 1.0)
        for ex_ in (-28, 28):
            g = cairo.RadialGradient(ex_, -70, 0, ex_, -70, 34); g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(1, 0.7, 0.9, 1, 0)
            ctx.new_path(); ctx.arc(ex_, -70, 34, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ellipse(ex_, -70, 9, 5, (1, 1, 1))
        rnd = random.Random(int(tt * 8))
        for _ in range(6):
            y_ = rnd.uniform(-180, 220); h_ = rnd.uniform(4, 16)
            ctx.rectangle(-200 + rnd.uniform(-40, 40), y_, 400, h_); col(rnd.choice([(0.1, 0.9, 1), (1, 0.1, 0.4), (1, 1, 1)]), 0.35); ctx.fill()
    elif ic == "2845":    # the Deer: dark stag head with burning antlers and golden eyes (our design)
        g = cairo.RadialGradient(0, -60, 10, 0, -60, 240); g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.35); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.new_path(); ctx.arc(0, -60, 240, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        def branch(x0, y0, ang, L_, depth):
            if depth == 0 or L_ < 14: return
            x1, y1 = x0 + math.cos(ang) * L_, y0 + math.sin(ang) * L_
            line([(x0, y0), (x1, y1)], 4 + depth * 2.5, (1, 0.8, 0.45), 0.35); line([(x0, y0), (x1, y1)], 2 + depth * 1.5, (0.95, 0.9, 0.8))
            branch(x1, y1, ang - 0.38, L_ * 0.72, depth - 1); branch(x1, y1, ang + 0.3, L_ * 0.6, depth - 1)
        for s_ in (-1, 1): branch(s_ * 30, -80, -math.pi / 2 + s_ * 0.55, 70, 4)
        ctx.new_path(); ctx.move_to(0, -110); ctx.curve_to(62, -108, 70, -40, 48, 30); ctx.curve_to(36, 110, 22, 160, 0, 175); ctx.curve_to(-22, 160, -36, 110, -48, 30)
        ctx.curve_to(-70, -40, -62, -108, 0, -110); ctx.close_path(); grad_fill((0.32, 0.25, 0.2), (0.12, 0.09, 0.07), -110, 175)
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(s_ * 50, -70); ctx.curve_to(s_ * 120, -110, s_ * 150, -80, s_ * 140, -60); ctx.curve_to(s_ * 110, -40, s_ * 70, -40, s_ * 50, -45); ctx.close_path()
            grad_fill((0.3, 0.23, 0.18), (0.14, 0.1, 0.08), -110, -40)
            g = cairo.RadialGradient(s_ * 34, -20, 0, s_ * 34, -20, 26); g.add_color_stop_rgba(0, 1, 0.95, 0.6, 1); g.add_color_stop_rgba(1, 1, 0.7, 0.2, 0)
            ctx.new_path(); ctx.arc(s_ * 34, -20, 26, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ellipse(s_ * 34, -20, 6, 9, (0.1, 0.05, 0.02))
        ellipse(0, 165, 16, 10, (0.05, 0.03, 0.02))
    elif ic == "2317":    # the bound giant: horned shadow in chains, red eyes (our design)
        ctx.new_path(); ctx.move_to(-200, 240); ctx.curve_to(-190, 90, -120, 50, -60, 40); ctx.curve_to(-90, -40, -70, -140, 0, -145); ctx.curve_to(70, -140, 90, -40, 60, 40)
        ctx.curve_to(120, 50, 190, 90, 200, 240); ctx.close_path(); grad_fill((0.3, 0.06, 0.05), (0.08, 0.02, 0.02), -145, 240)
        for s_ in (-1, 1):
            ctx.new_path(); ctx.move_to(s_ * 40, -120); ctx.curve_to(s_ * 120, -190, s_ * 190, -130, s_ * 170, -40); ctx.curve_to(s_ * 160, -90, s_ * 110, -120, s_ * 60, -95); ctx.close_path()
            grad_fill((0.8, 0.74, 0.62), (0.35, 0.3, 0.24), -190, -40)
            g = cairo.RadialGradient(s_ * 28, -62, 0, s_ * 28, -62, 30); g.add_color_stop_rgba(0, 1, 0.3, 0.1, 1); g.add_color_stop_rgba(1, 1, 0, 0, 0)
            ctx.new_path(); ctx.arc(s_ * 28, -62, 30, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ellipse(s_ * 28, -62, 10, 5, (1, 0.85, 0.6))
        for (a_, b_) in (((-210, 40), (210, 200)), ((210, 30), (-210, 210))):        # chains
            for k_ in range(15):
                p_ = _lp(a_, b_, k_ / 14); ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
                ctx.save(); ctx.translate(*p_); ctx.rotate(ang + (math.pi / 2 if k_ % 2 else 0)); ctx.new_path(); ctx.save(); ctx.scale(17, 9); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
                col((0.55, 0.55, 0.58)); ctx.set_line_width(5); ctx.stroke(); ctx.restore()
    ctx.restore()
    return None

# ===================================================================== POV flashlight (steps: ("torch", None, None, {x, y, r, dur} | {off}))
def torch_state(tt):
    cur = None
    for (t0, d_, x_, y_, r_, on_) in torches:
        if tt < t0: break
        tgt = (x_, y_, r_, on_)
        if cur is None or not cur[3] or not on_ or d_ <= 0 or tt >= t0 + d_: cur = tgt
        else:
            k_ = _ez((tt - t0) / d_); cur = (_lp(cur[0], x_, k_), _lp(cur[1], y_, k_), _lp(cur[2], r_, k_), True)
    return cur

def torch_overlay(tt, zs, zx, zy):
    st = torch_state(tt)
    if not st or not st[3]: return
    shake = getattr(ep, "TORCH_SHAKE", 5)
    sx = (st[0] - zx) * zs + CX + _jit(tt * 0.35, 5, shake); sy = (st[1] - zy) * zs + CY + _jit(tt * 0.3, 9, shake); rr = st[2] * zs
    g = cairo.RadialGradient(sx, sy, 0, sx, sy, rr)
    g.add_color_stop_rgba(0, 0, 0, 0.03, 0.0); g.add_color_stop_rgba(0.6, 0, 0, 0.03, 0.18); g.add_color_stop_rgba(1, 0, 0, 0.03, 0.93)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(sx, sy, 0, sx, sy, rr * 0.8); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.10); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    ctx.new_path(); ctx.arc(sx, sy, rr * 0.8, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    bx, by = W * 0.64, H + 60                                                                  # beam from the viewer's hand
    ang = math.atan2(sy - by, sx - bx); q = (-math.sin(ang), math.cos(ang))
    ctx.new_path(); ctx.move_to(bx - 40, by); ctx.line_to(sx + q[0] * rr * 0.7, sy + q[1] * rr * 0.7); ctx.line_to(sx - q[0] * rr * 0.7, sy - q[1] * rr * 0.7); ctx.line_to(bx + 40, by); ctx.close_path()
    g = cairo.LinearGradient(bx, by, sx, sy); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.12); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.02); ctx.set_source(g); ctx.fill()

# ===================================================================== realistic snowy night outside the facility
# Scenes "snowsite" / "snowsite_breach": pine forest, perimeter fence, floodlight, concrete bunker, layered snowfall.
def _pine(x, base, h, c, snow):
    w = h * 0.36
    ctx.new_path(); ctx.move_to(x - 6, base); ctx.line_to(x - 6, base - h * 0.15); ctx.line_to(x + 6, base - h * 0.15); ctx.line_to(x + 6, base); col(tuple(v * 0.7 for v in c)); ctx.fill()
    for k in range(5):
        y0 = base - h * (0.12 + k * 0.17); ww = w * (1 - k * 0.17); hh = h * 0.3
        ctx.new_path(); ctx.move_to(x - ww, y0); ctx.line_to(x, y0 - hh); ctx.line_to(x + ww, y0); ctx.close_path(); col(c); ctx.fill()
        ctx.new_path(); ctx.move_to(x - ww * 0.55, y0 - hh * 0.45); ctx.line_to(x, y0 - hh); ctx.line_to(x + ww * 0.5, y0 - hh * 0.5)
        ctx.line_to(x + ww * 0.15, y0 - hh * 0.62); ctx.line_to(x - ww * 0.2, y0 - hh * 0.58); ctx.close_path(); col(snow, 0.85); ctx.fill()

def _flakes(tt, n, seed, x0, x1, y0, y1, size, speed, alpha, wind=18.0, blur=False):
    rnd = random.Random(seed); sw, sh = x1 - x0, y1 - y0
    for i in range(n):
        bx, by, sp, ph, sz = rnd.uniform(0, sw), rnd.uniform(0, sh), rnd.uniform(0.7, 1.3), rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.4) * size
        x = x0 + (bx + wind * tt * sp + math.sin(tt * 1.3 * sp + ph) * 14) % sw
        y = y0 + (by + speed * tt * sp) % sh
        if blur:
            g = cairo.RadialGradient(x, y, 0, x, y, sz * 2.2); g.add_color_stop_rgba(0, 1, 1, 1, alpha); g.add_color_stop_rgba(0.45, 1, 1, 1, alpha * 0.6); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            ctx.new_path(); ctx.arc(x, y, sz * 2.2, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        else:
            ctx.new_path(); ctx.arc(x, y, sz, 0, 2 * math.pi); col((0.95, 0.97, 1), alpha); ctx.fill()

def draw_snowsite(tt, breach):
    ctx.rectangle(-900, -900, W + 1800, H + 1800)                                             # night sky
    g = cairo.LinearGradient(0, -200, 0, 1300); g.add_color_stop_rgb(0, 0.02, 0.03, 0.07); g.add_color_stop_rgb(0.7, 0.09, 0.11, 0.18); g.add_color_stop_rgb(1, 0.2, 0.23, 0.3)
    ctx.set_source(g); ctx.fill()
    mx, my = 830, 380                                                                          # moon behind thin clouds
    g = cairo.RadialGradient(mx, my, 20, mx, my, 420); g.add_color_stop_rgba(0, 0.75, 0.8, 0.95, 0.35); g.add_color_stop_rgba(1, 0.6, 0.7, 0.9, 0)
    ctx.new_path(); ctx.arc(mx, my, 420, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    circle(mx, my, 46, (0.9, 0.92, 0.97), a=0.9)
    for (cx_, cy_, rx_, ry_) in ((700, 400, 260, 40), (980, 350, 220, 30), (300, 250, 330, 50), (-200, 420, 300, 45), (1350, 470, 300, 40)):
        ctx.save(); ctx.translate(cx_ + (tt * 6) % 400 - 200, cy_); ctx.scale(rx_, ry_)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0.25, 0.28, 0.36, 0.7); g.add_color_stop_rgba(1, 0.2, 0.22, 0.3, 0)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    rnd = random.Random(11)
    for i in range(40): _pine(-900 + i * 75 + rnd.uniform(-20, 20), 1250, rnd.uniform(170, 320), (0.15, 0.18, 0.25), (0.45, 0.5, 0.6))     # far forest in fog
    ctx.rectangle(-900, 950, W + 1800, 320); g = cairo.LinearGradient(0, 950, 0, 1270); g.add_color_stop_rgba(0, 0.3, 0.33, 0.42, 0); g.add_color_stop_rgba(1, 0.3, 0.33, 0.42, 0.55); ctx.set_source(g); ctx.fill()
    for i in range(26): _pine(-900 + i * 115 + rnd.uniform(-30, 30), 1295, rnd.uniform(320, 520), (0.06, 0.08, 0.11), (0.62, 0.68, 0.78))  # near forest
    ctx.rectangle(-900, 1280, W + 1800, H + 1800)                                             # snow field
    g = cairo.LinearGradient(0, 1280, 0, 2100); g.add_color_stop_rgb(0, 0.5, 0.56, 0.66); g.add_color_stop_rgb(0.35, 0.72, 0.78, 0.87); g.add_color_stop_rgb(1, 0.86, 0.9, 0.96)
    ctx.set_source(g); ctx.fill()
    # concrete bunker entrance (left)
    bx = 60
    ctx.new_path(); ctx.move_to(bx - 300, 1320); ctx.line_to(bx - 260, 960); ctx.line_to(bx + 300, 960); ctx.line_to(bx + 340, 1320); ctx.close_path()
    grad_fill((0.42, 0.43, 0.45), (0.25, 0.26, 0.28), 960, 1320, lw=3)
    ctx.new_path(); ctx.move_to(bx - 280, 965); ctx.curve_to(bx - 100, 930, bx + 120, 930, bx + 300, 965); ctx.line_to(bx + 300, 985); ctx.curve_to(bx + 100, 960, bx - 100, 960, bx - 280, 985); ctx.close_path(); col((0.92, 0.95, 1)); ctx.fill()
    ctx.rectangle(bx - 120, 1060, 240, 260); col((0.03, 0.03, 0.04)); ctx.fill()
    if breach:
        g = cairo.RadialGradient(bx, 1250, 10, bx, 1250, 200); g.add_color_stop_rgba(0, 0.9, 0.1, 0.05, 0.6); g.add_color_stop_rgba(1, 0.5, 0, 0, 0)
        ctx.rectangle(bx - 120, 1060, 240, 260); ctx.set_source(g); ctx.fill()
        ctx.save(); ctx.translate(bx + 150, 1320); ctx.rotate(0.5); ctx.rectangle(-20, -250, 40, 250); grad_fill((0.5, 0.52, 0.55), (0.3, 0.31, 0.33), -250, 0, lw=3); ctx.restore()
    else:
        ctx.rectangle(bx - 116, 1064, 232, 256); grad_fill((0.45, 0.47, 0.5), (0.3, 0.31, 0.34), 1064, 1320, lw=3)
        line([(bx, 1064), (bx, 1320)], 4, (0.15, 0.15, 0.17))
    rrect(bx - 110, 1000, 220, 44, 6); col((0.85, 0.7, 0.1)); ctx.fill(); txt("SITE-19", bx, 1023, 32, (0.08, 0.08, 0.08))
    ctx.rectangle(bx - 30, 1046, 60, 12); col((1, 0.85, 0.5)); ctx.fill()                       # sodium lamp + light pool
    g = cairo.RadialGradient(bx, 1052, 4, bx, 1052, 360); g.add_color_stop_rgba(0, 1, 0.75, 0.35, 0.5); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    ctx.new_path(); ctx.arc(bx, 1052, 360, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    # perimeter fence with barbed wire
    for i, px in enumerate(range(380, W + 900, 230)):
        ctx.rectangle(px - 7, 1050, 14, 262); grad_fill((0.5, 0.52, 0.55), (0.3, 0.31, 0.34), 1050, 1312, lw=2)
        ctx.rectangle(px - 9, 1044, 18, 8); col((0.95, 0.97, 1)); ctx.fill()
        line([(px, 1052), (px + 22, 1030)], 4, (0.35, 0.36, 0.38))
    ctx.save(); ctx.rectangle(380, 1070, W + 600, 240); ctx.clip()
    for k in range(-40, 120):
        x_ = 380 + k * 26
        line([(x_, 1070), (x_ + 240, 1310)], 1.6, (0.55, 0.58, 0.62), 0.45); line([(x_ + 240, 1070), (x_, 1310)], 1.6, (0.55, 0.58, 0.62), 0.45)
    ctx.restore()
    for y_ in (1070, 1310): line([(380, y_), (W + 900, y_)], 4, (0.4, 0.42, 0.45))
    for k in range(60): ctx.new_path(); ctx.arc(390 + k * 26, 1040, 13, 0, 2 * math.pi); col((0.5, 0.52, 0.56), 0.7); ctx.set_line_width(2); ctx.stroke()
    rrect(560, 1150, 190, 100, 6); col((0.92, 0.92, 0.88)); ctx.fill_preserve(); col((0.7, 0.1, 0.08)); ctx.set_line_width(5); ctx.stroke()
    txt("DANGER", 655, 1180, 30, (0.75, 0.1, 0.08)); txt("RESTRICTED", 655, 1220, 22, (0.15, 0.15, 0.15))
    ctx.new_path(); ctx.move_to(-900, 1316)                                                     # snow banks along the fence
    for k in range(40): ctx.curve_to(-900 + k * 80 + 20, 1300 - 10 * math.sin(k * 1.7), -900 + k * 80 + 60, 1300 - 12 * math.cos(k * 1.3), -900 + (k + 1) * 80, 1316)
    ctx.line_to(W + 900, 1340); ctx.line_to(-900, 1340); ctx.close_path(); col((0.8, 0.85, 0.93)); ctx.fill()
    # floodlight tower (right)
    tx = 1010
    line([(tx, 1310), (tx, 300)], 16, (0.2, 0.21, 0.23)); line([(tx - 40, 1310), (tx, 600)], 6, (0.2, 0.21, 0.23))
    rrect(tx - 70, 270, 140, 50, 8); col((0.15, 0.15, 0.17)); ctx.fill()
    flick = 0.55 if breach and int(tt * 8) % 11 in (0, 4) else 1.0
    for lx in (tx - 40, tx, tx + 40): circle(lx, 318, 14, (1, 0.98, 0.9))
    ctx.new_path(); ctx.move_to(tx - 60, 320); ctx.line_to(tx + 60, 320); ctx.line_to(tx + 260, 1700); ctx.line_to(tx - 560, 1700); ctx.close_path()
    g = cairo.LinearGradient(0, 320, 0, 1700); g.add_color_stop_rgba(0, 0.9, 0.95, 1, 0.22 * flick); g.add_color_stop_rgba(1, 0.9, 0.95, 1, 0.04 * flick); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.translate(tx - 160, 1600); ctx.scale(520, 120)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 1, 1, 1, 0.3 * flick); g.add_color_stop_rgba(1, 1, 1, 1, 0); ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    if breach:                                                                                 # rotating red beacon on the tower
        a_ = tt * 5.5
        circle(tx, 255, 18, (1, 0.15, 0.08))
        for s_ in (0, math.pi):
            ang = a_ + s_; dx_ = math.cos(ang)
            if dx_ > -0.2:
                ctx.new_path(); ctx.move_to(tx, 255); ctx.line_to(tx + math.sin(ang) * 1600 - 120, 1500); ctx.line_to(tx + math.sin(ang) * 1600 + 120, 1500); ctx.close_path()
                g = cairo.LinearGradient(tx, 255, tx, 1500); g.add_color_stop_rgba(0, 1, 0.1, 0.05, 0.28 * (dx_ + 0.2)); g.add_color_stop_rgba(1, 1, 0.1, 0.05, 0); ctx.set_source(g); ctx.fill()
        g = cairo.RadialGradient(tx, 255, 0, tx, 255, 120); g.add_color_stop_rgba(0, 1, 0.2, 0.1, 0.7); g.add_color_stop_rgba(1, 1, 0.1, 0.05, 0)
        ctx.new_path(); ctx.arc(tx, 255, 120, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    rnd = random.Random(5)                                                                     # drifts, footprints, sparkle
    for k in range(9):
        cx_, cy_, rx_ = rnd.uniform(-600, W + 600), rnd.uniform(1600, 2000), rnd.uniform(150, 320)
        ctx.save(); ctx.translate(cx_, cy_); ctx.scale(rx_, rx_ * 0.12)
        g = cairo.RadialGradient(0, -0.3, 0, 0, 0, 1); g.add_color_stop_rgba(0, 1, 1, 1, 0.5); g.add_color_stop_rgba(0.7, 0.75, 0.8, 0.9, 0.25); g.add_color_stop_rgba(1, 0.6, 0.66, 0.78, 0)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    for k in range(14):
        fx_, fy_ = 200 + k * 62, 1700 - k * 22 + (k % 2) * 18
        ellipse(fx_, fy_, 15, 6, (0.55, 0.62, 0.74), a=0.6)
    for k in range(40):
        sx_, sy_ = rnd.uniform(-600, W + 600), rnd.uniform(1350, 2100)
        if (int(tt * 4) + k) % 7 == 0: circle(sx_, sy_, 2.5, (1, 1, 1), a=0.9)
    _flakes(tt, 220, 1, -900, W + 900, -300, 2300, 2.2, 70, 0.55)                           # far snowfall

def snow_overlay(tt):
    _flakes(tt, 90, 2, -40, W + 40, -40, H + 40, 4.5, 150, 0.8, wind=30)
    _flakes(tt, 16, 3, -80, W + 80, -80, H + 80, 11, 260, 0.45, wind=45, blur=True)
    ctx.set_source_rgba(0.2, 0.35, 0.6, 0.06); ctx.paint()                                   # cold tint

# ===================================================================== HUMAN (realistic night guard, kind="human")
# Normal human proportions, winter security uniform (cap, navy jacket with reflective band, gloves, boots), flashlight
# with a light beam, breath fog in the cold. look: scale, skin, drop_x (where the dropped flashlight lies).
# Emotions: normal, scared, fall (falls on his back), down (sitting in the snow), scoot, cower, sink (dragged into
#           a black puddle, arms up), freed (pops out and lands sitting), rise (gets up), relieved (looks up).
H_TH, H_SH, H_SP, H_NK, H_UA, H_FA = 150, 146, 182, 26, 118, 108
H_STAND = dict(hip=(0, -290), lean=0.03, nk=0.05, hn=(70, -300), hf=(-18, -232), fn=(20, 0), ff=(-22, 0),
               jaw=0.0, trem=0.0, rot=0.0, lift=0.0, fear=0.0, torch=1.0, aim=0.25)
H_SCARED = dict(H_STAND, hip=(-8, -286), lean=-0.16, nk=-0.12, hn=(125, -385), hf=(85, -350), fn=(38, 0), ff=(-50, 0), jaw=0.7, fear=1.0, trem=0.6, aim=-0.05)
H_DOWN = dict(H_STAND, hip=(0, -48), lean=-0.5, nk=0.35, hn=(-95, -8), hf=(-120, -6), fn=(200, 0), ff=(165, 0), jaw=0.6, fear=1.0, trem=0.4, torch=0.0)
H_COWER = dict(H_DOWN, lean=-0.2, nk=0.55, hn=(55, -255), hf=(70, -235), jaw=0.5, trem=0.6)
H_REACH = dict(H_STAND, lean=-0.05, nk=-0.35, hn=(60, -560), hf=(-40, -540), jaw=0.8, fear=1.0, trem=0.8, torch=0.0)
H_RELIEF = dict(H_STAND, lean=-0.04, nk=-0.32, hn=(28, -228), hf=(-15, -232), jaw=0.25, fear=0.0, torch=0.0)

def h_pose(who, emo, t, tt):
    if emo == "scared": p = dict(H_SCARED)
    elif emo == "fall":
        p = _keys([(0, H_SCARED), (0.22, dict(H_SCARED, hip=(-30, -190), lean=-0.7, torch=0.0, hn=(40, -330), hf=(-20, -300))), (0.42, H_DOWN)], t)
    elif emo == "down": p = dict(H_DOWN)
    elif emo == "scoot":
        p = dict(H_DOWN); s_ = math.sin(tt * 9); p["fn"] = (195 + 30 * s_, -max(0, s_) * 25); p["ff"] = (165 - 30 * s_, -max(0, -s_) * 25)
    elif emo == "cower": p = dict(H_COWER)
    elif emo == "sink":
        p = _keys([(0, H_REACH), (1.6, dict(H_REACH, lift=-245.0))], t)
        p["hn"] = (p["hn"][0] + math.sin(tt * 7) * 45, p["hn"][1] + math.cos(tt * 6) * 35)
        p["hf"] = (p["hf"][0] + math.sin(tt * 6 + 2) * 45, p["hf"][1] + math.cos(tt * 7 + 1) * 35)
    elif emo == "freed":
        p = _keys([(0, dict(H_REACH, lift=-245.0)), (0.32, dict(H_SCARED, hip=(-25, -250), lean=-0.45, torch=0.0)), (0.62, H_DOWN)], t)
    elif emo == "rise":
        p = _keys([(0, H_DOWN), (0.45, dict(H_STAND, hip=(30, -190), lean=0.55, nk=0.0, hn=(120, -120), hf=(90, -110), fn=(60, 0), ff=(-40, 0), torch=0.0, fear=0.4)), (0.95, H_RELIEF)], t)
    elif emo in ("relieved", "happy"): p = dict(H_RELIEF)
    else: p = dict(H_STAND)
    br = math.sin(tt * 2.4)
    p["hip"] = (p["hip"][0], p["hip"][1] + br * 2.5); p["lean"] += br * 0.01
    return p

def h_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    p = _prev_blend(who, tt, emo, since, h_pose, 0.14)
    if walking and emo in ("normal", "scared", "relieved", "happy"):
        ph = tt * 8.5
        p = dict(p, hip=(8, -288 - abs(math.sin(ph)) * 9), lean=0.08,
                 fn=(15 + math.cos(ph) * 75, -max(0, math.sin(ph)) * 38), ff=(15 + math.cos(ph + math.pi) * 75, -max(0, math.sin(ph + math.pi)) * 38),
                 hf=(-10 + math.cos(ph) * 55, -235))
    hip = p["hip"]; le = p["lean"]
    neck = (hip[0] + math.sin(le) * H_SP, hip[1] - math.cos(le) * H_SP)
    sh = (hip[0] + math.sin(le) * (H_SP - 20), hip[1] - math.cos(le) * (H_SP - 20))
    ha = le + p["nk"]
    head = (neck[0] + math.sin(ha) * (H_NK + 30), neck[1] - math.cos(ha) * (H_NK + 30))
    shf = (sh[0] - 8, sh[1] - 3)
    en, hn = _ik(sh, p["hn"], H_UA, H_FA, 1); ef, hf = _ik(shf, p["hf"], H_UA, H_FA, 1)
    kn, fn = _ik(hip, p["fn"], H_TH, H_SH, -1); kf, ff = _ik((hip[0] - 6, hip[1]), p["ff"], H_TH, H_SH, -1)
    f = walking or face_of(who, tt, CAST[who].get("facing", 1)); sc = CAST[who]["look"].get("scale", 1.0)
    tr = p["trem"] * 3.5
    return dict(x=x + _jit(tt, 3, tr), f=f, sc=sc, rot=0.0, jaw=p["jaw"], ha=ha, emo=emo, since=since, fear=p["fear"], torch=p["torch"], aim=p["aim"],
                hip=hip, neck=neck, sh=sh, shf=shf, head=head, en=en, hn=hn, ef=ef, hf=hf, kn=kn, fn=fn, kf=kf, ff=ff,
                dy=_jit(tt, 4, tr * 0.5), lift=p.get("lift", 0.0))

HEADPTS = {}
_JK, _PN, _BT, _GL = (0.15, 0.19, 0.28), (0.17, 0.18, 0.21), (0.06, 0.06, 0.07), (0.08, 0.08, 0.09)

def _boot(ank, ft, c):
    ctx.new_path(); ctx.move_to(ank[0] - 15, ank[1] - 18); ctx.line_to(ank[0] + 14, ank[1] - 18); ctx.curve_to(ank[0] + 18, ank[1] + 2, ft[0] + 40, ft[1] - 16, ft[0] + 46, ft[1] - 4)
    ctx.line_to(ft[0] + 46, ft[1] + 2); ctx.line_to(ft[0] - 22, ft[1] + 2); ctx.curve_to(ft[0] - 24, ft[1] - 10, ank[0] - 20, ank[1] - 2, ank[0] - 15, ank[1] - 18); ctx.close_path()
    grad_fill(tuple(v * 1.6 for v in c), c, ank[1] - 18, ft[1] + 2, lw=2.2)
    line([(ft[0] - 22, ft[1] - 1), (ft[0] + 46, ft[1] - 1)], 4, (0.02, 0.02, 0.02))

def _glove(el, h, c):
    ang = math.atan2(h[1] - el[1], h[0] - el[0])
    ctx.save(); ctx.translate(*h); ctx.rotate(ang)
    ctx.new_path(); ctx.save(); ctx.scale(17, 12); ctx.arc(0.35, 0, 1, 0, 2 * math.pi); ctx.restore(); grad_fill(tuple(v * 2.2 for v in c), c, -12, 12, lw=1.8)
    ctx.new_path(); ctx.move_to(2, -8); ctx.curve_to(10, -20, 20, -18, 18, -8); col(c); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()

def _flashlight(h, ang, on):
    d = (math.cos(ang), math.sin(ang)); q = (-d[1], d[0])
    a_ = (h[0] - d[0] * 22, h[1] - d[1] * 22); b_ = (h[0] + d[0] * 26, h[1] + d[1] * 26); c_ = (h[0] + d[0] * 44, h[1] + d[1] * 44)
    line([a_, b_], 14, (0.1, 0.1, 0.11)); line([a_, b_], 4, (0.35, 0.36, 0.4), 0.7)
    ctx.new_path(); ctx.move_to(b_[0] + q[0] * 8, b_[1] + q[1] * 8); ctx.line_to(c_[0] + q[0] * 12, c_[1] + q[1] * 12); ctx.line_to(c_[0] - q[0] * 12, c_[1] - q[1] * 12)
    ctx.line_to(b_[0] - q[0] * 8, b_[1] - q[1] * 8); ctx.close_path(); col((0.13, 0.13, 0.15)); ctx.fill()
    line([(c_[0] + q[0] * 12, c_[1] + q[1] * 12), (c_[0] - q[0] * 12, c_[1] - q[1] * 12)], 5, (1, 0.97, 0.85) if on else (0.4, 0.4, 0.4))
    return c_

def _beam(src, ang, length, spread=0.17, a=0.32):
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.new_path(); ctx.move_to(*src)
    ctx.line_to(src[0] + math.cos(ang - spread) * length, src[1] + math.sin(ang - spread) * length)
    ctx.line_to(src[0] + math.cos(ang + spread) * length, src[1] + math.sin(ang + spread) * length); ctx.close_path()
    g = cairo.RadialGradient(src[0], src[1], 0, src[0], src[1], length); g.add_color_stop_rgba(0, 1, 0.95, 0.8, a); g.add_color_stop_rgba(0.5, 1, 0.93, 0.75, a * 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(src[0], src[1], 0, src[0], src[1], 60); g.add_color_stop_rgba(0, 1, 1, 0.95, 0.8); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    ctx.new_path(); ctx.arc(src[0], src[1], 60, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.restore()

def human(who, tt):
    r = h_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    SK = lk.get("skin", (0.84, 0.63, 0.5)); SKD = tuple(v * 0.8 for v in SK)
    HOOD = lk.get("outfit") == "hoodie"                     # outfit="hoodie": hoodie, jeans, sneakers, bare hands, hair instead of a cap
    _JK = lk.get("jacket", (0.62, 0.12, 0.12) if HOOD else globals()["_JK"]); _PN = lk.get("pants", (0.2, 0.27, 0.42) if HOOD else globals()["_PN"])
    _BT = lk.get("boots", (0.85, 0.85, 0.87) if HOOD else globals()["_BT"]); _GL = SK if HOOD else globals()["_GL"]
    sc, f = r["sc"], r["f"]
    if r["emo"] in ("sink", "freed") or r["lift"] < -1:
        k_ = 1.0 if r["emo"] == "sink" else max(0.0, 1 - (tt - r["since"]) / 0.7)
        goo_puddle(r["x"], sc, k_, tt)
    if r["lift"] > -100: soft_shadow(r["x"] + f * sc * (70 if r["hip"][1] > -120 else 0), GROUND + 4, (75 if r["hip"][1] < -120 else 140) * sc, 16 * sc)
    if r["torch"] < 0.5:                                                          # the dropped flashlight lies in the snow
        dx_ = lk.get("drop_x", r["x"] + f * sc * 230)
        ctx.save(); ctx.translate(dx_, GROUND - 8); ctx.scale(sc, sc); lens = _flashlight((0, 0), -0.08 if f > 0 else math.pi + 0.08, True); ctx.restore()
        _beam((dx_ + lens[0] * sc, GROUND - 8 + lens[1] * sc), -0.06 if f > 0 else math.pi + 0.06, 720 * sc, 0.12, 0.22)
    if r["lift"] < -1:
        ctx.save(); ctx.rectangle(-3000, -3000, W + 6000, GROUND + 8 + 3000); ctx.clip()
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(f * sc, sc); ctx.translate(0, -r["lift"])
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    JD = tuple(v * 0.72 for v in _JK); PD = tuple(v * 0.75 for v in _PN)
    rlimb([shf, r["ef"], r["hf"]], [30, 26, 22], JD, 2.2); _glove(r["ef"], r["hf"], _GL)                     # far arm
    for (hp_, kk, ft, c_) in (((hip[0] - 6, hip[1]), r["kf"], r["ff"], PD), (hip, r["kn"], r["fn"], _PN)):    # legs
        ank = _lp(kk, ft, 0.86)
        rlimb([hp_, kk, ank], [50, 38, 30], c_, 2.2); _boot(ank, ft, _BT if c_ is _PN else tuple(v * 0.8 for v in _BT))
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    body = [tp(-0.1, -40), tp(0.45, -38), tp(0.88, -44), tp(1.0, -22), tp(1.02, 22), tp(0.86, 46), tp(0.55, 46), tp(0.15, 42), tp(-0.1, 40)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -46), *tp(0.5, 48))
    g.add_color_stop_rgb(0, *JD); g.add_color_stop_rgb(0.65, *tuple(min(1, v * 1.35) for v in _JK)); g.add_color_stop_rgb(1, *_JK)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    if HOOD:                                                                                                         # pocket, strings, hood
        ctx.new_path(); ctx.move_to(*tp(0.12, -10)); ctx.line_to(*tp(0.36, -4)); ctx.line_to(*tp(0.36, 44)); ctx.line_to(*tp(0.12, 44)); ctx.close_path(); col(JD, 0.7); ctx.fill()
        line([tp(0.02, -40), tp(0.02, 42)], 9, JD)
        for w_ in (14, 28): line([tp(0.95, w_), tp(0.7, w_ + 4)], 2.5, (0.92, 0.92, 0.9))
        ctx.new_path(); ctx.move_to(*tp(0.9, -40)); ctx.curve_to(*tp(1.15, -62), *tp(1.3, -30), *tp(1.12, 0)); ctx.line_to(*tp(0.95, -8)); ctx.close_path()
        grad_fill(tuple(min(1, v * 1.15) for v in _JK), JD, tp(1.3, 0)[1], tp(0.9, 0)[1], lw=2)
    else:
        for w_, c_ in ((11, (0.62, 0.66, 0.7)), (4, (0.93, 0.95, 0.97))): line([tp(0.56, -38), tp(0.56, 46)], w_, c_)          # reflective band
        line([tp(0.02, -40), tp(0.02, 42)], 11, (0.05, 0.05, 0.06)); ctx.rectangle(*tp(0.0, 26), 14, 10); col((0.6, 0.6, 0.58)); ctx.fill()   # belt
        ctx.rectangle(*tp(0.06, -36), 20, 34); col((0.1, 0.1, 0.11)); ctx.fill(); line([tp(0.2, -30), tp(0.32, -30)], 3, (0.1, 0.1, 0.11))   # radio
        line([tp(0.05, 38), tp(0.98, 22)], 2, (0.08, 0.1, 0.14), 0.8)                                                        # zip
    ctx.new_path(); ctx.move_to(*tp(0.92, -30)); ctx.line_to(*tp(1.12, -26)); ctx.line_to(*tp(1.08, 18)); ctx.line_to(*tp(0.95, 24)); ctx.close_path()  # collar
    grad_fill(tuple(v * 1.2 for v in _JK), JD, tp(1.12, 0)[1], tp(0.92, 0)[1], lw=2)
    rlimb([tp(0.96, 2), head], [26, 24], SKD, 2.0)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    j, fe = r["jaw"], r["fear"]
    P = [(-30, -30), (-6, -42), (20, -38), (33, -22), (36, -10), (37, -4), (45, 8), (38, 12), (39, 17), (36, 20),
         (38, 24 + 9 * j), (34, 34 + 9 * j), (20, 42 + 7 * j), (4, 40 + 4 * j), (-10, 32), (-24, 22), (-33, 4)]
    smooth_path(P); g = cairo.RadialGradient(14, -10, 6, 4, 0, 52); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.07) for v in SK)); g.add_color_stop_rgb(1, *SKD)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    ellipse(-6, 4, 7, 11, SKD, EDGE, 2); arc_line(-6, 4, 4, -1.2, 1.2, 1.5, tuple(v * 0.6 for v in SK))                 # ear
    ctx.new_path(); ctx.move_to(-33, -14); ctx.curve_to(-36, 0, -32, 14, -26, 18); ctx.line_to(-18, 8); ctx.line_to(-16, -16); ctx.close_path(); col((0.16, 0.1, 0.06)); ctx.fill()  # hair
    if j > 0.05: ellipse(34, 22 + 4 * j, 3 + 2 * j, 2 + 5 * j, (0.18, 0.05, 0.05))                                   # open mouth
    else: line([(30, 21), (37, 20)], 2.5, (0.45, 0.22, 0.2))
    ew, eh = 6.5 + 1.5 * fe, 4.0 + 2.0 * fe
    ellipse(23, -6, ew, eh, (0.97, 0.96, 0.94), (0.25, 0.15, 0.1), 1.4)
    circle(25.5, -6, 3.2 - 0.8 * fe, (0.28, 0.17, 0.09)); circle(25.8, -6, 1.5 - 0.4 * fe, (0.02, 0.02, 0.02)); circle(26.5, -7.2, 0.9, (1, 1, 1))
    line([(16, -10 - fe), (30, -9 - fe)], 2, (0.25, 0.15, 0.1))
    line([(13, -16 - 7 * fe), (31, -18 - 2 * fe)], 4, (0.18, 0.11, 0.06))                                              # brow
    circle(38.5, 9, 1.6, (0.3, 0.15, 0.12))                                                                            # nostril
    if HOOD:                                                                                                         # messy short hair
        HC = lk.get("hair", (0.16, 0.1, 0.06))
        ctx.new_path(); ctx.move_to(-36, 0); ctx.curve_to(-42, -40, -10, -58, 14, -52); ctx.curve_to(26, -56, 38, -44, 36, -28)
        ctx.curve_to(30, -34, 24, -30, 18, -36); ctx.curve_to(8, -30, -4, -34, -12, -26); ctx.curve_to(-18, -14, -26, -8, -36, 0); ctx.close_path()
        grad_fill(tuple(min(1, v * 1.5) for v in HC), HC, -58, 0, lw=2.2)
    else:
        ctx.new_path(); ctx.move_to(-37, -6); ctx.curve_to(-38, -42, -6, -60, 18, -54); ctx.curve_to(30, -50, 36, -38, 36, -26)   # cap
        ctx.line_to(62, -20); ctx.curve_to(64, -16, 60, -13, 56, -13); ctx.line_to(30, -17); ctx.curve_to(0, -24, -24, -14, -37, -6); ctx.close_path()
        grad_fill((0.2, 0.24, 0.34), (0.09, 0.11, 0.17), -60, -6, lw=2.4)
        line([(-36, -10), (32, -22)], 3, (0.05, 0.06, 0.1), 0.8); ellipse(14, -38, 6, 7, (0.85, 0.7, 0.3), (0.4, 0.3, 0.1), 1.2)
    ctx.restore()
    rlimb([sh, r["en"], r["hn"]], [32, 28, 24], _JK, 2.2); _glove(r["en"], r["hn"], _GL)                       # near arm
    lens_l = None; held = prop_at(who, tt)
    if r["torch"] >= 0.5 and held == "photo":                                     # holds a photo up to his face
        ctx.save(); ctx.translate(*r["hn"]); ctx.rotate(-0.25); ctx.rectangle(-6, -58, 52, 62); col((0.95, 0.94, 0.9)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2); ctx.stroke()
        ctx.rectangle(-1, -53, 42, 44); col((0.12, 0.12, 0.13)); ctx.fill(); ctx.restore()
    elif r["torch"] >= 0.5 and held != "none": lens_l = _flashlight(r["hn"], r["aim"], True)
    ctx.restore()
    if r["lift"] < -1: ctx.restore()
    if lens_l:
        src = l_world(r, lens_l); ang = r["aim"] if f > 0 else math.pi - r["aim"]
        _beam(src, ang, 820 * sc)
    ca, sa_ = math.cos(r["ha"]), math.sin(r["ha"])
    mth = l_world(r, (head[0] + 40 * ca - 20 * sa_, head[1] + 40 * sa_ + 20 * ca))
    for q_ in range(2):                                                                                               # breath fog
        k_ = ((tt + q_ * 1.1) % 2.2) / 1.2
        if k_ < 1 and r["lift"] > -150 and lk.get("fog", True):
            rr_ = (10 + 40 * k_) * sc
            g = cairo.RadialGradient(mth[0] + f * 50 * k_ * sc, mth[1] - 18 * k_ * sc, 0, mth[0] + f * 50 * k_ * sc, mth[1] - 18 * k_ * sc, rr_)
            g.add_color_stop_rgba(0, 0.95, 0.97, 1, 0.45 * (1 - k_)); g.add_color_stop_rgba(1, 0.95, 0.97, 1, 0)
            ctx.new_path(); ctx.arc(mth[0] + f * 50 * k_ * sc, mth[1] - 18 * k_ * sc, rr_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.6)); HEADPTS[who] = l_world(r, head)
    hx, hy = HEADPTS[who]
    return (hx, hy - 100 - 170)

def _flames(cx_, cy_, w_, h_, tt, a=1.0, seed=0):
    """A cluster of flame tongues (world coords)."""
    rnd = random.Random(seed)
    for k in range(14):
        b = (cx_ + rnd.uniform(-w_, w_), cy_ + rnd.uniform(-h_ * 0.5, h_ * 0.5))
        hh = (50 + 60 * abs(math.sin(tt * 11 + k * 1.9))) * (h_ / 200)
        sw = math.sin(tt * 9 + k) * 12
        for (cc, sz) in (((1, 0.4, 0.05), 1.0), ((1, 0.85, 0.3), 0.55)):
            ctx.new_path(); ctx.move_to(b[0] - 18 * sz, b[1]); ctx.curve_to(b[0] - 16 * sz, b[1] - hh * 0.5 * sz, b[0] + sw - 5, b[1] - hh * 0.8 * sz, b[0] + sw, b[1] - hh * sz)
            ctx.curve_to(b[0] + sw + 5, b[1] - hh * 0.8 * sz, b[0] + 16 * sz, b[1] - hh * 0.5 * sz, b[0] + 18 * sz, b[1]); ctx.close_path()
            col(cc, 0.85 * a); ctx.fill()
    g = cairo.RadialGradient(cx_, cy_, 0, cx_, cy_, max(w_, h_) * 1.6); g.add_color_stop_rgba(0, 1, 0.6, 0.15, 0.45 * a); g.add_color_stop_rgba(1, 1, 0.4, 0.05, 0)
    ctx.new_path(); ctx.arc(cx_, cy_, max(w_, h_) * 1.6, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()


def photo096(tt):
    """Insert prop: a Polaroid of SCP-096's face (our drawing — drawings don't trigger it)."""
    ctx.save(); ctx.rotate(-0.06 + 0.01 * math.sin(tt * 2))
    ctx.rectangle(-120, -140, 240, 290); col((0.95, 0.94, 0.9)); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(-100, -120, 200, 200); g = cairo.RadialGradient(0, -20, 10, 0, -20, 150); g.add_color_stop_rgb(0, 0.32, 0.31, 0.3); g.add_color_stop_rgb(1, 0.06, 0.06, 0.07)
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.rectangle(-100, -120, 200, 200); ctx.clip()
    ctx.new_path(); ctx.save(); ctx.translate(0, -30); ctx.scale(52, 78); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()      # long pale face
    g = cairo.RadialGradient(-10, -50, 5, 0, -30, 90); g.add_color_stop_rgb(0, 0.92, 0.91, 0.88); g.add_color_stop_rgb(1, 0.6, 0.6, 0.58); ctx.set_source(g); ctx.fill()
    for ex_ in (-20, 20): ellipse(ex_, -55, 11, 15, (0.04, 0.04, 0.05))
    ctx.new_path(); ctx.move_to(-22, -10); ctx.curve_to(-26, 40, -12, 75, 0, 78); ctx.curve_to(12, 75, 26, 40, 22, -10); ctx.close_path(); col((0.05, 0.03, 0.03)); ctx.fill()
    rnd = random.Random(int(tt * 20))
    for _ in range(40): circle(rnd.uniform(-100, 100), rnd.uniform(-120, 80), rnd.uniform(0.8, 2.2), (1, 1, 1), a=0.12)   # film grain
    ctx.restore()
    txt("SCP-096", 0, 118, 30, (0.75, 0.12, 0.1))
    ctx.restore()


# ---------------------------------------------------------------- blocky game world (our own avatars, 2D)
def draw_blocktown(tt):
    """A bright block-game town: blocky clouds, floating obstacle platforms, block buildings, a VIP club, a stud baseplate."""
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -300, 0, 1250); g.add_color_stop_rgb(0, 0.32, 0.62, 0.98); g.add_color_stop_rgb(1, 0.72, 0.88, 1.0)
    ctx.set_source(g); ctx.fill()
    def cube(x_, y_, w_, h_, c_, top=16, lw=4):
        ctx.new_path(); ctx.move_to(x_, y_); ctx.line_to(x_ + top, y_ - top); ctx.line_to(x_ + w_ + top, y_ - top); ctx.line_to(x_ + w_, y_); ctx.close_path()
        fill_stroke(tuple(min(1, v * 1.18) for v in c_), OUTL, lw)
        ctx.new_path(); ctx.move_to(x_ + w_, y_); ctx.line_to(x_ + w_ + top, y_ - top); ctx.line_to(x_ + w_ + top, y_ + h_ - top); ctx.line_to(x_ + w_, y_ + h_); ctx.close_path()
        fill_stroke(tuple(v * 0.72 for v in c_), OUTL, lw)
        ctx.rectangle(x_, y_, w_, h_); fill_stroke(c_, OUTL, lw)
    for (cx_, cy_, s_) in ((-200, 160, 1.2), (330, 90, 0.9), (820, 210, 1.1), (1250, 120, 1.0)):     # blocky clouds
        cxx = (cx_ + tt * 12 * s_) % (W + 900) - 450
        for (dx_, dy_, w_, h_) in ((0, 0, 220, 60), (40, -40, 120, 50), (150, -20, 110, 50)):
            ctx.rectangle(cxx + dx_ * s_, cy_ + dy_ * s_, w_ * s_, h_ * s_); col((1, 1, 1), 0.95); ctx.fill()
    # floating obstacle course in the sky
    plats = ((-120, 760, (0.95, 0.3, 0.3)), (60, 650, (0.98, 0.75, 0.2)), (250, 560, (0.35, 0.8, 0.4)), (450, 470, (0.3, 0.6, 0.98)),
             (650, 400, (0.75, 0.4, 0.95)), (860, 330, (0.98, 0.5, 0.75)), (1060, 260, (0.98, 0.85, 0.3)))
    for i_, (px_, py_, c_) in enumerate(plats):
        bob_ = math.sin(tt * 1.5 + i_) * 6
        cube(px_, py_ + bob_, 120, 28, c_, 12, 3)
    fx_, fy_ = 1080, 260 + math.sin(tt * 1.5 + 6) * 6                                        # finish flag
    line([(fx_ + 60, fy_ - 12), (fx_ + 60, fy_ - 120)], 6, OUTL)
    for r_ in range(3):
        for c2 in range(4):
            ctx.rectangle(fx_ + 63 + c2 * 16, fy_ - 120 + r_ * 16, 16, 16); col((0.1, 0.1, 0.1) if (r_ + c2) % 2 else (1, 1, 1)); ctx.fill()
    HZ = 1240
    # block buildings on the horizon
    rnd = random.Random(7)
    x_ = -420
    while x_ < W + 400:
        w_ = rnd.choice((150, 190, 230)); h_ = rnd.choice((160, 230, 300, 360))
        c_ = rnd.choice(((0.9, 0.45, 0.35), (0.4, 0.62, 0.9), (0.95, 0.8, 0.4), (0.55, 0.8, 0.55), (0.8, 0.6, 0.9), (0.85, 0.85, 0.88)))
        cube(x_, HZ - h_, w_, h_, c_, 20, 4)
        for wy_ in range(int(HZ - h_ + 30), HZ - 60, 70):
            for wx_ in range(int(x_ + 25), int(x_ + w_ - 40), 60):
                ctx.rectangle(wx_, wy_, 34, 38); fill_stroke((0.75, 0.9, 1.0), OUTL, 3)
        x_ += w_ + 40
    # the VIP club (right)
    vx_, vy_ = 700, HZ - 420
    cube(vx_, vy_, 420, 420, (0.16, 0.12, 0.22), 24, 5)
    rrect(vx_ + 70, vy_ + 40, 280, 100, 16); fill_stroke((0.98, 0.8, 0.2), OUTL, 5)
    txt("VIP", vx_ + 210, vy_ + 92, 78, (0.25, 0.15, 0.05))
    for k_ in range(9):
        on_ = (int(tt * 6) + k_) % 3 == 0
        circle(vx_ + 30 + k_ * 45, vy_ + 175, 9, (1, 0.9, 0.4) if on_ else (0.55, 0.45, 0.25))
    ctx.rectangle(vx_ + 150, vy_ + 240, 120, 180); fill_stroke((0.45, 0.1, 0.18), OUTL, 5)
    # baseplate
    ctx.rectangle(-900, HZ, W + 1800, H + 900); g = cairo.LinearGradient(0, HZ, 0, H + 200); g.add_color_stop_rgb(0, 0.36, 0.72, 0.32); g.add_color_stop_rgb(1, 0.24, 0.58, 0.22)
    ctx.set_source(g); ctx.fill()
    line([(-900, HZ), (W + 900, HZ)], 6, OUTL)
    vpx, vpy = CX, HZ - 500
    for k_ in range(-14, 15):                                                                 # stud grid
        bx_ = CX + k_ * 150
        t0_ = (HZ - vpy) / (H + 400 - vpy)
        line([(vpx + (bx_ - vpx) * t0_, HZ), (bx_, H + 400)], 3, (0.28, 0.6, 0.25))
    yy_ = HZ + 30; st_ = 26
    while yy_ < H + 400:
        line([(-900, yy_), (W + 900, yy_)], 3, (0.28, 0.6, 0.25)); st_ *= 1.25; yy_ += st_
    # spawn pad + velvet rope
    ctx.save(); ctx.translate(250, GROUND + 60); ctx.scale(1, 0.25)
    for k_ in range(8):
        ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, 210, k_ * math.pi / 4, (k_ + 1) * math.pi / 4); ctx.close_path(); col((0.95, 0.95, 0.97) if k_ % 2 else (0.3, 0.55, 0.95)); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, 210, 0, 2 * math.pi); col(OUTL); ctx.set_line_width(20); ctx.stroke()
    ctx.restore()
    for px_ in (480, 640):
        rrect(px_ - 10, GROUND - 170, 20, 170, 8); fill_stroke((0.98, 0.78, 0.2), OUTL, 4); circle(px_, GROUND - 178, 16, (0.98, 0.78, 0.2), OUTL, 4)
    ctx.new_path(); ctx.move_to(480, GROUND - 150); ctx.curve_to(530, GROUND - 95, 590, GROUND - 95, 640, GROUND - 150)
    col(OUTL); ctx.set_line_width(20); ctx.stroke_preserve(); col((0.8, 0.1, 0.2)); ctx.set_line_width(12); ctx.stroke()

def _outfit_of(who, tt):
    lk = CAST[who]["look"]; cur = lk.get("outfit", "default"); tc = -9; prev = cur
    for (a_, v_) in outfits.get(who, []):
        if tt >= a_: prev, cur, tc = cur, v_, a_
    return lk["outfits"][cur], lk["outfits"][prev], tt - tc

def _blk(x_, y_, w_, h_, c_, r_=7, lw=5):
    rrect(x_, y_, w_, h_, r_); col(c_); ctx.fill()
    ctx.save(); rrect(x_, y_, w_, h_, r_); ctx.clip()
    ctx.rectangle(x_ + w_ * 0.76, y_, w_, h_); col(tuple(v * 0.8 for v in c_)); ctx.fill()
    ctx.rectangle(x_, y_, w_ * 0.76, 7); col(tuple(min(1, v * 1.15) for v in c_)); ctx.fill()
    ctx.restore(); rrect(x_, y_, w_, h_, r_); col(OUTL); ctx.set_line_width(lw); ctx.stroke()

def _bwing(s_, flap, c_, edge):
    ctx.save(); ctx.scale(s_, 1); ctx.rotate(-flap)
    for k_, (L_, a_) in enumerate(((250, -0.95), (220, -0.55), (180, -0.15), (130, 0.25))):
        ctx.save(); ctx.rotate(a_)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(L_ * 0.35, -40, L_ * 0.85, -34, L_, 0); ctx.curve_to(L_ * 0.8, 26, L_ * 0.3, 26, 0, 0); ctx.close_path()
        fill_stroke(c_ if k_ % 2 == 0 else tuple(v * 0.93 for v in c_), edge, 4); ctx.restore()
    ctx.restore()

def block(who, tt):
    """Our own blocky game avatar (2D, front view). look: outfits={name: dict(skin, shirt, pants, shoes, hair, hair_style,
    sleeves, armor, wings, shades, chain, logo)}, outfit=<start>. ("outfit", who, name, {}) swaps with a glitch.
    Emotions: normal/happy, smug, point, laugh, shock, sad, annoyed, type (holo keyboard), wave, dance, joy."""
    cfg = CAST[who]; lk = cfg["look"]
    x, walking = char_x(who, tt)
    if x < -400 or x > W + 400: return None
    emo, since = emo_at(who, tt); f = walking or face_of(who, tt, cfg.get("facing", 1)); sc = lk.get("scale", 1.15)
    o, oprev, dt_ = _outfit_of(who, tt)
    gl = 0 <= dt_ < 0.75
    if gl and int(dt_ / 0.07) % 2 == 0: o = oprev
    rnd = random.Random(int(tt * 30) + hash(who) % 100)
    jx = rnd.uniform(-14, 14) if gl else 0
    dance = emo == "dance"
    bob = abs(math.sin(tt * 10)) * 8 if walking else (abs(math.sin(tt * 9)) * 14 if dance else math.sin(tt * 2.2) * 2)
    if emo == "laugh": bob = abs(math.sin(tt * 16)) * 7
    sway = math.sin(tt * 5) * 14 if dance else 0
    soft_shadow(x, GROUND + 4, 110 * sc, 16 * sc)
    ctx.save(); ctx.translate(x + jx + sway, GROUND); ctx.scale(sc, sc)
    skin, shirt, pants = o["skin"], o["shirt"], o["pants"]; sleeves = o.get("sleeves", shirt)
    ty = -140 - bob                                                                     # hip line
    if o.get("wings"):
        fl = math.sin(tt * 3.2) * 0.12
        for s_ in (-1, 1):
            ctx.save(); ctx.translate(s_ * 30, ty - 110); ctx.scale(0.68, 0.68); _bwing(s_, fl, o["wings"], o.get("wing_edge", (0.85, 0.65, 0.15))); ctx.restore()
    # legs
    for s_ in (-1, 1):
        a_ = math.sin(tt * 10 + (0 if s_ > 0 else math.pi)) * 0.28 if walking else (math.sin(tt * 9 + s_) * 0.2 if dance else 0)
        ctx.save(); ctx.translate(s_ * 27, ty); ctx.rotate(a_)
        _blk(-26, 0, 52, 140 + bob * 0.0, pants); _blk(-28, 112, 56, 28, o.get("shoes", (0.2, 0.2, 0.22)), 6)
        ctx.restore()
    # arm angles (raise r: 0 = down, pi = up, outward); theta = -s*r
    def arm_r(s_):
        if walking: return 0.12 + math.sin(tt * 10 + (math.pi if s_ > 0 else 0)) * 0.3
        if emo in ("wave",) and s_ == f: return 2.7 + math.sin(tt * 12) * 0.35
        if emo == "point" and s_ == f: return 1.55
        if emo in ("shock", "joy"): return 2.55 + (math.sin(tt * 14 + s_) * 0.12 if emo == "joy" else 0)
        if emo == "type": return -0.55 + math.sin(tt * 22 + s_ * 2) * 0.06
        if emo == "dance": return 1.3 + math.sin(tt * 8 + (0 if s_ > 0 else math.pi)) * 1.1
        if emo == "laugh": return -0.3
        if emo == "sad": return -0.08
        if emo in ("smug", "annoyed"): return 0.35 if s_ != f else 0.15
        if emo == "shrug": return 1.1
        return 0.1
    # torso
    _blk(-56, ty - 140, 112, 142, shirt, 8)
    if o.get("armor"):
        gc_ = shirt; ctx.save(); rrect(-56, ty - 140, 112, 142, 8); ctx.clip()
        for yy_ in (ty - 90, ty - 45): line([(-56, yy_), (56, yy_)], 4, tuple(v * 0.65 for v in gc_))
        line([(0, ty - 140), (0, ty)], 4, tuple(v * 0.65 for v in gc_)); ctx.restore()
        circle(0, ty - 100, 15, (0.3, 0.8, 1.0), OUTL, 4); circle(-5, ty - 105, 5, (0.9, 1, 1))
        if (tt * 0.8) % 1 < 0.2: star(-30 + ((tt * 0.8) % 1) * 300, ty - 120, 10, (1, 1, 0.9))
    if o.get("logo"):
        txt(o["logo"], -6, ty - 82, 54, o.get("logo_col", (1, 1, 1)), 6, OUTL)
    if o.get("chain"):
        ctx.new_path(); ctx.move_to(-34, ty - 138); ctx.curve_to(-30, ty - 80, 30, ty - 80, 34, ty - 138); col((0.98, 0.8, 0.25)); ctx.set_line_width(7); ctx.stroke()
        circle(0, ty - 88, 16, (0.98, 0.8, 0.25), OUTL, 4); txt("$", 0, ty - 88, 22, (0.5, 0.3, 0.05))
    hands = {}
    for s_ in (-1, 1):
        r_ = arm_r(s_); th = -s_ * r_
        ctx.save(); ctx.translate(s_ * 81, ty - 128); ctx.rotate(th)
        _blk(-24, -12, 48, 120, sleeves); _blk(-24, 96, 48, 34, skin, 8)
        if o.get("armor"): _blk(-30, -22, 60, 40, tuple(min(1, v * 1.1) for v in shirt), 10)
        ctx.restore()
        hands[s_] = (s_ * 81 - math.sin(th) * 115, ty - 128 + math.cos(th) * 115)
    # head
    hb = 6 if emo == "sad" else 0; tilt = -0.08 * f if emo == "laugh" else (0.06 * f if emo == "smug" else 0)
    hx, hy = 0, ty - 140 - 52 + hb
    rrect(-16, ty - 152, 32, 16, 4); fill_stroke(skin, OUTL, 4)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(tilt)
    _blk(-50, -50, 100, 96, skin, 20)
    fx = f * 6
    hs = o.get("hair_style"); hc = o.get("hair", (0.15, 0.1, 0.08))
    if hs:
        rrect(-54, -58, 108, 32, 12); fill_stroke(hc, OUTL, 5)
        if hs == "spiky":
            for k_ in range(4):
                bx_ = -48 + k_ * 26
                ctx.new_path(); ctx.move_to(bx_, -50); ctx.line_to(bx_ + 10 + f * 6, -86 - (k_ % 2) * 10); ctx.line_to(bx_ + 26, -50); ctx.close_path(); fill_stroke(hc, OUTL, 5)
        if hs == "bob":
            for s_ in (-1, 1): rrect(s_ * 50 - 12, -50, 24, 82, 8); fill_stroke(hc, OUTL, 5)
            rrect(-54, -58, 108, 30, 12); col(hc); ctx.fill()
        if hs == "short":
            ctx.rectangle(-48, -30, 38, 10); col(hc); ctx.fill()
    # face
    blink = (tt + hash(who) % 7 * 0.37) % 3.4 < 0.12 and emo not in ("shock",)
    ey = -8
    if o.get("shades"):
        for s_ in (-1, 1): rrect(fx + s_ * 21 - 17, ey - 12, 34, 24, 7); col((0.06, 0.06, 0.08)); ctx.fill()
        line([(fx - 4, ey - 4), (fx + 4, ey - 4)], 4, (0.06, 0.06, 0.08))
        line([(fx - 30, ey - 6), (fx - 22, ey - 10)], 3, (1, 1, 1), 0.7); line([(fx + 12, ey - 6), (fx + 20, ey - 10)], 3, (1, 1, 1), 0.7)
    else:
        for s_ in (-1, 1):
            exx = fx + s_ * 20
            if emo == "laugh" or emo == "joy" or dance:
                arc_line(exx, ey + 4, 9, math.pi * 1.1, math.pi * 1.9, 5, OUTL)
            elif blink:
                line([(exx - 9, ey), (exx + 9, ey)], 5, OUTL)
            else:
                ry_ = 15 if emo == "shock" else 12
                ellipse(exx, ey, 10, ry_, (1, 1, 1), OUTL, 3.5)
                circle(exx + f * 3, ey + (3 if emo == "sad" else 1), 3.5 if emo == "shock" else 5.5, OUTL)
                if emo == "sad": line([(exx - 10, ey - 10 + s_ * 0), (exx + 10, ey - 6)] if s_ > 0 else [(exx - 10, ey - 6), (exx + 10, ey - 10)], 4, skin)
    bw = {"annoyed": 0.35, "smug": 0.15, "sad": -0.35, "shock": 0.0, "point": 0.2}.get(emo, 0.0)
    by_ = ey - (24 if emo == "shock" else 19)
    for s_ in (-1, 1):
        exx = fx + s_ * 20
        if not o.get("shades"):
            inn_, out_ = (exx + 9, exx - 9) if s_ < 0 else (exx - 9, exx + 9)
            line([(out_, by_ - bw * 8), (inn_, by_ + bw * 8)], 4.5, OUTL)
    my = 24
    if emo in ("laugh", "joy") or dance or (emo == "point" and int(tt * 6) % 2):
        ctx.new_path(); ctx.move_to(fx - 16, my - 4); ctx.line_to(fx + 16, my - 4); ctx.curve_to(fx + 14, my + 16, fx - 14, my + 16, fx - 16, my - 4); ctx.close_path(); fill_stroke((0.55, 0.1, 0.15), OUTL, 3.5)
        ellipse(fx, my + 8, 7, 4, (0.95, 0.45, 0.5))
    elif emo == "shock":
        ellipse(fx, my + 2, 8, 11, (0.45, 0.08, 0.12), OUTL, 3.5)
    elif emo == "sad":
        arc_line(fx, my + 12, 12, math.pi * 1.2, math.pi * 1.8, 4.5, OUTL)
    elif emo == "annoyed":
        line([(fx - 11, my + 2), (fx + 11, my + 2)], 4.5, OUTL)
    elif emo == "smug":
        ctx.new_path(); ctx.move_to(fx - 12, my); ctx.curve_to(fx - 2, my + 6, fx + 8, my + 4, fx + 14, my - 6); col(OUTL); ctx.set_line_width(4.5); ctx.stroke()
    else:
        arc_line(fx, my - 6, 13, math.pi * 0.2, math.pi * 0.8, 4.5, OUTL)
    ctx.restore()
    if emo == "type":                                                                   # holographic keyboard
        ctx.save(); ctx.translate(0, ty - 25)
        rrect(-120, -50, 240, 70, 10); col((0.35, 0.9, 1.0), 0.35); ctx.fill_preserve(); col((0.4, 0.95, 1.0), 0.9); ctx.set_line_width(4); ctx.stroke()
        for r_ in range(2):
            for c2 in range(7):
                hit_ = rnd.random() < 0.15
                rrect(-108 + c2 * 31, -40 + r_ * 30, 26, 22, 4); col((0.9, 1, 1) if hit_ else (0.5, 0.95, 1.0), 0.8); ctx.fill()
        rrect(-90, -170, 180, 100, 10); col((0.2, 0.6, 0.9), 0.3); ctx.fill_preserve(); col((0.4, 0.95, 1.0), 0.9); ctx.set_line_width(4); ctx.stroke()
        txt("> fix_server()", 0, -140, 22, (0.85, 1, 1)); txt("> skin.restore()", 0, -105, 22, (0.85, 1, 1))
        ctx.restore()
    ctx.restore()
    if gl:                                                                              # glitch bars
        for _ in range(5):
            yy_ = GROUND + rnd.uniform(-420, -20) * sc; hh_ = rnd.uniform(8, 30)
            ctx.rectangle(x - 140 * sc + rnd.uniform(-30, 30), yy_, 280 * sc, hh_); col(rnd.choice(((1, 0.1, 0.9), (0.1, 1, 1), (1, 1, 1))), 0.55); ctx.fill()
    top = GROUND + (ty - 140 - 52 - 60) * sc
    HEADPTS[who] = (x, GROUND + (ty - 192) * sc + 40); BADGEPTS[who] = (x, top + 30)
    return (x, top - 70)


# ---------------------------------------------------------------- prize wheel (SCP "spin the wheel" Shorts)
def draw_wheel(tt):
    """Dark stage with a big prize wheel. ep.WHEEL = dict(label, segs=[(name, color)], cards=[cast keys]);
    tracks: "wheel" (rotation, degrees), "reveal" (0..1 card pop-up), "revealidx" (segment index)."""
    WH = ep.WHEEL; segs = WH["segs"]; n = len(segs)
    g = cairo.RadialGradient(540, 1000, 50, 540, 1000, 1300); g.add_color_stop_rgb(0, 0.16, 0.07, 0.08); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
    ctx.rectangle(-800, -800, W + 1600, H + 1600); ctx.set_source(g); ctx.fill()
    for k_ in range(2):                                                    # spotlights
        sx_ = 140 if k_ == 0 else 940
        ctx.new_path(); ctx.move_to(sx_ - 30, -100); ctx.line_to(sx_ + 30, -100); ctx.line_to(540 + (k_ * 2 - 1) * 380, 1500); ctx.line_to(540 + (k_ * 2 - 1) * 60, 1500); ctx.close_path()
        col((1, 0.9, 0.7), 0.05); ctx.fill()
    cx, cy, R = 540, 1010, 440
    ang = track_at("wheel", tt, 0.0)
    w_ = text_w(WH["label"], 62) + 90
    rrect(540 - w_ / 2, 330, w_, 100, 16); col((0.04, 0.03, 0.05)); ctx.fill_preserve(); col((1, 0.3, 0.25)); ctx.set_line_width(6); ctx.stroke()
    txt(WH["label"], 540, 381, 62, (1, 0.35, 0.3))
    circle(cx + 10, cy + 16, R + 40, (0, 0, 0), a=0.5)
    circle(cx, cy, R + 34, (0.2, 0.16, 0.12), (0.05, 0.04, 0.03), 6)
    for i in range(n):
        a0 = math.radians(ang + i * 360 / n - 180 / n); a1 = math.radians(ang + i * 360 / n + 180 / n)
        ctx.new_path(); ctx.move_to(cx, cy); ctx.arc(cx, cy, R, a0, a1); ctx.close_path()
        c_ = segs[i][1]
        g = cairo.RadialGradient(cx, cy, 40, cx, cy, R); g.add_color_stop_rgb(0, *[min(1, v * 1.3) for v in c_]); g.add_color_stop_rgb(1, *c_)
        ctx.set_source(g); ctx.fill_preserve(); col((0.05, 0.04, 0.03)); ctx.set_line_width(5); ctx.stroke()
        am = math.radians(ang + i * 360 / n)
        ctx.save(); ctx.translate(cx + math.cos(am) * R * 0.62, cy + math.sin(am) * R * 0.62); ctx.rotate(am + math.pi / 2)
        txt(segs[i][0], 0, 0, 50 if len(segs[i][0]) < 8 else 42, (1, 1, 1), 8, (0.05, 0.03, 0.03))
        ctx.restore()
    for k_ in range(24):                                                   # rim bulbs
        a_ = math.radians(k_ * 15); on_ = (int(tt * 8) + k_) % 2 == 0
        circle(cx + math.cos(a_) * (R + 18), cy + math.sin(a_) * (R + 18), 9, (1, 0.9, 0.5) if on_ else (0.4, 0.32, 0.2))
    circle(cx, cy, 70, (0.12, 0.1, 0.08), (1, 0.75, 0.3), 8); txt("?", cx, cy + 4, 80, (1, 0.8, 0.35))
    tick = math.sin(math.radians(ang * n / 360 * 360)) * 0.18                   # pointer flicks on every segment
    ctx.save(); ctx.translate(cx, cy - R - 52); ctx.rotate(tick)
    ctx.new_path(); ctx.move_to(-38, -30); ctx.line_to(38, -30); ctx.line_to(0, 62); ctx.close_path(); fill_stroke((1, 0.85, 0.3), (0.1, 0.06, 0.02), 6)
    ctx.restore()
    rv = track_at("reveal", tt, 0.0)
    if rv > 0.01:
        idx = int(round(track_at("revealidx", tt, 0.0)))
        ctx.rectangle(-800, -800, W + 1600, H + 1600); col((0, 0, 0), 0.55 * rv); ctx.fill()
        k_ = 1 - (1 - min(1, rv)) ** 3
        slot_card(540, 1000, 1.45 * (0.6 + 0.4 * k_), WH["cards"][idx], segs[idx][0], segs[idx][1], True, rv > 0.95, tt)


# ===================================================================== SCARLET KING (SCP-001, Tufto's Proposal) / METANORMALCY (SCP-CN-2510)
# OUR drawings from the SCP Wiki texts (CC BY-SA 3.0): the Scarlet King = "a red creature of immense size, wearing a golden
# crown"; SCP-CN-2510 is a phenomenon (all anomalies become normal) — we embody it as a faceless grey figure of erasing static.
# tracks: "fade_<who>" (0..1: the character turns grey and crumbles), global "grey" (0..1: the whole world loses its colour).
def draw_redrealm(tt):
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -400, 0, GROUND); g.add_color_stop_rgb(0, 0.08, 0.0, 0.01); g.add_color_stop_rgb(0.6, 0.32, 0.02, 0.03); g.add_color_stop_rgb(1, 0.6, 0.12, 0.05)
    ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(560, 520, 60, 560, 520, 330); g.add_color_stop_rgba(0, 1, 0.35, 0.2, 0.95); g.add_color_stop_rgba(0.55, 0.85, 0.1, 0.05, 0.8); g.add_color_stop_rgba(1, 0.5, 0, 0, 0)
    ctx.new_path(); ctx.arc(560, 520, 330, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()          # red sun
    rnd = random.Random(5)
    for layer, (yb, hmax, c_) in enumerate(((GROUND - 120, 620, (0.16, 0.01, 0.02)), (GROUND - 40, 420, (0.08, 0.0, 0.01)))):
        x_ = -900
        while x_ < W + 900:
            w_ = rnd.uniform(60, 160); h_ = rnd.uniform(0.3, 1) * hmax
            ctx.new_path(); ctx.move_to(x_, yb + 200); ctx.line_to(x_ + w_ * 0.35, yb - h_); ctx.line_to(x_ + w_ * 0.5, yb - h_ - 60); ctx.line_to(x_ + w_ * 0.65, yb - h_); ctx.line_to(x_ + w_, yb + 200); ctx.close_path()
            col(c_); ctx.fill(); x_ += w_ * rnd.uniform(0.8, 1.6)
    ctx.rectangle(-900, GROUND - 10, W + 1800, H + 900)
    g = cairo.LinearGradient(0, GROUND - 10, 0, GROUND + 500); g.add_color_stop_rgb(0, 0.22, 0.03, 0.03); g.add_color_stop_rgb(1, 0.05, 0.0, 0.0)
    ctx.set_source(g); ctx.fill()
    for k in range(40):                                                                             # drifting embers
        ex = (rnd.uniform(-300, W + 300) + tt * rnd.uniform(10, 40)) % (W + 600) - 300
        ey = (rnd.uniform(0, GROUND) - tt * rnd.uniform(30, 90)) % GROUND
        circle(ex, ey, rnd.uniform(2, 5), (1, rnd.uniform(0.3, 0.6), 0.1), a=0.6)

def _greyed(who, tt, draw):
    """Draw a character; with track fade_<who> > 0 it loses colour, flakes off and turns translucent."""
    k = track_at("fade_" + who, tt, 0.0)
    if k <= 0.001: return draw()
    ctx.push_group(); res = draw(); p = ctx.pop_group()
    ctx.push_group(); ctx.set_source(p); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); ctx.set_source_rgba(0.5, 0.5, 0.5, min(1, k * 1.6)); ctx.mask(p)
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(max(0.0, 1 - max(0, k - 0.55) / 0.45))
    if who in HITPTS and k > 0.15:                                                                  # grey flakes falling away
        hx, hy = HITPTS[who]; rnd = random.Random(7); sc = CAST[who]["look"].get("scale", 1.0)
        for i in range(int(60 * k)):
            ph = (tt * 0.6 + rnd.random()) % 1.0
            fx = hx + rnd.uniform(-260, 260) * sc + ph * rnd.uniform(-60, 120); fy = hy + rnd.uniform(-420, 260) * sc + ph * 380
            ctx.save(); ctx.translate(fx, fy); ctx.rotate(ph * 6 + i)
            ctx.rectangle(-9, -5, 18, 10); col((0.55, 0.55, 0.55), 0.8 * (1 - ph)); ctx.fill(); ctx.restore()
    return res

SK_RED, SK_DK, SK_E = (0.72, 0.06, 0.06), (0.42, 0.02, 0.03), (0.16, 0.0, 0.01)
def scarlet(who, tt):
    return _greyed(who, tt, lambda: _scarlet(who, tt))

def _scarlet(who, tt):
    r = l_rig(who, tt)
    if r["x"] < -900 or r["x"] > W + 900: return None
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    cw = l_world(r, _lp(hip, neck, 0.6)); sc = r["sc"]
    g = cairo.RadialGradient(cw[0], cw[1], 30, cw[0], cw[1], 760 * sc)                                   # red aura
    g.add_color_stop_rgba(0, 1, 0.1, 0.05, 0.35); g.add_color_stop_rgba(1, 0.6, 0, 0, 0)
    ctx.new_path(); ctx.arc(cw[0], cw[1], 760 * sc, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    hx0, hy0 = l_world(r, head)
    for k_ in range(7):                                                                                  # watching eyes behind him
        a_ = math.pi + 0.35 + k_ * (math.pi - 0.7) / 6; R_ = 380 * sc
        ex, ey = hx0 + math.cos(a_) * R_, hy0 + 60 * sc + math.sin(a_) * R_ * 0.8
        bl = 1.0 if (tt * 0.7 + k_ * 0.37) % 3.0 > 0.12 else 0.15                                         # blink
        ctx.save(); ctx.translate(ex, ey); ctx.scale(sc, sc * bl)
        ctx.new_path(); ctx.move_to(-62, 0); ctx.curve_to(-30, -40, 30, -40, 62, 0); ctx.curve_to(30, 40, -30, 40, -62, 0); ctx.close_path()
        col((1, 0.75, 0.35)); ctx.fill_preserve(); col((0.35, 0.02, 0.02)); ctx.set_line_width(4); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 0, 26, 0, 2 * math.pi); col((0.85, 0.08, 0.06)); ctx.fill()
        ctx.save(); ctx.scale(0.25, 1); ctx.new_path(); ctx.arc(0, 0, 22, 0, 2 * math.pi); col((0.05, 0, 0)); ctx.fill(); ctx.restore()
        circle(8, -9, 5, (1, 1, 1)); ctx.restore()
    if r["lift"] < 400: soft_shadow(r["x"], GROUND + 4, 220 * sc, 30 * sc, 0.6)
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * sc, sc); ctx.translate(0, -r["lift"])
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    cape = [tp(0.95, -80), tp(0.95, 70), (hip[0] + 170, -20), (hip[0] + 60 + 20 * math.sin(tt * 2), 8), (hip[0] - 40, -30), (hip[0] - 140, 6), (hip[0] - 250 + 25 * math.sin(tt * 1.7), -50)]
    smooth_path(cape); g = cairo.LinearGradient(0, tp(0.95, 0)[1], 0, 0); g.add_color_stop_rgb(0, 0.55, 0.05, 0.04); g.add_color_stop_rgb(1, 0.22, 0.0, 0.02)
    ctx.set_source(g); ctx.fill_preserve(); col((1, 0.7, 0.3)); ctx.set_line_width(3); ctx.stroke()
    ARM, ARD, ARE, GL = (0.86, 0.2, 0.1), (0.5, 0.07, 0.05), (0.2, 0.02, 0.02), (1, 0.72, 0.3)
    rlimb([shf, r["ef"], r["hf"]], [54, 44, 34], ARD, 2.5, ARE); _claws(r["ef"], r["hf"], ARD, 1.6)
    rlimb([(hip[0] - 8, hip[1]), r["kf"], r["ff"]], [64, 50, 34], ARD, 2.5, ARE)
    rlimb([hip, r["kn"], r["fn"]], [68, 54, 36], ARM, 2.5, ARE)
    for kp in (r["kn"],): ctx.new_path(); ctx.move_to(kp[0] - 30, kp[1] - 10); ctx.line_to(kp[0] + 40, kp[1] - 34); ctx.line_to(kp[0] + 20, kp[1] + 20); ctx.close_path(); col(ARM); ctx.fill_preserve(); col(GL); ctx.set_line_width(2.5); ctx.stroke()
    for ft in (r["ff"], r["fn"]): ellipse(ft[0] + 20, ft[1] - 8, 46, 14, ARD, ARE, 2)
    body = [tp(0.0, -64), tp(0.45, -70), tp(0.92, -110), tp(1.04, -40), tp(1.04, 50), tp(0.92, 118), tp(0.5, 80), tp(0.0, 70)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -90), *tp(0.5, 110)); g.add_color_stop_rgb(0, *ARD); g.add_color_stop_rgb(0.55, 0.95, 0.28, 0.14); g.add_color_stop_rgb(1, *ARM)
    ctx.set_source(g); ctx.fill_preserve(); col(ARE); ctx.set_line_width(3); ctx.stroke()
    for k_ in range(5):                                                                                # chevron armour plates
        t_ = 0.2 + k_ * 0.15; a_, m_, b_ = tp(t_, -55), tp(t_ - 0.07, 6), tp(t_, 66)
        ctx.new_path(); ctx.move_to(*a_); ctx.line_to(*m_); ctx.line_to(*b_); col(GL, 0.85); ctx.set_line_width(4); ctx.stroke()
    gm = tp(0.66, 6); ctx.new_path(); ctx.move_to(gm[0], gm[1] - 34); ctx.line_to(gm[0] + 22, gm[1]); ctx.line_to(gm[0], gm[1] + 34); ctx.line_to(gm[0] - 22, gm[1]); ctx.close_path()
    col((1, 0.2, 0.15)); ctx.fill_preserve(); col(GL); ctx.set_line_width(3); ctx.stroke()
    for sd in (-1, 1):                                                                                 # spiked pauldrons
        pc = tp(0.97, sd * 84); ctx.new_path(); ctx.move_to(pc[0] - 50, pc[1] + 20); ctx.line_to(pc[0] + sd * 10, pc[1] - 70); ctx.line_to(pc[0] + 55, pc[1] + 18); ctx.close_path()
        col(ARM if sd > 0 else ARD); ctx.fill_preserve(); col(GL); ctx.set_line_width(2.5); ctx.stroke()
    rlimb([tp(0.95, 10), head], [46, 40], ARD, 2.5, ARE)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    ctx.new_path(); ctx.move_to(-46, -40); ctx.line_to(56, -44); ctx.line_to(60, 30); ctx.line_to(30, 70); ctx.line_to(-10, 70); ctx.line_to(-46, 30); ctx.close_path()   # helm
    g = cairo.LinearGradient(-46, 0, 60, 0); g.add_color_stop_rgb(0, *ARD); g.add_color_stop_rgb(1, *ARM); ctx.set_source(g); ctx.fill_preserve(); col(GL); ctx.set_line_width(3); ctx.stroke()
    ctx.new_path(); ctx.move_to(-10, -6); ctx.line_to(60, -14); ctx.line_to(56, 10); ctx.line_to(-6, 14); ctx.close_path(); col((0.08, 0, 0)); ctx.fill()                     # visor slit
    for (ex_, s_) in ((22, 1.0), (48, 0.8)):
        g = cairo.RadialGradient(ex_, 0, 0, ex_, 0, 20 * s_); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 1); g.add_color_stop_rgba(0.5, 1, 0.15, 0.05, 0.95); g.add_color_stop_rgba(1, 1, 0, 0, 0)
        ctx.new_path(); ctx.arc(ex_, 0, 20 * s_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    jw = r["jaw"]
    for k_ in range(4): line([(4 + k_ * 12, 36 + 8 * jw), (4 + k_ * 12, 54 + 8 * jw)], 3, (1, 0.6, 0.3), 0.8)                      # grille
    cr = [(-50, -40), (-62, -118), (-34, -74), (-18, -160), (2, -82), (16, -190), (32, -84), (50, -158), (62, -76), (82, -120), (60, -40)]   # tall crown
    ctx.new_path(); ctx.move_to(*cr[0])
    for p_ in cr[1:]: ctx.line_to(*p_)
    ctx.close_path()
    g = cairo.LinearGradient(-60, -190, 80, -40); g.add_color_stop_rgb(0, 1, 0.55, 0.3); g.add_color_stop_rgb(0.5, 0.9, 0.18, 0.08); g.add_color_stop_rgb(1, 0.5, 0.05, 0.03)
    ctx.set_source(g); ctx.fill_preserve(); col(GL); ctx.set_line_width(3); ctx.stroke()
    for (gx_, gy_) in ((16, -120), (-18, -100), (50, -100)):
        ctx.new_path(); ctx.move_to(gx_, gy_ - 16); ctx.line_to(gx_ + 9, gy_); ctx.line_to(gx_, gy_ + 16); ctx.line_to(gx_ - 9, gy_); ctx.close_path(); col((1, 0.3, 0.3)); ctx.fill_preserve(); col(GL); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()
    rlimb([sh, r["en"], r["hn"]], [58, 48, 36], ARM, 2.5, ARE); _claws(r["en"], r["hn"], ARM, 1.8)
    for (a_, b_) in ((sh, r["en"]), (r["en"], r["hn"])): line([_lp(a_, b_, 0.3), _lp(a_, b_, 0.7)], 3, GL, 0.7)
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.65))
    hx, hy = l_world(r, head)
    return (hx, hy - 260)

def _claws(el, h, c, s):
    ang = math.atan2(h[1] - el[1], h[0] - el[0])
    ellipse(h[0], h[1], 26 * s, 22 * s, c, SK_E, 2)
    for k_ in (-0.6, -0.2, 0.2, 0.6):
        a_ = ang + k_; b_ = (h[0] + math.cos(a_) * 24 * s, h[1] + math.sin(a_) * 24 * s); tip = (h[0] + math.cos(a_ + 0.3) * 62 * s, h[1] + math.sin(a_ + 0.3) * 62 * s)
        ctx.new_path(); ctx.move_to(b_[0] - 5 * s, b_[1]); ctx.line_to(*tip); ctx.line_to(b_[0] + 5 * s, b_[1] + 4 * s); ctx.close_path(); col((0.15, 0.08, 0.05)); ctx.fill()

def metanormal(who, tt):
    """ABSS / SCP-CN-2510 embodied (our design): half dark, half gold armoured figure, horned helm, yin-yang core,
    orbiting rings with diamond nodes, long split cape."""
    r = l_rig(who, tt)
    if r["x"] < -900 or r["x"] > W + 900: return None
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    cw = l_world(r, _lp(hip, neck, 0.8)); sc = r["sc"]
    ap = track_at("appear_" + who, tt, 1.0)
    DK, DK2, GD, GD2, LN = (0.1, 0.1, 0.2), (0.17, 0.17, 0.3), (0.98, 0.78, 0.32), (0.8, 0.55, 0.15), (1, 0.85, 0.45)
    ctx.push_group()
    g = cairo.RadialGradient(cw[0], cw[1], 20, cw[0], cw[1], 640 * sc); g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.3); g.add_color_stop_rgba(1, 0.4, 0.3, 0.6, 0)
    ctx.new_path(); ctx.arc(cw[0], cw[1], 640 * sc, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    oc = (cw[0], cw[1] - 70 * sc)
    for k_, (rx, ry, rot, spd) in enumerate(((330, 330, 0, 0.25), (420, 120, -0.25, -0.4), (380, 90, 0.5, 0.33))):   # orbiting rings
        ctx.save(); ctx.translate(*oc); ctx.rotate(rot); ctx.scale(rx * sc, ry * sc)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col(LN, 0.75); ctx.set_line_width(3); ctx.stroke()
        for n_ in range(6):
            a_ = tt * spd + n_ * math.pi / 3; px = math.cos(a_) * rx * sc; py = math.sin(a_) * ry * sc
            qx = oc[0] + px * math.cos(rot) - py * math.sin(rot); qy = oc[1] + px * math.sin(rot) + py * math.cos(rot)
            ctx.new_path(); ctx.move_to(qx, qy - 13); ctx.line_to(qx + 8, qy); ctx.line_to(qx, qy + 13); ctx.line_to(qx - 8, qy); ctx.close_path(); col((1, 1, 1)); ctx.fill_preserve(); col(GD2); ctx.set_line_width(2); ctx.stroke()
    soft_shadow(r["x"], GROUND + 4, 140 * sc, 22 * sc, 0.4)
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * sc, sc); ctx.translate(0, -r["lift"])
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    for sd, c_ in ((-1, DK), (1, GD2)):                                                                # split cape, angular folds
        top = tp(0.95, sd * 40); pts = [top]
        for k_ in range(5): pts.append((hip[0] + sd * (60 + k_ * 45) + 10 * math.sin(tt * 1.5 + k_), 40 - (k_ % 2) * 50))
        pts.append((hip[0], 30))
        ctx.new_path(); ctx.move_to(*pts[0])
        for p_ in pts[1:]: ctx.line_to(*p_)
        ctx.close_path(); col(c_); ctx.fill_preserve(); col(LN); ctx.set_line_width(2.5); ctx.stroke()
        for k_ in range(4): line([top, (hip[0] + sd * (50 + k_ * 50), 20)], 1.6, LN, 0.6)
    rlimb([shf, r["ef"], r["hf"]], [24, 18, 13], DK2, 2, LN)
    rlimb([(hip[0] - 6, hip[1]), r["kf"], r["ff"]], [30, 22, 14], DK2, 2, LN)
    rlimb([hip, r["kn"], r["fn"]], [32, 24, 15], GD, 2, GD2)
    body = [tp(0.0, -40), tp(0.5, -40), tp(0.95, -66), tp(1.03, 0), tp(0.95, 66), tp(0.5, 42), tp(0.0, 42)]
    smooth_path(body); a_, b_ = tp(0.5, -60), tp(0.5, 60)
    g = cairo.LinearGradient(*a_, *b_); g.add_color_stop_rgb(0, *DK); g.add_color_stop_rgb(0.5, *DK2); g.add_color_stop_rgb(0.5, *GD2); g.add_color_stop_rgb(1, *GD)
    ctx.set_source(g); ctx.fill_preserve(); col(LN); ctx.set_line_width(2.5); ctx.stroke()
    for sd in (-1, 1):                                                                                 # pauldrons with crystals
        pc = tp(0.97, sd * 62); ctx.new_path(); ctx.move_to(pc[0] - 36, pc[1] + 18); ctx.line_to(pc[0] - 20, pc[1] - 30); ctx.line_to(pc[0] + 34, pc[1] - 24); ctx.line_to(pc[0] + 40, pc[1] + 14); ctx.close_path()
        col(DK if sd < 0 else GD); ctx.fill_preserve(); col(LN); ctx.set_line_width(2); ctx.stroke()
        ctx.new_path(); ctx.move_to(pc[0], pc[1] - 16); ctx.line_to(pc[0] + 8, pc[1]); ctx.line_to(pc[0], pc[1] + 14); ctx.line_to(pc[0] - 8, pc[1]); ctx.close_path(); col((0.55, 0.95, 1)); ctx.fill()
    yc = tp(0.68, 0); R_ = 34                                                                          # yin-yang core
    ctx.save(); ctx.translate(*yc); ctx.rotate(tt * 0.8)
    ctx.new_path(); ctx.arc(0, 0, R_ + 8, 0, 2 * math.pi); col(LN); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, R_, 0, 2 * math.pi); col((0.97, 0.97, 0.95)); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, R_, -math.pi / 2, math.pi / 2); ctx.arc(0, R_ / 2, R_ / 2, math.pi / 2, -math.pi / 2, ); ctx.arc_negative(0, -R_ / 2, R_ / 2, math.pi / 2, -math.pi / 2); ctx.close_path(); col((0.05, 0.05, 0.12)); ctx.fill()
    circle(0, -R_ / 2, 6, (0.05, 0.05, 0.12)); circle(0, R_ / 2, 6, (0.97, 0.97, 0.95))
    ctx.restore()
    rlimb([tp(0.95, 0), head], [20, 18], DK2, 2, LN)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"])
    for sd, c_ in ((-1, DK), (1, GD)):                                                                 # swept horns
        ctx.new_path(); ctx.move_to(sd * 22, -36); ctx.line_to(sd * 70, -120); ctx.line_to(sd * 40, -30); ctx.close_path(); col(c_); ctx.fill_preserve(); col(LN); ctx.set_line_width(2); ctx.stroke()
    ctx.save(); ctx.new_path(); ctx.save(); ctx.scale(40, 50); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.clip()
    ctx.rectangle(-60, -60, 60, 120); col(DK); ctx.fill(); ctx.rectangle(0, -60, 60, 120); col(GD); ctx.fill(); ctx.restore()
    ctx.new_path(); ctx.save(); ctx.scale(40, 50); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); col(LN); ctx.set_line_width(2.5); ctx.stroke()
    for ex_ in (-17, 17):                                                                              # almond eyes with slit pupils
        ctx.save(); ctx.translate(ex_, -2); ctx.new_path(); ctx.move_to(-13, 0); ctx.curve_to(-6, -9, 6, -9, 13, 0); ctx.curve_to(6, 9, -6, 9, -13, 0); ctx.close_path()
        col((1, 1, 0.95)); ctx.fill(); ctx.save(); ctx.scale(0.35, 1); ctx.new_path(); ctx.arc(0, 0, 7, 0, 2 * math.pi); ctx.restore(); col((0.02, 0.02, 0.05)); ctx.fill(); ctx.restore()
    for k_ in range(3): line([(-22 + k_ * 6, 14), (-22 + k_ * 6, 30)], 2, LN, 0.7)
    ctx.restore()
    rlimb([sh, r["en"], r["hn"]], [26, 19, 14], GD, 2, GD2); ellipse(r["hn"][0], r["hn"][1], 14, 12, GD, GD2, 2)
    ctx.new_path(); ctx.move_to(*_lp(r["en"], r["hn"], 0.4)); ctx.line_to(*_lp(r["en"], r["hn"], 0.6)); col((1, 1, 1)); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(ap)
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.65))
    hx, hy = l_world(r, head)
    return (hx, hy - 180)


# ===================================================================== KING ARTHUR (kind="knight") + the HEADLESS HORSEMAN (kind="horseman")
# Both legends are public domain (Arthurian legend; Washington Irving's "The Legend of Sleepy Hollow", 1820). Our own designs.
# Both use the guardian's fight poses (g_pose): guard, parry, punch (thrust), swing, dash, slam, hit, fall, kneel, rise,
# roar (raises the blade), throw / present (the horseman's pumpkin hand).
# knight look: scale, helmet (False -> crown), tabard, cape, beard, hair, crowns (emblem), blade glow via pose "glow".
# horseman: track "hold_<who>" (1 = flaming pumpkin in the far hand), tracks "pk_on" / "pk_x" / "pk_y" = a thrown pumpkin
#           in world coords, track "fade_<who>" = dissolves into smoke, embers and crows.
STEEL, STEEL_D, STEEL_E = (0.8, 0.82, 0.86), (0.45, 0.47, 0.53), (0.12, 0.13, 0.16)

def _plate(pts, ws, c=STEEL):
    rlimb(pts, ws, c, 2.2, STEEL_E)
    for a_, b_ in zip(pts[:-1], pts[1:]): line([_lp(a_, b_, 0.15), _lp(a_, b_, 0.85)], 3, (1, 1, 1), 0.3)
    for p_ in pts[1:-1]: circle(p_[0], p_[1], ws[1] * 0.5, tuple(v * 0.9 for v in c), STEEL_E, 1.6)          # elbow / knee cop

def _excalibur(h, sa, tt, glow=1.0):
    d = (math.cos(sa), math.sin(sa)); q = (-d[1], d[0]); L = 330
    tip = (h[0] + d[0] * L, h[1] + d[1] * L); m = _lp(h, tip, 0.55)
    R = 240 * glow
    g = cairo.RadialGradient(m[0], m[1], 10, m[0], m[1], R); g.add_color_stop_rgba(0, 0.75, 0.9, 1, min(0.7, 0.42 * glow)); g.add_color_stop_rgba(1, 0.5, 0.7, 1, 0)
    ctx.new_path(); ctx.arc(m[0], m[1], R, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    b0, b1 = (h[0] + d[0] * 8, h[1] + d[1] * 8), _lp(h, tip, 0.9)
    ctx.new_path(); ctx.move_to(b0[0] + q[0] * 13, b0[1] + q[1] * 13); ctx.line_to(b1[0] + q[0] * 10, b1[1] + q[1] * 10); ctx.line_to(*tip)
    ctx.line_to(b1[0] - q[0] * 10, b1[1] - q[1] * 10); ctx.line_to(b0[0] - q[0] * 13, b0[1] - q[1] * 13); ctx.close_path()
    g = cairo.LinearGradient(b0[0] + q[0] * 13, b0[1] + q[1] * 13, b0[0] - q[0] * 13, b0[1] - q[1] * 13)
    g.add_color_stop_rgb(0, 0.62, 0.7, 0.8); g.add_color_stop_rgb(0.5, 1, 1, 1); g.add_color_stop_rgb(1, 0.5, 0.58, 0.7); ctx.set_source(g); ctx.fill()
    line([b0, b1], 3, (0.55, 0.8, 1.0), 0.9)                                                             # fuller
    line([b0, tip], 7, (0.85, 0.95, 1), 0.25 * min(1.5, glow))
    ctx.save(); ctx.translate(*tip); ctx.rotate(tt * 2.5); s_ = 26 + 10 * math.sin(tt * 6)              # sparkle at the tip
    for a_ in (0, math.pi / 2):
        ctx.save(); ctx.rotate(a_); ctx.new_path(); ctx.move_to(-s_, 0); ctx.line_to(0, -4); ctx.line_to(s_, 0); ctx.line_to(0, 4); ctx.close_path(); col((1, 1, 1), 0.85); ctx.fill(); ctx.restore()
    ctx.restore()
    line([(h[0] + q[0] * 42, h[1] + q[1] * 42), (h[0] - q[0] * 42, h[1] - q[1] * 42)], 13, (0.55, 0.38, 0.1))    # cross-guard
    line([(h[0] + q[0] * 42, h[1] + q[1] * 42), (h[0] - q[0] * 42, h[1] - q[1] * 42)], 5, (1, 0.85, 0.42))
    line([h, (h[0] - d[0] * 62, h[1] - d[1] * 62)], 13, (0.32, 0.2, 0.1))                                           # grip
    circle(h[0] - d[0] * 70, h[1] - d[1] * 70, 11, (0.25, 0.45, 0.95), (0.55, 0.38, 0.1), 3)                       # sapphire pommel
    return tip

def _crown_icon(cx_, cy_, s_, c_=(1, 0.82, 0.3)):
    ctx.new_path(); ctx.move_to(cx_ - 14 * s_, cy_ + 8 * s_); ctx.line_to(cx_ - 16 * s_, cy_ - 8 * s_); ctx.line_to(cx_ - 8 * s_, cy_); ctx.line_to(cx_, cy_ - 12 * s_)
    ctx.line_to(cx_ + 8 * s_, cy_); ctx.line_to(cx_ + 16 * s_, cy_ - 8 * s_); ctx.line_to(cx_ + 14 * s_, cy_ + 8 * s_); ctx.close_path(); col(c_); ctx.fill()

def _face_profile(SK, j, beard, hair, brow=1.0):
    """A realistic adult face in profile (looking +x), about 84 px tall, centred on (0, 0)."""
    SKD = tuple(v * 0.8 for v in SK)
    P = [(-30, -30), (-6, -42), (20, -38), (33, -22), (36, -10), (37, -4), (45, 8), (38, 12), (39, 17), (36, 20),
         (38, 24 + 9 * j), (34, 34 + 9 * j), (20, 42 + 7 * j), (4, 40 + 4 * j), (-10, 32), (-24, 22), (-33, 4)]
    if hair:                                                                                       # long hair to the nape
        ctx.new_path(); ctx.move_to(-38, -6); ctx.curve_to(-44, -44, -6, -56, 18, -48); ctx.curve_to(8, -36, -8, -30, -14, -14)
        ctx.curve_to(-16, 10, -20, 34, -28, 50); ctx.curve_to(-44, 40, -46, 14, -38, -6); ctx.close_path(); grad_fill(tuple(min(1, v * 1.4) for v in hair), hair, -56, 50, lw=2)
    smooth_path(P); g = cairo.RadialGradient(14, -10, 6, 4, 0, 52); g.add_color_stop_rgb(0, *tuple(min(1, v * 1.07) for v in SK)); g.add_color_stop_rgb(1, *SKD)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.6); ctx.stroke()
    ellipse(-6, 4, 7, 11, SKD, EDGE, 2)
    if beard:
        ctx.new_path(); ctx.move_to(-14, 8); ctx.curve_to(-10, 30, 4, 50 + 6 * j, 22, 50 + 7 * j); ctx.curve_to(34, 46 + 7 * j, 40, 36 + 8 * j, 38, 26 + 8 * j)
        ctx.curve_to(32, 28 + 6 * j, 26, 26, 22, 22); ctx.curve_to(12, 22, 4, 16, 0, 4); ctx.close_path(); grad_fill(tuple(min(1, v * 1.3) for v in beard), beard, 0, 50, lw=1.8)
        ctx.new_path(); ctx.move_to(24, 18); ctx.curve_to(30, 14, 38, 15, 40, 19); ctx.curve_to(34, 20, 28, 21, 24, 18); col(beard); ctx.fill()    # moustache
    if j > 0.05: ellipse(34, 23 + 4 * j, 3 + 2 * j, 2 + 4 * j, (0.18, 0.05, 0.05))
    ellipse(23, -6, 6.5, 4.0, (0.97, 0.96, 0.94), (0.25, 0.15, 0.1), 1.4)
    circle(25.5, -6, 3.0, (0.25, 0.32, 0.5)); circle(25.8, -6, 1.4, (0.02, 0.02, 0.02)); circle(26.5, -7.2, 0.9, (1, 1, 1))
    line([(12, -13 + 3 * brow), (31, -16 - 2 * brow)], 4.5, hair or (0.2, 0.13, 0.08))                  # determined brow
    circle(38.5, 9, 1.6, (0.3, 0.15, 0.12))

def knight(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -700 or r["x"] > W + 700: return None
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    gl = r["glow"]; em = r["emo"]
    TAB = lk.get("tabard", (0.1, 0.2, 0.55)); TABD = tuple(v * 0.6 for v in TAB); CAPE = lk.get("cape", (0.55, 0.06, 0.08)); CAPED = tuple(v * 0.55 for v in CAPE)
    SK = lk.get("skin", (0.88, 0.7, 0.58)); HAIR = lk.get("hair", (0.42, 0.26, 0.13)); BEARD = lk.get("beard", (0.45, 0.28, 0.14))
    soft_shadow(r["x"], GROUND + 4, 120 * r["sc"] * (1 - min(0.9, r["lift"] / 500)), 20 * r["sc"], 0.5)
    if em in ("punch", "swing", "slam", "dash"):                                                   # light trail behind the blade
        pts = [g_tip_world(who, tt - k * 0.012) for k in range(10)]
        if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 150:
            for k in range(9):
                line([pts[k], pts[k + 1]], 46 * (1 - k / 9) * r["sc"], (0.45, 0.7, 1.0), 0.5 * (1 - k / 9))
                line([pts[k], pts[k + 1]], 16 * (1 - k / 9) * r["sc"], (0.92, 0.97, 1.0), 0.75 * (1 - k / 9))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(0, -r["lift"])
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    sw = math.sin(tt * 2.1) * 14 + (40 if em == "dash" else 0)
    cape = [tp(0.97, -30), tp(0.97, 20), (hip[0] - 30 + sw * 0.4, -40), (hip[0] - 110 - sw, -22), (hip[0] - 190 - sw * 1.6, -60), tp(0.55, -70)]   # cape behind
    smooth_path(cape); g = cairo.LinearGradient(hip[0] - 190, 0, hip[0] + 20, 0); g.add_color_stop_rgb(0, *CAPED); g.add_color_stop_rgb(1, *CAPE)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    for k_ in range(3): line([_lp(tp(0.9, -20), tp(0.9, 10), k_ / 2), (hip[0] - 60 - k_ * 50 - sw, -40)], 2, CAPED, 0.5)
    if lk.get("fur"):
        for k_ in range(9): circle(*_lp(tp(0.98, -40), tp(0.98, 34), k_ / 8), 20, (0.42, 0.3, 0.2), (0.2, 0.13, 0.08), 1.5)
    ef_, hf_ = r["ef"], r["hf"]
    if em in ("guard", "roar", "parry", "swing", "slam", "rise", "angry", "determined"):           # both hands on the grip
        d_ = (math.cos(r["sa"]), math.sin(r["sa"])); gp_ = (r["hn"][0] - d_[0] * 42, r["hn"][1] - d_[1] * 42)
        ef_, hf_ = _ik(shf, gp_, L_UA, L_FA, 1)
    _plate([shf, ef_, hf_], [42, 36, 28], STEEL_D); ellipse(hf_[0], hf_[1], 22, 18, STEEL_D, STEEL_E, 2)      # far arm
    for (hp_, kk, ft, c_) in (((hip[0] - 8, hip[1]), r["kf"], r["ff"], STEEL_D), (hip, r["kn"], r["fn"], STEEL)):              # legs + sabatons
        _plate([hp_, kk, ft], [56, 42, 28], c_)
        ctx.new_path(); ctx.move_to(ft[0] - 24, ft[1] - 24); ctx.line_to(ft[0] + 50, ft[1] - 8); ctx.line_to(ft[0] + 46, ft[1] + 2); ctx.line_to(ft[0] - 26, ft[1] + 2); ctx.close_path()
        grad_fill(c_, tuple(v * 0.6 for v in c_), ft[1] - 24, ft[1] + 2, lw=2)
    hem_y = max(r["kn"][1], r["kf"][1]) - 10
    xs = [r["kn"][0], r["kf"][0], hip[0]]
    skirt = [tp(0.0, -56), tp(0.0, 60), (max(xs) + 30, hem_y), (_lp(r["kn"], r["kf"], 0.5)[0], hem_y + 30), (min(xs) - 40, hem_y)]
    smooth_path(skirt); g = cairo.LinearGradient(min(xs) - 40, 0, max(xs) + 30, 0); g.add_color_stop_rgb(0, *TABD); g.add_color_stop_rgb(1, *TAB)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    line([(min(xs) - 36, hem_y - 4), (max(xs) + 26, hem_y - 4)], 4, (0.95, 0.78, 0.3), 0.8)
    body = [tp(0.0, -50), tp(0.5, -50), tp(0.9, -58), tp(1.0, -26), tp(1.0, 30), tp(0.9, 60), tp(0.55, 56), tp(0.0, 54)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -60), *tp(0.5, 62)); g.add_color_stop_rgb(0, *TABD); g.add_color_stop_rgb(0.65, *tuple(min(1, v * 1.35) for v in TAB)); g.add_color_stop_rgb(1, *TAB)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.5); ctx.stroke()
    if lk.get("crowns", True):
        for (t_, w_) in ((0.68, -4), (0.68, 30), (0.42, 14)): _crown_icon(*tp(t_, w_), 1.15)
    line([tp(0.08, -50), tp(0.08, 54)], 12, (0.3, 0.2, 0.12)); ctx.rectangle(*tp(0.08, 20), 20, 16); col((1, 0.82, 0.35)); ctx.fill()   # belt
    ctx.new_path(); ctx.move_to(*tp(0.94, -30)); ctx.line_to(*tp(1.1, -26)); ctx.line_to(*tp(1.08, 22)); ctx.line_to(*tp(0.95, 30)); ctx.close_path()   # gorget
    grad_fill(STEEL, STEEL_D, tp(1.1, 0)[1], tp(0.94, 0)[1], lw=2)
    rlimb([tp(0.98, 4), head], [28, 26], tuple(v * 0.8 for v in SK), 2.0)
    ctx.save(); ctx.translate(*head); ctx.rotate(r["ha"]); ctx.scale(1.18, 1.18)
    j = max(r["jaw"], speaking(who, tt) * 0.5)
    _face_profile(SK, j, BEARD, None if lk.get("helmet") else HAIR)
    if lk.get("helmet"):                                                                           # round helmet with a nose guard
        ctx.new_path(); ctx.move_to(-40, 0); ctx.curve_to(-42, -46, -4, -62, 22, -54); ctx.curve_to(36, -48, 40, -30, 38, -16); ctx.line_to(-40, -6); ctx.close_path()
        grad_fill(STEEL, STEEL_D, -62, 0, lw=2.2); line([(34, -18), (40, 10)], 7, STEEL_D); line([(-40, -10), (38, -18)], 5, (0.7, 0.55, 0.25))
    else:                                                                                          # golden crown
        ctx.new_path(); ctx.move_to(-34, -30); ctx.line_to(-36, -62); ctx.line_to(-22, -46); ctx.line_to(-8, -70); ctx.line_to(6, -48); ctx.line_to(20, -68); ctx.line_to(28, -44)
        ctx.line_to(34, -56); ctx.line_to(30, -28); ctx.curve_to(10, -36, -14, -36, -34, -30); ctx.close_path()
        grad_fill((1, 0.88, 0.45), (0.72, 0.5, 0.15), -70, -28, lw=2)
        for (gx_, gc_) in ((-6, (0.85, 0.1, 0.12)), (14, (0.2, 0.4, 0.95))): circle(gx_, -36, 4.5, gc_, (0.4, 0.25, 0.05), 1.2)
    ctx.restore()
    ctx.new_path(); ctx.save(); ctx.translate(*tp(0.93, 0)); ctx.rotate(le); ctx.scale(52, 36); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()   # pauldron
    grad_fill(STEEL, STEEL_D, tp(0.93, 0)[1] - 40, tp(0.93, 0)[1], lw=2.2)
    _plate([sh, r["en"], r["hn"]], [44, 38, 30])                                                    # near arm + Excalibur
    _excalibur(r["hn"], r["sa"], tt, gl)
    ellipse(r["hn"][0], r["hn"][1], 23, 19, STEEL, STEEL_E, 2)
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(hip, neck, 0.65))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 - 150)

def _jackolantern(x, y, rad, tt, lit=1.0, rot=0.0, flame=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    if lit > 0.05:
        g = cairo.RadialGradient(0, 0, rad * 0.3, 0, 0, rad * 3.2); g.add_color_stop_rgba(0, 1, 0.55, 0.1, 0.45 * lit); g.add_color_stop_rgba(1, 1, 0.4, 0.05, 0)
        ctx.new_path(); ctx.arc(0, 0, rad * 3.2, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for k_ in (-0.62, 0.62, -0.3, 0.3, 0.0):                                                       # ribbed pumpkin
        ctx.new_path(); ctx.save(); ctx.translate(k_ * rad * 0.8, 0); ctx.scale(rad * (0.55 if k_ else 0.6), rad * 0.88); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        g = cairo.RadialGradient(k_ * rad * 0.6 - rad * 0.2, -rad * 0.4, 2, 0, 0, rad * 1.2); g.add_color_stop_rgb(0, 1, 0.62, 0.18); g.add_color_stop_rgb(1, 0.62, 0.26, 0.04)
        ctx.set_source(g); ctx.fill_preserve(); col((0.35, 0.14, 0.02), 0.8); ctx.set_line_width(max(1.2, rad * 0.04)); ctx.stroke()
    line([(0, -rad * 0.82), (rad * 0.12, -rad * 1.1)], rad * 0.16, (0.3, 0.4, 0.15))
    fl = (0.8 + 0.2 * math.sin(tt * 17) * math.sin(tt * 7)) * lit
    fc = (1, 0.85 * fl + 0.1, 0.3 * fl) if lit > 0.05 else (0.12, 0.05, 0.02)
    for sx_ in (-1, 1):                                                                            # carved eyes
        ctx.new_path(); ctx.move_to(sx_ * rad * 0.15, -rad * 0.1); ctx.line_to(sx_ * rad * 0.55, -rad * 0.05); ctx.line_to(sx_ * rad * 0.38, -rad * 0.42); ctx.close_path(); col(fc); ctx.fill()
    ctx.new_path(); ctx.move_to(-rad * 0.6, rad * 0.22)                                           # jagged grin
    for k_ in range(9): ctx.line_to(-rad * 0.6 + k_ * rad * 0.15, rad * (0.22 if k_ % 2 == 0 else 0.34))
    ctx.line_to(rad * 0.6, rad * 0.22); ctx.curve_to(rad * 0.45, rad * 0.62, -rad * 0.45, rad * 0.62, -rad * 0.6, rad * 0.22); ctx.close_path(); col(fc); ctx.fill()
    ctx.restore()
    if flame and lit > 0.05: _flames(x, y - rad * 0.9, rad * 0.45, rad * 1.4, tt, 0.9 * lit, seed=int(rad))

def _saber(h, sa, tt):
    d = (math.cos(sa), math.sin(sa)); q = (-d[1], d[0]); L = 300
    pts = []
    for k in range(11):
        u = k / 10; c_ = math.sin(u * math.pi * 0.9) * 34 * u
        pts.append((h[0] + d[0] * L * u + q[0] * c_, h[1] + d[1] * L * u + q[1] * c_))
    ctx.new_path(); ctx.move_to(pts[0][0] + q[0] * 9, pts[0][1] + q[1] * 9)
    for k, p_ in enumerate(pts[1:], 1): w_ = 9 * (1 - k / 11) + 1; ctx.line_to(p_[0] + q[0] * w_, p_[1] + q[1] * w_)
    for k, p_ in reversed(list(enumerate(pts[:-1]))): w_ = 7 * (1 - k / 11); ctx.line_to(p_[0] - q[0] * w_, p_[1] - q[1] * w_)
    ctx.close_path(); grad_fill((0.86, 0.88, 0.92), (0.4, 0.42, 0.47), min(p[1] for p in pts), max(p[1] for p in pts), lw=1.8)
    for k in range(10): line([pts[k], pts[k + 1]], 2, (1, 0.55, 0.2), 0.35 + 0.25 * math.sin(tt * 5 + k))   # ember glint on the edge
    ctx.new_path(); ctx.arc(h[0] - d[0] * 10 + q[0] * 22, h[1] - d[1] * 10 + q[1] * 22, 26, 0, 2 * math.pi); col((0.55, 0.42, 0.2)); ctx.set_line_width(5); ctx.stroke()   # knuckle bow
    line([h, (h[0] - d[0] * 56, h[1] - d[1] * 56)], 12, (0.1, 0.08, 0.07))
    return pts[-1]

def _horseman_body(who, tt, r, lk):
    hip, sh, shf, neck, head = r["hip"], r["sh"], r["shf"], r["neck"], r["head"]
    COAT, COATD, RIM = (0.22, 0.23, 0.29), (0.09, 0.09, 0.11), (0.55, 0.62, 0.85)
    em = r["emo"]
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(0, -r["lift"])
    le = math.atan2(sh[0] - hip[0], -(sh[1] - hip[1])); ux, uy = math.cos(le), math.sin(le)
    def tp(t, w): return (hip[0] + (neck[0] - hip[0]) * t + ux * w, hip[1] + (neck[1] - hip[1]) * t + uy * w)
    sw = math.sin(tt * 1.8) * 18 + (60 if em in ("dash", "punch", "swing") else 0)
    tails = [tp(0.7, -58), tp(0.0, -70), (hip[0] - 150 - sw, -70)]                                 # coat tails streaming behind
    ctx.new_path(); ctx.move_to(*tails[0]); ctx.curve_to(*tp(0.2, -90), *(hip[0] - 90 - sw * 0.5, -130), *tails[2])
    for k_ in range(6): ctx.line_to(hip[0] - 150 - sw + k_ * 26, -70 + (30 if k_ % 2 else -10))
    ctx.line_to(*tp(0.0, 0)); ctx.close_path(); grad_fill(COAT, COATD, -400, -40, lw=2)
    rlimb([shf, r["ef"], r["hf"]], [40, 34, 28], COATD, 2.2); ellipse(r["hf"][0], r["hf"][1], 20, 17, (0.06, 0.06, 0.07), EDGE, 2)      # far arm
    for (hp_, kk, ft, c_) in (((hip[0] - 6, hip[1]), r["kf"], r["ff"], (0.12, 0.12, 0.14)), (hip, r["kn"], r["fn"], (0.19, 0.18, 0.21))):
        ank = _lp(kk, ft, 0.9)
        rlimb([hp_, kk], [48, 38], c_, 2.2)
        rlimb([_lp(hp_, kk, 0.8), kk, ank], [42, 40, 32], (0.07, 0.07, 0.08), 2.2)                  # tall riding boots
        line([_lp(kk, ank, 0.2), _lp(kk, ank, 0.75)], 3, (0.5, 0.55, 0.7), 0.35)
        ctx.new_path(); ctx.move_to(ank[0] - 24, ank[1]); ctx.line_to(ft[0] + 48, ft[1] - 6); ctx.line_to(ft[0] + 46, ft[1] + 2); ctx.line_to(ft[0] - 28, ft[1] + 2); ctx.close_path(); col((0.03, 0.03, 0.035)); ctx.fill()
    hem_y = max(r["kn"][1], r["kf"][1]) + 40
    xs = [r["kn"][0], r["kf"][0], hip[0]]
    ctx.new_path(); ctx.move_to(*tp(0.55, -58)); ctx.line_to(*tp(0.55, 58)); ctx.line_to(max(xs) + 40, hem_y - 20)   # long coat, tattered hem
    n_ = 9; x0_, x1_ = max(xs) + 40, min(xs) - 70
    for k_ in range(1, n_ + 1): ctx.line_to(x0_ + (x1_ - x0_) * k_ / n_, hem_y + (28 if k_ % 2 else -4) + math.sin(tt * 3 + k_) * 6)
    ctx.close_path(); g = cairo.LinearGradient(x1_, 0, x0_, 0); g.add_color_stop_rgb(0, *COATD); g.add_color_stop_rgb(0.75, *COAT); g.add_color_stop_rgb(1, *tuple(v * 1.3 for v in COAT))
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.2); ctx.stroke()
    body = [tp(0.0, -50), tp(0.5, -50), tp(0.92, -60), tp(1.02, -28), tp(1.02, 30), tp(0.9, 62), tp(0.5, 56), tp(0.0, 54)]
    smooth_path(body); g = cairo.LinearGradient(*tp(0.5, -60), *tp(0.5, 62)); g.add_color_stop_rgb(0, *COATD); g.add_color_stop_rgb(0.7, *COAT); g.add_color_stop_rgb(1, *RIM)
    ctx.set_source(g); ctx.fill_preserve(); col(EDGE); ctx.set_line_width(2.4); ctx.stroke()
    for k_ in range(5): circle(*tp(0.2 + k_ * 0.16, 40), 5, (0.55, 0.42, 0.2), EDGE, 1.2)            # tarnished buttons
    line([tp(0.12, -50), tp(0.12, 54)], 10, (0.2, 0.12, 0.08))
    for tier, (t_, L_) in enumerate(((1.0, 0.42), (0.98, 0.26))):                                   # two-tier shoulder capelet, ragged
        a_, b_ = tp(t_, -78), tp(t_, 78)
        ctx.new_path(); ctx.move_to(*tp(t_ + 0.04, -30)); ctx.curve_to(*a_, *a_, *tp(t_ - L_, -84))
        for k_ in range(8): ctx.line_to(*tp(t_ - L_ + (0.06 if k_ % 2 else 0), -84 + k_ * 24))
        ctx.curve_to(*b_, *b_, *tp(t_ + 0.04, 30)); ctx.close_path(); grad_fill(COAT if tier else tuple(v * 1.2 for v in COAT), COATD, tp(t_ + 0.04, 0)[1], tp(t_ - L_, 0)[1], lw=2)
    nk_ = tp(1.08, 0)                                                                                # high collar, empty
    ctx.new_path(); ctx.move_to(*tp(0.96, -40)); ctx.line_to(*tp(1.16, -46)); ctx.line_to(*tp(1.18, 34)); ctx.line_to(*tp(0.96, 36)); ctx.close_path(); grad_fill(COAT, COATD, tp(1.18, 0)[1], tp(0.96, 0)[1], lw=2)
    ctx.new_path(); ctx.save(); ctx.translate(*tp(1.15, -4)); ctx.rotate(le); ctx.scale(40, 11); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(*tp(1.15, -4), 2, *tp(1.15, -4), 40); g.add_color_stop_rgb(0, 1, 0.5, 0.1); g.add_color_stop_rgb(0.45, 0.45, 0.12, 0.02); g.add_color_stop_rgb(1, 0.02, 0.02, 0.02)
    ctx.set_source(g); ctx.fill()
    rlimb([sh, r["en"], r["hn"]], [42, 36, 30], COAT, 2.2)                                           # near arm + saber
    _saber(r["hn"], r["sa"], tt)
    ellipse(r["hn"][0], r["hn"][1], 18, 16, (0.05, 0.05, 0.05), EDGE, 2)
    ctx.restore()
    return l_world(r, tp(1.15, -4))

def horseman(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -700 or r["x"] > W + 700: return None
    fade = track_at("fade_" + who, tt, 0.0)
    if fade >= 0.999: return None
    em = r["emo"]; sc = r["sc"]
    soft_shadow(r["x"], GROUND + 4, 110 * sc, 18 * sc, 0.5 * (1 - fade))
    if em in ("punch", "swing", "dash"):                                                             # ember trail behind the saber
        pts = [g_tip_world(who, tt - k * 0.012) for k in range(10)]
        if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) > 150:
            for k in range(9): line([pts[k], pts[k + 1]], 30 * (1 - k / 9) * sc, (1, 0.4, 0.08), 0.45 * (1 - k / 9))
    bc_ = l_world(r, _lp(r["hip"], r["neck"], 0.6))                                                  # cold moonlight behind him (silhouette reads)
    g = cairo.RadialGradient(bc_[0], bc_[1], 30, bc_[0], bc_[1], 520 * sc); g.add_color_stop_rgba(0, 0.45, 0.55, 0.8, 0.28 * (1 - fade)); g.add_color_stop_rgba(1, 0.4, 0.5, 0.8, 0)
    ctx.new_path(); ctx.arc(bc_[0], bc_[1], 520 * sc, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    if fade > 0.001: ctx.push_group()
    collar = _horseman_body(who, tt, r, lk)
    hold = track_at("hold_" + who, tt, 1.0)
    if hold > 0.05:
        hf = l_world(r, (r["hf"][0] + 10, r["hf"][1] - 38))
        _jackolantern(hf[0], hf[1], 44 * sc * hold, tt, 1.0)
    if fade > 0.001: ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - fade)
    rnd = random.Random(5)                                                                           # smoke + embers where the head should be
    for k in range(10):
        ph = (tt * 0.5 + k / 10) % 1.0
        px_ = collar[0] + math.sin(tt * 1.3 + k) * 24 * sc + ph * rnd.uniform(-40, 40) * sc; py_ = collar[1] - ph * 230 * sc
        rr_ = (16 + 46 * ph) * sc
        g = cairo.RadialGradient(px_, py_, 0, px_, py_, rr_); g.add_color_stop_rgba(0, 0.42, 0.4, 0.44, 0.6 * (1 - ph) * (1 - fade)); g.add_color_stop_rgba(1, 0.3, 0.3, 0.34, 0)
        ctx.new_path(); ctx.arc(px_, py_, rr_, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for k in range(14):
        ph = (tt * 0.8 + rnd.random()) % 1.0
        circle(collar[0] + rnd.uniform(-30, 30) * sc + math.sin(tt * 3 + k) * 12, collar[1] - ph * 260 * sc, rnd.uniform(2, 4.5) * sc, (1, rnd.uniform(0.35, 0.7), 0.1), a=0.9 * (1 - ph) * (1 - fade))
    if fade > 0.001:                                                                                 # dissolving: embers + a flock of crows
        cx_, cy_ = l_world(r, _lp(r["hip"], r["neck"], 0.5))
        for k in range(int(80 * min(1, fade * 1.5))):
            ph = (fade * 1.2 + rnd.random() * 0.6) % 1.0
            circle(cx_ + rnd.uniform(-160, 160) * sc, cy_ + rnd.uniform(-260, 300) * sc - ph * 300, rnd.uniform(2, 6), (1, rnd.uniform(0.3, 0.7), 0.1), a=0.9 * (1 - ph))
        for k in range(9):
            a_ = -math.pi / 2 + rnd.uniform(-1.2, 1.2); d_ = fade * rnd.uniform(500, 900)
            bx_, by_ = cx_ + math.cos(a_) * d_, cy_ + math.sin(a_) * d_; fl_ = math.sin(tt * 18 + k) * 0.6
            ctx.save(); ctx.translate(bx_, by_); ctx.scale(sc * 1.3, sc * 1.3)
            ctx.new_path(); ctx.move_to(-30, -14 * fl_); ctx.curve_to(-12, -6, -6, 0, 0, 0); ctx.curve_to(6, 0, 12, -6, 30, -14 * fl_); ctx.curve_to(12, 4, 6, 8, 0, 6); ctx.curve_to(-6, 8, -12, 4, -30, -14 * fl_)
            col((0.03, 0.03, 0.04), 1 - max(0, fade - 0.7) / 0.3); ctx.fill(); ctx.restore()
    kb_ = track_at("pk_burst", tt, 1.0)                                                              # pumpkin bursts into fire
    if 0.0 < kb_ < 1.0: draw_real_impact(track_at("pk_x", tt, 0.0), track_at("pk_y", tt, 0.0), kb_, True, False, 11, "fire")
    if track_at("pk_on", tt, 0.0) > 0.5:                                                             # the thrown flaming pumpkin
        for k in range(8, 0, -1):
            qx_, qy_ = track_at("pk_x", tt - k * 0.018, 0.0), track_at("pk_y", tt - k * 0.018, 0.0)
            circle(qx_, qy_, (40 - k * 3.5) * sc, (1, 0.45 + 0.04 * k, 0.08), a=0.45 * (1 - k / 9))
        _jackolantern(track_at("pk_x", tt, 0.0), track_at("pk_y", tt, 0.0), 40 * sc, tt, 1.0, rot=tt * 9, flame=False)
    HITPTS[who] = l_world(r, _lp(r["hip"], r["neck"], 0.65))
    return (collar[0], collar[1] - 200 * sc)

def draw_hollow(tt):
    """Sleepy Hollow at night (autumn, no snow): harvest moon, bare trees, a covered bridge over a creek, fog, pumpkins, falling leaves."""
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    g = cairo.LinearGradient(0, -300, 0, 1260); g.add_color_stop_rgb(0, 0.02, 0.03, 0.08); g.add_color_stop_rgb(0.65, 0.06, 0.08, 0.17); g.add_color_stop_rgb(1, 0.17, 0.16, 0.24)
    ctx.set_source(g); ctx.fill()
    rnd = random.Random(44)
    for _ in range(110):
        x_, y_ = rnd.uniform(-800, W + 800), rnd.uniform(-600, 900); tw_ = 0.5 + 0.5 * math.sin(tt * rnd.uniform(1, 3) + rnd.uniform(0, 6))
        circle(x_, y_, rnd.uniform(0.8, 2.0), (0.95, 0.93, 0.85), a=0.15 + 0.5 * tw_)
    mx, my = 760, 420                                                                                # harvest moon
    g = cairo.RadialGradient(mx, my, 40, mx, my, 560); g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.35); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
    ctx.new_path(); ctx.arc(mx, my, 560, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.arc(mx, my, 125, 0, 2 * math.pi); g = cairo.RadialGradient(mx - 30, my - 30, 10, mx, my, 130); g.add_color_stop_rgb(0, 1, 0.95, 0.78); g.add_color_stop_rgb(1, 0.95, 0.72, 0.42); ctx.set_source(g); ctx.fill()
    for (cx_, cy_, r_) in ((720, 390, 22), (800, 460, 30), (770, 380, 12)): circle(cx_, cy_, r_, (0.85, 0.62, 0.36), a=0.35)
    for k in range(3):                                                                               # thin clouds across the moon
        y_ = 380 + k * 70; x_ = (tt * (14 + k * 6) + k * 400) % (W + 1400) - 700
        g = cairo.LinearGradient(x_ - 400, 0, x_ + 400, 0); g.add_color_stop_rgba(0, 0.1, 0.1, 0.16, 0); g.add_color_stop_rgba(0.5, 0.12, 0.12, 0.18, 0.7); g.add_color_stop_rgba(1, 0.1, 0.1, 0.16, 0)
        ctx.new_path(); ctx.save(); ctx.translate(x_, y_); ctx.scale(420, 26); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.set_source(g); ctx.fill()
    HZ = 1240
    def bare_tree(x_, base, h_, c_, seed, w0=22):
        rr = random.Random(seed)
        def br(x0, y0, ang, L, w, d):
            x1, y1 = x0 + math.sin(ang) * L, y0 - math.cos(ang) * L
            line([(x0, y0), (x1, y1)], w, c_)
            if d > 0:
                for s_ in (-1, 1): br(x1, y1, ang + s_ * rr.uniform(0.25, 0.7), L * rr.uniform(0.6, 0.78), w * 0.66, d - 1)
        br(x_, base, rr.uniform(-0.08, 0.08), h_ * 0.38, w0, 5)
    for k, x_ in enumerate(range(-800, W + 900, 95)):                                                # far treeline
        bare_tree(x_ + (k * 37) % 50, HZ - 20, 260 + (k * 53) % 140, (0.07, 0.08, 0.13), k, 10)
    ctx.new_path(); ctx.move_to(-900, HZ - 30); ctx.curve_to(-200, HZ - 90, 400, HZ - 50, 900, HZ - 80); ctx.curve_to(1200, HZ - 100, 1600, HZ - 60, W + 900, HZ - 60)
    ctx.line_to(W + 900, HZ + 80); ctx.line_to(-900, HZ + 80); ctx.close_path(); col((0.06, 0.07, 0.1)); ctx.fill()
    ctx.rectangle(-900, HZ + 20, W + 1800, 70); g = cairo.LinearGradient(0, HZ + 20, 0, HZ + 90); g.add_color_stop_rgb(0, 0.08, 0.1, 0.16); g.add_color_stop_rgb(1, 0.04, 0.05, 0.08); ctx.set_source(g); ctx.fill()   # creek
    for k in range(6): line([(mx - 60 + k * 14, HZ + 30 + k * 9), (mx + 60 - k * 10, HZ + 30 + k * 9)], 3, (1, 0.8, 0.5), 0.35 - k * 0.05)
    bx0, bx1, by = 620, 1340, HZ + 10                                                                # the covered bridge
    ctx.rectangle(bx0, by - 190, bx1 - bx0, 190); g = cairo.LinearGradient(0, by - 190, 0, by); g.add_color_stop_rgb(0, 0.3, 0.12, 0.09); g.add_color_stop_rgb(1, 0.16, 0.06, 0.05); ctx.set_source(g); ctx.fill()
    for x_ in range(bx0, bx1, 24): line([(x_, by - 188), (x_, by)], 2, (0.1, 0.04, 0.03), 0.6)
    ctx.new_path(); ctx.move_to(bx0 - 40, by - 180); ctx.line_to(bx0 + 60, by - 280); ctx.line_to(bx1 + 40, by - 280); ctx.line_to(bx1 + 40, by - 180); ctx.close_path(); col((0.12, 0.1, 0.1)); ctx.fill()   # roof
    for x_ in range(bx0 + 110, bx1 - 40, 130): ctx.rectangle(x_, by - 140, 60, 40); col((0.04, 0.02, 0.02)); ctx.fill()   # side windows
    ctx.new_path(); ctx.move_to(bx0 - 10, by); ctx.line_to(bx0 - 10, by - 150); ctx.line_to(bx0 + 40, by - 200); ctx.line_to(bx0 + 90, by - 150); ctx.line_to(bx0 + 90, by); ctx.close_path()
    col((0.0, 0.0, 0.0)); ctx.fill()                                                                 # dark portal
    ctx.rectangle(bx0 - 30, by, bx1 - bx0 + 60, 18); col((0.1, 0.07, 0.06)); ctx.fill()
    for x_ in (bx0 + 100, bx0 + 360, bx0 + 620): ctx.rectangle(x_, by + 18, 22, 60); col((0.08, 0.06, 0.05)); ctx.fill()
    ctx.rectangle(-900, HZ + 88, W + 1800, H + 900)                                                  # meadow + dirt road
    g = cairo.LinearGradient(0, HZ + 88, 0, H); g.add_color_stop_rgb(0, 0.12, 0.12, 0.1); g.add_color_stop_rgb(1, 0.06, 0.06, 0.05); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.move_to(-900, GROUND - 70); ctx.curve_to(0, GROUND - 90, 400, GROUND - 120, bx0 - 10, HZ + 90); ctx.line_to(bx0 + 120, HZ + 90)
    ctx.curve_to(700, GROUND - 60, 1200, GROUND + 40, W + 900, GROUND + 60); ctx.line_to(W + 900, H + 900); ctx.line_to(-900, H + 900); ctx.close_path()
    g = cairo.LinearGradient(0, HZ + 90, 0, H); g.add_color_stop_rgb(0, 0.22, 0.18, 0.14); g.add_color_stop_rgb(1, 0.1, 0.08, 0.06); ctx.set_source(g); ctx.fill()
    for k in range(-6, 14):                                                                          # split-rail fence
        fx_ = k * 120; fy_ = GROUND - 130
        line([(fx_, fy_ + 70), (fx_, fy_ - 40)], 9, (0.16, 0.12, 0.09))
    for yy in (GROUND - 160, GROUND - 110): line([(-900, yy - 30), (W + 900, yy + 10)], 7, (0.2, 0.15, 0.11))
    bare_tree(-40, GROUND + 20, 1400, (0.04, 0.035, 0.04), 7, 60)                                    # big gnarled tree in front
    for (px_, py_, r_, lit_) in ((-300, GROUND - 60, 34, 1.0), (140, GROUND - 92, 24, 0.0), (1160, GROUND - 70, 30, 0.8), (1330, GROUND - 60, 38, 0.0)):
        _jackolantern(px_, py_, r_, tt, lit_, flame=False)
    for k in range(4):                                                                               # drifting ground fog
        y_ = HZ + 40 + k * 90; x_ = (tt * (22 + k * 10) + k * 300) % 1600 - 800
        for dx_ in (-1600, 0, 1600):
            g = cairo.RadialGradient(x_ + dx_ + 800, y_, 20, x_ + dx_ + 800, y_, 900); g.add_color_stop_rgba(0, 0.55, 0.6, 0.72, 0.16); g.add_color_stop_rgba(1, 0.55, 0.6, 0.72, 0)
            ctx.new_path(); ctx.save(); ctx.translate(x_ + dx_ + 800, y_); ctx.scale(1, 0.12); ctx.arc(0, 0, 900, 0, 2 * math.pi); ctx.restore(); ctx.set_source(g); ctx.fill()
    rl = random.Random(9)                                                                            # falling leaves
    for k in range(26):
        sp_ = rl.uniform(70, 140); x0_ = rl.uniform(-400, W + 400); ph_ = rl.uniform(0, 100)
        y_ = (ph_ * 37 + tt * sp_) % (H + 200) - 100; x_ = x0_ + math.sin(tt * 1.5 + k) * 60 - tt * 25 % (W + 800)
        x_ = (x_ + 400) % (W + 800) - 400
        ctx.save(); ctx.translate(x_, y_); ctx.rotate(tt * 2 + k); ctx.scale(1, 0.5 + 0.5 * math.sin(tt * 3 + k))
        ctx.new_path(); ctx.move_to(-12, 0); ctx.curve_to(-6, -9, 6, -9, 12, 0); ctx.curve_to(6, 9, -6, 9, -12, 0)
        col(((0.75, 0.32, 0.08), (0.62, 0.15, 0.06), (0.8, 0.55, 0.12))[k % 3], 0.85); ctx.fill(); ctx.restore()
