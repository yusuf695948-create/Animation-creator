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

def rlimb(pts, ws, c, lw=3.0):
    """Shaded tapered limb: outline, base colour, core shadow and highlight (light from the upper left)."""
    P, Q = _sub(pts, ws)
    _segs(P, [w + 2 * lw for w in Q], EDGE)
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
    else:
        p = dict(L_STAND)
    if emo in ("normal", "cover"):
        p["hip"] = (p["hip"][0], p["hip"][1] + math.sin(tt * 2.1) * 3); p["lean"] += math.sin(tt * 1.3) * 0.03
    return p

def l_rig(who, tt):
    x, walking = char_x(who, tt); emo, since = emo_at(who, tt)
    p = _prev_blend(who, tt, emo, since, l_pose)
    if walking:   # sprint cycle, arms trailing behind, mouth open
        ph = tt * 13
        p = dict(p, hip=(15, -305 - abs(math.sin(ph)) * 22), lean=0.62, nk=-0.15, jaw=max(p["jaw"], 0.8), trem=0.25, rot=0.0, cover=0.0,
                 fn=(15 + math.cos(ph) * 120, -max(0, math.sin(ph)) * 85), ff=(15 + math.cos(ph + math.pi) * 120, -max(0, math.sin(ph + math.pi)) * 85),
                 hn=(-150 + math.cos(ph + math.pi) * 70, -300), hf=(-180 + math.cos(ph) * 70, -340))
    hip = p["hip"]; le = p["lean"]
    neck = (hip[0] + math.sin(le) * L_SP, hip[1] - math.cos(le) * L_SP)
    sh = (hip[0] + math.sin(le) * (L_SP - 28), hip[1] - math.cos(le) * (L_SP - 28))
    ha = le + p["nk"]
    head = (neck[0] + math.sin(ha) * (L_NK + 38), neck[1] - math.cos(ha) * (L_NK + 38))
    hn, hf = p["hn"], p["hf"]
    if p["cover"] > 0:
        hn = _lp(hn, (head[0] + 20, head[1] + 8), p["cover"]); hf = _lp(hf, (head[0] + 8, head[1] + 16), p["cover"])
    shf = (sh[0] - 10, sh[1] - 4)
    en, hn = _ik(sh, hn, L_UA, L_FA, 1); ef, hf = _ik(shf, hf, L_UA, L_FA, 1)
    kn, fn = _ik(hip, p["fn"], L_TH, L_SH, -1); kf, ff = _ik((hip[0] - 6, hip[1]), p["ff"], L_TH, L_SH, -1)
    f = walking or CAST[who].get("facing", 1); sc = CAST[who]["look"].get("scale", 1.0)
    tr = p["trem"] * 5
    return dict(x=x + _jit(tt, 1, tr), f=f, sc=sc, rot=p["rot"], jaw=p["jaw"], cover=p["cover"], ha=ha, emo=emo,
                hip=hip, neck=neck, sh=sh, shf=shf, head=head, en=en, hn=hn, ef=ef, hf=hf, kn=kn, fn=fn, kf=kf, ff=ff,
                dy=_jit(tt, 2, tr * 0.6))

def l_world(r, p):
    c, s = math.cos(-r["rot"]), math.sin(-r["rot"])
    x, y = p[0] * c - p[1] * s + 330 * math.sin(r["rot"]), p[0] * s + p[1] * c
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

def lanky(who, tt):
    r = l_rig(who, tt); lk = CAST[who]["look"]
    if r["x"] < -500 or r["x"] > W + 500: return None
    SK = lk.get("skin", (0.86, 0.85, 0.82)); SF = tuple(v * 0.74 for v in SK)
    sx_ = r["sc"] * (1.0 + 2.3 * math.sin(min(1.0, r["rot"] / 1.47) * math.pi / 2))
    soft_shadow(r["x"], GROUND + 4, 95 * sx_, 20 * r["sc"])
    # swipe motion trails (world coords)
    if r["emo"] in ("punch", "swing", "kick"):
        for key in (("hn",) if r["emo"] == "punch" else ("hf",) if r["emo"] == "swing" else ("hn", "hf")):
            pts = [l_world(l_rig(who, tt - k * 0.011), l_rig(who, tt - k * 0.011)[key]) for k in range(9)]
            spd = math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
            if spd > 120:
                for k in range(8):
                    line([pts[k], pts[k + 1]], 26 * (1 - k / 8) * r["sc"], (1, 1, 1), 0.45 * (1 - k / 8))
    ctx.save(); ctx.translate(r["x"], GROUND + r["dy"]); ctx.scale(r["f"] * r["sc"], r["sc"]); ctx.translate(330 * math.sin(r["rot"]), 0); ctx.rotate(-r["rot"])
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
    for k_ in range(5):                                                       # ribs
        a_, b_ = tp(0.58 + k_ * 0.07, 33 - abs(k_ - 1.5) * 3), tp(0.54 + k_ * 0.07, 2)
        ctx.new_path(); ctx.move_to(*a_); ctx.curve_to(*_lp(a_, b_, 0.4), *_lp(a_, b_, 0.7), *b_); col(tuple(v * 0.58 for v in SK), 0.75); ctx.set_line_width(2.4); ctx.stroke()
        line([(a_[0] - ux * 2, a_[1] - uy * 2 - 4), (b_[0], b_[1] - 4)], 1.5, (1, 1, 1), 0.25)
    for k_ in range(6): _knob(tp(0.1 + k_ * 0.15, -21 - 4 * math.sin(k_ / 5 * math.pi)), 4.5, tuple(v * 0.9 for v in SK))   # spine
    line([tp(0.1, 20), tp(0.3, 8)], 2.2, tuple(v * 0.6 for v in SK), 0.6)                                                       # hip bone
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
    for (ex_, ey_, s_) in ((20, -6, 1.0), (33, -4, 0.75)):                                         # pale, pupil-less eyes in dark sockets
        ellipse(ex_, ey_, 9 * s_, 8 * s_, (0.25, 0.22, 0.22), a=0.85)
        ellipse(ex_ + 1, ey_, 5.5 * s_, 4.5 * s_ * (0.35 if r["emo"] == "ko" else 1), (0.96, 0.96, 0.93))
    line([(12, -16), (28, -18)], 2.5, tuple(v * 0.55 for v in SK), 0.8)
    if j <= 0.02: line([(14, 26), (36, 23)], 2.5, (0.3, 0.2, 0.2))
    if r["cover"] < 0.5 and r["emo"] in ("cover", "normal") and int(tt * 1.4) % 2 == 0:            # tears
        k_ = (tt * 1.4) % 1; ellipse(24, 6 + k_ * 34, 3, 5, (0.7, 0.85, 1.0), a=0.8 * (1 - k_))
    ctx.restore()
    # near limbs
    _leg(hip, r["kn"], r["fn"], SK)
    _arm(sh, r["en"], r["hn"], SK)
    ctx.restore()
    HITPTS[who] = l_world(r, _lp(r['hip'], r['neck'], 0.7))
    hx, hy = l_world(r, head)
    return (hx, hy - 120 - 170)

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
def draw_real_impact(px, py, k, big, metal, seed):
    rnd = random.Random(seed)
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
        if metal: line([(qx, qy), (qx - math.cos(a_) * 26, qy - math.sin(a_) * 26)], 4, c_, 1 - k)
        else: circle(qx, qy, rnd.uniform(4, 10) * s_ * (1 - k * 0.5), c_, a=0.8 * (1 - k))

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
        if state == "open":
            ctx.rectangle(x0 + 4, y0 + 4, 40, y1 - y0 - 4); grad_fill((0.36, 0.38, 0.41), (0.25, 0.26, 0.28), y0, y1, lw=3)
            ctx.rectangle(x1 - 44, y0 + 4, 40, y1 - y0 - 4); grad_fill((0.36, 0.38, 0.41), (0.25, 0.26, 0.28), y0, y1, lw=3)
        else:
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

def draw_site(tt, breach):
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
    _blast_door(170, "096", "open" if breach else "closed", tt)
    _blast_door(880, "682", "torn" if breach else "closed", tt)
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
