"""Builds timeline.json (scene starts, captions, mouth envelope) and the full
audio mix (voice + synthesized music + sound effects) for the explainer."""
import json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
FPS = 25
scenes = json.load(open(os.path.join(HERE, 'scenes.json'), encoding='utf-8'))


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1',
                          '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def chunks(text):
    parts = re.split(r'(?<=[,।!?…—])\s+', text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and len(p) < 10:
            out[-1] += ' ' + p
        else:
            out.append(p)
    # merge very short leftovers and split overly long ones
    res = []
    for p in out:
        if len(p) > 62:
            w = p.split(' ')
            h = len(w) // 2
            res += [' '.join(w[:h]), ' '.join(w[h:])]
        else:
            res.append(p)
    return res


T = 0.0
timeline = []
total = sum(s['D'] for s in scenes)
voice = np.zeros(int((total + 2) * SR), dtype=np.float32)
voiced = np.zeros_like(voice)
for s in scenes:
    f = os.path.join(HERE, 'vo', s['file'])
    has = os.path.exists(f)
    if has:
        a = decode(f)
        dur = len(a) / SR
    else:
        a = None
        dur = s['est']
    start = T + s['vo']
    env = []
    if has:
        i0 = int(start * SR)
        voice[i0:i0 + len(a)] += a
        voiced[i0:i0 + len(a)] = 1
        hop = SR // FPS
        for k in range(0, len(a), hop):
            env.append(float(np.sqrt(np.mean(a[k:k + hop] ** 2) + 1e-12)))
        m = max(env) or 1
        env = [round(min(1, (e / m) * 1.6), 3) for e in env]
    cs = chunks(s['text'])
    L = sum(len(c) for c in cs)
    t = 0.0
    caps = []
    for c in cs:
        d = dur * len(c) / L
        caps.append({'t0': round(start + t, 2), 't1': round(start + t + d, 2), 'text': c})
        t += d
    timeline.append({'id': s['id'], 'start': T, 'D': s['D'], 'vo': start, 'dur': dur,
                     'voice': has, 'env': env, 'caps': caps})
    T += s['D']

json.dump({'total': total, 'fps': FPS, 'scenes': timeline},
          open(os.path.join(HERE, 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ---------------- music ----------------
rng = np.random.default_rng(7)
N = len(voice)
music = np.zeros(N, dtype=np.float32)
bpm = 112
beat = 60 / bpm
t_all = np.arange(N) / SR


def tone(freq, dur, amp, decay, harm=(1, 0.5, 0.25)):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    w = sum(h * np.sin(2 * np.pi * freq * (i + 1) * tt) for i, h in enumerate(harm))
    return (amp * w * np.exp(-tt * decay)).astype(np.float32)


def put(buf, at, sig):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]  # C G Am F
kick = tone(55, 0.35, 0.9, 14, (1,))
kick *= np.linspace(1.4, 0.6, len(kick)).astype(np.float32)
hat_n = int(0.05 * SR)
hat = (rng.standard_normal(hat_n) * np.exp(-np.arange(hat_n) / SR * 90)).astype(np.float32) * 0.12
hat = np.diff(np.concatenate([[0], hat])).astype(np.float32) * 3
dhol_lo = tone(98, 0.3, 0.45, 18, (1, 0.3))
dhol_hi = tone(330, 0.12, 0.18, 40, (1, 0.4))

bar = 4 * beat
nbars = int(total / bar) + 1
for b in range(nbars):
    t0 = b * bar
    root, ch = prog[b % 4]
    for k in range(4):
        put(music, t0 + k * beat, kick * 0.55)
        put(music, t0 + k * beat + beat / 2, hat)
    for off in (0, 1.5, 2, 3.5):
        put(music, t0 + off * beat, dhol_lo)
    for off in (0.75, 2.75, 3.25):
        put(music, t0 + off * beat, dhol_hi)
    put(music, t0, tone(note(root), bar * 0.9, 0.22, 1.2, (1, 0.35)))
    put(music, t0 + 2 * beat, tone(note(root), bar * 0.45, 0.16, 2.5, (1, 0.35)))
    arp = ch + [ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[2]]
    for k in range(8):
        put(music, t0 + k * beat / 2, tone(note(arp[k]), 0.4, 0.07, 9, (1, 0.6, 0.2, 0.1)))
    # pad
    n = int(bar * SR)
    tt = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * note(m) * tt) for m in ch) * 0.025
    pad *= np.minimum(1, np.minimum(tt / 0.4, (bar - tt) / 0.4)).clip(0, 1)
    put(music, t0, pad.astype(np.float32))

# ---------------- sound effects ----------------
sfx = np.zeros(N, dtype=np.float32)


def whoosh(d=0.6, amp=0.35):
    n = int(d * SR)
    x = rng.standard_normal(n).astype(np.float32)
    # simple moving-average band shaping that sweeps
    out = np.zeros(n, dtype=np.float32)
    k = np.linspace(40, 4, n).astype(int)
    cs = np.cumsum(np.concatenate([[0], x]))
    for i in range(n):
        a = max(0, i - k[i])
        out[i] = (cs[i + 1] - cs[a]) / (i + 1 - a)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return (out * env * amp * 4).astype(np.float32)


def pop(f=880, amp=0.35):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    fr = f * (1 + 1.5 * np.exp(-tt * 40))
    return (amp * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 30)).astype(np.float32)


def ding(amp=0.3):
    return tone(1318, 1.2, amp, 3.5, (1, 0.4, 0.2)) + tone(1976, 1.2, amp * 0.5, 4, (1,))


def boom(amp=0.8):
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    fr = 120 * np.exp(-tt * 4) + 35
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 4.5)
    s += rng.standard_normal(n) * np.exp(-tt * 25) * 0.3
    return (amp * s).astype(np.float32)


def tick(amp=0.25):
    return tone(2200, 0.03, amp, 120, (1,))


W = whoosh()
EV = {  # local scene times
    'intro': [(0.0, 'boom'), (0.6, 'whoosh'), (1.2, 'pop'), (1.4, 'pop'), (1.6, 'pop'), (2.4, 'whoosh'), (12.0, 'pop'), (12.3, 'pop'), (12.6, 'pop')],
    'problem': [(0.1, 'whoosh')] + [(0.5 + 0.5 * i, 'tick') for i in range(22)] + [(13.4, 'boom')],
    'solution': [(0.1, 'whoosh'), (1.0, 'boom'), (5.3, 'pop'), (6.9, 'pop'), (8.6, 'pop'), (10.2, 'whoosh')],
    'play': [(0.1, 'whoosh'), (4.0, 'pop'), (4.3, 'ding'), (8.6, 'whoosh')],
    'home': [(0.1, 'whoosh'), (3, 'pop'), (6, 'pop'), (9, 'pop'), (12, 'pop'), (15, 'pop')],
    'rates': [(0.1, 'whoosh'), (10.3, 'pop'), (10.6, 'whoosh'), (11.4, 'ding'), (14.2, 'pop')],
    'voice': [(0.1, 'whoosh'), (3.5, 'pop'), (8.5, 'pop'), (9.3, 'pop'), (10.1, 'pop'), (12.5, 'ding')],
    'basket': [(0.1, 'whoosh'), (8.5, 'whoosh'), (14.5, 'pop'), (14.8, 'ding')],
    'login': [(0.1, 'whoosh')] + [(1.6 + 0.15 * i, 'tick') for i in range(10)] + [(5.0, 'whoosh'), (6.4, 'pop'), (11.5, 'pop'), (12.1, 'pop'), (12.7, 'pop')],
    'booked': [(0.1, 'whoosh'), (1.2, 'boom'), (1.3, 'ding'), (4.6, 'pop'), (4.9, 'pop'), (5.2, 'pop'), (5.5, 'pop'), (11.0, 'ding')],
    'track': [(0.1, 'whoosh'), (9.0, 'ding')],
    'door': [(0.1, 'whoosh'), (2.0, 'pop'), (6.0, 'pop'), (6.6, 'pop'), (7.2, 'pop'), (10.5, 'pop'), (11.0, 'pop'), (13.0, 'ding'), (15.5, 'pop'), (15.8, 'pop'), (16.1, 'pop'), (16.4, 'pop'), (16.7, 'pop')],
    'gali': [(0.1, 'whoosh'), (3.0, 'pop'), (4.0, 'pop'), (5.0, 'pop'), (7.5, 'boom'), (7.6, 'ding'), (11.5, 'whoosh')],
    'outro': [(0.0, 'boom'), (0.6, 'whoosh'), (8.0, 'ding'), (16.0, 'boom')],
}
lib = {'whoosh': W, 'pop': pop(), 'ding': ding(), 'boom': boom(), 'tick': tick()}
for sc in timeline:
    for (lt, name) in EV.get(sc['id'], []):
        put(sfx, sc['start'] + lt, lib[name])

# ducking envelope for music under the voice
from numpy.lib.stride_tricks import sliding_window_view  # noqa: E402
k = int(0.25 * SR)
duck = np.convolve(voiced, np.ones(k) / k, mode='same')
gain = 0.55 - 0.33 * duck  # louder music when no voice
fade = np.minimum(1, np.minimum(t_all / 1.0, (total - t_all) / 3.0)).clip(0, 1)
mix = voice * 1.0 + music * gain * fade + sfx * 0.6
mix = mix[: int(total * SR)]
peak = np.max(np.abs(mix))
mix = mix / max(peak, 1e-6) * 0.92
pcm = (mix * 32767).astype(np.int16).tobytes()
out = os.path.join(HERE, 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-',
                out], input=pcm, check=True)
print('total', total, 'voiced scenes', sum(1 for s in timeline if s['voice']), 'of', len(timeline))
vm = voiced[:len(mix)] > 0
def db(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
print('voice', db(voice[:len(mix)][vm]), 'music under voice', db((music*gain*fade)[:len(mix)][vm]), 'music alone', db((music*gain*fade)[:len(mix)][~vm]))
