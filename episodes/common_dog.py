BLUE = (0.2, 0.45, 0.95); BROWN = (0.42, 0.24, 0.12)
def cast(mom_x=1350, mom_emo="normal"):
    return {
        "sam": dict(kind="stick", x=330, voice="am_puck", speed=1.08, facing=1, look=dict(cap=BLUE)),
        "dog": dict(kind="dog", x=690, voice="am_fenrir", speed=0.95),
        "mom": dict(kind="stick", x=mom_x, voice="af_sarah", speed=1.05, facing=-1, emo=mom_emo,
                    look=dict(dress=(0.9, 0.25, 0.3), hair=BROWN, hair_style="long")),
    }
