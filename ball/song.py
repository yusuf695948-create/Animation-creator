"""Original upbeat song (composed for this channel, no third-party music), synthesized with numpy.
make_song(sr, bars) -> mono float array. 4/4, 112 BPM, C major, progression C-G-Am-F | C-G-F-G.
"""
import numpy as np

BPM = 112

def _env(n, sr, a=0.004, d=0.25):
    t = np.arange(n) / sr
    return np.minimum(1, t / a) * np.exp(-t / d)

def _tone(f, dur, sr, harm, d):
    n = int(dur * sr); t = np.arange(n) / sr
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))
    return s * _env(n, sr, d=d)

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

CHORDS = [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50], [41, 45, 48], [43, 47, 50]]
# lead melody: (midi note or None, beats) per bar — original tune
MEL = [
    [(76, 1), (79, 1), (84, 1), (83, .5), (81, .5)],
    [(79, 1), (74, 1), (74, .5), (76, .5), (77, 1)],
    [(76, 1), (72, 1), (81, 1), (79, .5), (76, .5)],
    [(77, 2), (81, 1), (79, 1)],
    [(76, .5), (79, .5), (84, 1), (86, 1), (84, .5), (83, .5)],
    [(83, 1), (79, 1), (74, 2)],
    [(81, 1), (84, 1), (83, .5), (81, .5), (79, 1)],
    [(79, 2), (77, 1), (74, 1)],
]

def make_song(sr=44100, bars=24):
    beat = 60 / BPM
    n = int((bars * 4 * beat + 2) * sr)
    out = np.zeros(n)
    rng = np.random.default_rng(5)
    def add(sig, t, vol):
        i = int(t * sr); j = min(n, i + len(sig))
        if i < n: out[i:j] += sig[:j - i] * vol
    for b in range(bars):
        t0 = b * 4 * beat; ch = CHORDS[b % 8]
        # drums
        for q in range(4):
            tq = t0 + q * beat
            if q in (0, 2):
                nn = int(0.3 * sr); tt = np.arange(nn) / sr
                add(np.sin(2 * np.pi * (50 + 110 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.11), tq, 0.55)
            else:
                nn = int(0.2 * sr); add(rng.normal(0, 1, nn) * np.exp(-np.arange(nn) / sr / 0.05) + _tone(185, 0.2, sr, (1,), 0.05), tq, 0.18)
            for e in range(2):
                nn = int(0.04 * sr); h = np.diff(rng.normal(0, 1, nn), prepend=0) * np.exp(-np.arange(nn) / sr / 0.01)
                add(h, tq + e * beat / 2, 0.05)
        # bass (bouncy eighths)
        root = ch[0] - 12
        for e in range(8):
            add(_tone(midi(root + (12 if e % 4 == 3 else 0)), beat * 0.5, sr, (1, 0.6, 0.3), 0.12), t0 + e * beat / 2, 0.22)
        # piano chord stabs on off-beats
        for e in (1, 3, 5, 7):
            for m in ch:
                add(_tone(midi(m + 12), beat * 0.45, sr, (1, 0.45, 0.2, 0.1), 0.09), t0 + e * beat / 2, 0.06)
        # lead
        tb = t0
        for (m, d) in MEL[b % 8]:
            if m is not None:
                add(_tone(midi(m + (12 if (b // 8) % 3 == 1 else 0) * 0), d * beat * 0.95, sr, (1, 0.35, 0.18, 0.08), 0.35 * d), tb, 0.16)
                add(_tone(midi(m) * 2, d * beat * 0.9, sr, (1,), 0.15 * d), tb, 0.03)       # sparkle octave
            tb += d * beat
    end = int(bars * 4 * beat * sr)
    for m in (48, 52, 55, 60, 64):                                                       # final chord
        add(_tone(midi(m + 12), 2.0, sr, (1, 0.4, 0.2), 0.8), bars * 4 * beat, 0.08)
    out = np.tanh(out * 1.1) * 0.8
    return out[:int((bars * 4 * beat + 2) * sr)]

if __name__ == "__main__":
    import wave, sys
    sr = 24000; s = make_song(sr, 8)
    with wave.open(sys.argv[1] if len(sys.argv) > 1 else "song_preview.wav", "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((s * 32767).astype(np.int16).tobytes())
    print("song", len(s) / sr, "s")
