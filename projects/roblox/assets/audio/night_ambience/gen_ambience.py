# Night Shift - 3 AM gas station ambience, procedural and seamlessly looping.
# Run: python gen_ambience.py   (needs numpy; soundfile for .ogg, else writes .wav)
#
# How the seamless loop works: every layer is periodic over exactly LOOP seconds.
#  - Noise is made in the frequency domain (inverse FFT output is circular).
#  - Tones and LFOs use whole numbers of cycles per loop.
#  - One-shot events and reverb are added circularly, so tails wrap to the start.

import os, wave
import numpy as np

SR = 44100
LOOP = 180                      # seconds
N = SR * LOOP
SEED = 3                        # change for a different variation
OUT = os.path.dirname(os.path.abspath(__file__))

rng = np.random.default_rng(SEED)
t = np.arange(N) / SR
F = np.fft.rfftfreq(N, 1 / SR)

def db(x): return 10 ** (x / 20)
def per(f): return round(f * LOOP) / LOOP              # loop-safe frequency
def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-12)
def norm(x, level_db): return x / rms(x) * db(level_db)

def shaped(shape, n=N, freqs=F):
    """Random-phase noise with a given magnitude spectrum. Circular by construction."""
    spec = (rng.normal(size=freqs.size) + 1j * rng.normal(size=freqs.size)) * shape
    spec[0] = 0
    return np.fft.irfft(spec, n=n)

def bumps(centres, width, freqs=F):
    s = np.zeros_like(freqs)
    for c, a in centres:
        s += a * np.exp(-0.5 * ((freqs - c) / width) ** 2)
    return s

def band(lo, hi, freqs=F, slope=2):
    return 1 / (1 + (lo / np.maximum(freqs, 1e-3)) ** (2 * slope)) / (1 + (freqs / hi) ** (2 * slope))

def slow_env(cycles_max, lo, hi, seed_phase=None):
    """Smooth random envelope from whole-cycle sines, mapped into [lo, hi]."""
    e = np.zeros(N)
    for k in range(1, cycles_max + 1):
        e += rng.normal() / k * np.sin(2 * np.pi * k * t / LOOP + rng.uniform(0, 2 * np.pi))
    e = (e - e.min()) / (e.max() - e.min())
    return lo + (hi - lo) * e

def circ_window(centre_s, half_width_s):
    """Smooth 0..1 bump around a time, wrapping across the loop edge."""
    d = (t - centre_s + LOOP / 2) % LOOP - LOOP / 2
    return np.clip(1 - (d / half_width_s) ** 2, 0, 1) ** 2

def place(buf, ev, at_s, pan):
    """Add a mono event into stereo buffer at time at_s, wrapping around."""
    x = np.zeros(N)
    x[:ev.size] = ev
    x = np.roll(x, int(at_s * SR))
    buf[0] += x * np.sqrt(1 - pan) ; buf[1] += x * np.sqrt(pan)

def reverb(stereo, seconds, wet, darken=3000):
    """Circular convolution with a decaying-noise impulse response per channel."""
    out = np.empty_like(stereo)
    n_ir = int(seconds * SR)
    ti = np.arange(n_ir) / SR
    fi = np.fft.rfftfreq(n_ir, 1 / SR)
    for c in range(2):
        ir = shaped(1 / (1 + (fi / darken) ** 2), n=n_ir, freqs=fi) * np.exp(-6.9 * ti / seconds)
        ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))   # soft pre-delay
        ir /= np.sqrt(np.sum(ir ** 2))
        irf = np.zeros(N); irf[:n_ir] = ir
        y = np.fft.irfft(np.fft.rfft(stereo[c]) * np.fft.rfft(irf), n=N)
        out[c] = stereo[c] * (1 - wet) + y * wet
    return out

layers = {}

# Quiet stretches: everything except room tone sinks here (centre s, half width s)
QUIET = [(62, 18), (141, 14)]
quiet = np.ones(N)
for c, w in QUIET:
    quiet *= 1 - 0.85 * circ_window(c, w)

# ---------- 1. Room tone: ventilation hum ----------
vent = shaped(band(25, 260) / np.sqrt(1 + F / 40))                       # brown-ish air
vent += 0.6 * shaped(bumps([(per(47.0), 1.0), (per(94.0), 0.35)], 0.25))  # duct resonance
vent = norm(vent, 0) * slow_env(4, 0.85, 1.0)
layers["vent"] = np.stack([vent, np.roll(vent, int(0.013 * SR))]) * db(-31)

# ---------- 2. Fluorescent buzz (120 Hz family, softly clipped) ----------
buzz = np.zeros(N)
for k in range(1, 22):
    buzz += k ** -1.1 * np.sin(2 * np.pi * per(120 * k) * t + rng.uniform(0, 2 * np.pi))
buzz = np.tanh(2.2 * buzz / np.abs(buzz).max())
flick = np.ones(N)
for at in rng.uniform(0, LOOP, 7):                                       # brief dips, never on-beat
    jitter = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * per(rng.uniform(9, 17)) * t))
    flick -= 0.7 * circ_window(at, rng.uniform(0.25, 0.7)) * jitter
buzz = norm(buzz, 0) * np.clip(flick, 0.15, 1)
layers["buzz"] = np.stack([buzz * 0.9, buzz]) * db(-39)

# ---------- 3. Deep distant drones ----------
roots = [(per(36.7), 1.0), (per(55.1), 0.7), (per(73.9), 0.5), (per(98.3), 0.25), (per(146.2), 0.15)]
dr_l = shaped(bumps(roots, 0.45)); dr_r = shaped(bumps(roots, 0.45))
sub = np.sin(2 * np.pi * per(32.7) * t) + 0.8 * np.sin(2 * np.pi * per(34.6) * t)   # slow beating
swell = slow_env(3, 0.25, 1.0) * quiet
drone = np.stack([norm(dr_l, 0) + 0.5 * sub, norm(dr_r, 0) + 0.5 * sub]) * swell
layers["drone"] = drone * db(-25)

# ---------- 4. Cold hypnotic pad (static cluster, voices fade in and out) ----------
cluster = [207.7, 220.0, 311.1, 329.6, 466.2, 659.3]     # minor seconds + tritone, never resolves
pad = np.zeros((2, N))
for i, f in enumerate(cluster):
    voice = [shaped(bumps([(per(f), 1.0), (per(f * 2.001), 0.2)], 0.18)) for _ in range(2)]
    fade = (0.5 - 0.5 * np.cos(2 * np.pi * (1 + i % 2) * t / LOOP + rng.uniform(0, 2 * np.pi))) ** 3
    pad += np.stack([norm(v, 0) for v in voice]) * fade * (0.6 ** (i // 2))
layers["pad"] = pad * quiet * db(-37)

# ---------- 5. Faint wind outside (through glass) ----------
wind = []
gust = slow_env(14, 0.05, 1.0) ** 1.6
for c in range(2):
    w = shaped(band(180, 900, slope=1)) * np.roll(gust, int(c * 0.4 * SR))
    wind.append(norm(w, 0))
layers["wind"] = np.stack(wind) * db(-38)

# ---------- events ----------
ev = np.zeros((2, N))

def creak(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    rate = np.interp(tt, [0, dur * 0.4, dur], rng.uniform(14, 40, 3))       # stick-slip speed
    clicks = (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 10
    bend = 1 + 0.03 * np.sin(np.pi * tt / dur)
    y = np.zeros(n)
    for f in rng.uniform(1, 1.15) * np.array([340, 820, 1390, 2210, 3170]):
        y += np.sin(2 * np.pi * np.cumsum(f * bend) / SR) / (f / 340) ** 0.7
    env = np.sin(np.pi * tt / dur) ** 1.5
    return y * clicks * env

def hollow(dur):
    n = int(dur * SR); tt = np.arange(n) / SR; fe = np.fft.rfftfreq(n, 1 / SR)
    body = shaped(bumps([(58, 1), (87, 0.6), (131, 0.3), (203, 0.15)], 0.8, freqs=fe), n=n, freqs=fe)
    return body * (1 - np.exp(-tt / 0.08)) * np.exp(-tt / (dur * 0.35))

def radio(dur):
    n = int(dur * SR); tt = np.arange(n) / SR; fe = np.fft.rfftfreq(n, 1 / SR)
    static = shaped(band(450, 2800, freqs=fe), n=n, freqs=fe); static /= rms(static)
    whistle_f = np.interp(tt, [0, dur], rng.uniform(700, 1500, 2))
    whistle = 0.35 * np.sin(2 * np.pi * np.cumsum(whistle_f) / SR)
    garble = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, dur], rng.uniform(4, 11, 2))) / SR)
    y = np.tanh(1.8 * (static * garble + whistle))
    tune = np.clip(np.sin(np.pi * tt / dur) * 1.6, 0, 1) ** 2
    return y * tune

def outside_quiet(at, margin=4):
    return all(abs(((at - c + LOOP / 2) % LOOP) - LOOP / 2) > w + margin for c, w in QUIET)

def spots(k, min_gap=14):
    picks = []
    while len(picks) < k:
        a = rng.uniform(0, LOOP)
        if outside_quiet(a) and all(abs(((a - p + LOOP / 2) % LOOP) - LOOP / 2) > min_gap for p in picks):
            picks.append(a)
    return picks

for at in spots(5):
    place(ev, norm(creak(rng.uniform(1.2, 2.8)), 0) * db(-36), at, rng.uniform(0.15, 0.85))
for at in spots(3, 30):
    place(ev, norm(hollow(rng.uniform(5, 8)), 0) * db(-30), at, rng.uniform(0.35, 0.65))
for at in spots(2, 50):
    place(ev, norm(radio(rng.uniform(4, 7)), 0) * db(-43), at, rng.choice([0.1, 0.9]))

# ---------- mix ----------
spaced = layers["pad"] + ev + 0.4 * layers["drone"]
mix = layers["vent"] * (0.45 + 0.55 * quiet) + layers["buzz"] + 0.6 * layers["drone"] + layers["wind"] * quiet
mix = mix + reverb(spaced, 5.5, wet=0.75)
mix[:, :] = np.fft.irfft(np.fft.rfft(mix, axis=1) * (F > 22)[None, :], n=N, axis=1)   # sub-rumble cut
mix = np.tanh(mix / 0.9) * 0.9                                                       # gentle safety limit
mix *= db(-3) / np.abs(mix).max()

# ---------- report ----------
print("loop length s:", LOOP)
print("mix rms dBFS: %.1f   peak dBFS: %.1f" % (20 * np.log10(rms(mix)), 20 * np.log10(np.abs(mix).max())))
steps = np.abs(np.diff(mix, axis=1))
seam = np.abs(mix[:, 0] - mix[:, -1]).max()
print("seam jump %.5f | normal steps: median %.5f, 99.9%% %.5f, max %.5f"
      % (seam, np.median(steps), np.percentile(steps, 99.9), steps.max()))
for c, w in QUIET:
    seg = mix[:, int((c - w / 3) * SR):int((c + w / 3) * SR)]
    print("quiet stretch at %ds rms dBFS: %.1f" % (c, 20 * np.log10(rms(seg))))

# ---------- write ----------
pcm = (mix.T * 32767).astype(np.int16)
try:
    import soundfile as sf
    data = np.ascontiguousarray(mix.T, dtype=np.float32)
    with sf.SoundFile(os.path.join(OUT, "night_ambience_loop.ogg"), "w", SR, 2,
                      format="OGG", subtype="VORBIS") as f:
        for i in range(0, N, 16384):            # small blocks: big single writes crash libvorbis
            f.write(data[i:i + 16384])
    print("wrote night_ambience_loop.ogg")
except ImportError:
    with wave.open(os.path.join(OUT, "night_ambience_loop.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("soundfile missing, wrote night_ambience_loop.wav")
