# Short helpers for writing episode scripts.
def S(who, text, emo, **kw): return ("say", who, text, dict(emo=emo, **kw))
def N(text, **kw): return ("narr", "narr", text, kw)
def CUT(s, x, y): return ("pause", None, None, {"dur": 0.0, "zoom": (s, x, y), "cut": True})
def ZOOM(s, x, y, d=0.0): return ("pause", None, None, {"dur": d, "zoom": (s, x, y)})
def PAUSE(d): return ("pause", None, None, {"dur": d})
def EMO(who, emo, dur=0.0, **kw): return ("emo", who, None, dict(emo=emo, dur=dur, **kw))
def PROP(who, item): return ("prop", who, None, {"item": item})
def SFX(name, dur=0.0, offset=0.0): return ("sfx", None, None, {"name": name, "dur": dur, "offset": offset})
def MOVE(who, a, b, dur=1.0, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def PLACE(who, x, emo=None):
    d = {"x": x}
    if emo: d["emo"] = emo
    return ("place", who, None, d)
def SCENE(bg): return ("scene", None, None, {"bg": bg})
def BG(bg): return ("bgswap", None, None, {"bg": bg})
def TIMER(left, **kw): return ("timer", None, None, dict(left=left, **kw))
def CLOCK(text, sub=""): return ("clock", None, text, {"sub": sub})
def STAMP(text, ok=None): return ("stamp", None, text, {"ok": ok})
def CHOICE(a, b, hold=2.2): return ("choice", None, None, {"a": a, "b": b, "hold": hold})
def MUSIC(mode): return ("music", None, None, {"mode": mode})
END = [N("*Follow* for a new story every day!"), ("end", None, None, {"dur": 2.2})]
