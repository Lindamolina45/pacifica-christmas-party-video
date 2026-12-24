"""Shorten the song with one hidden join. Reads work/song.wav (48 kHz stereo), writes work/song90.wav."""
import wave
import numpy as np

SR, FIRST_BEAT, BEAT = 48000, .3, .375
SECONDS, SKIP = 90, 152              # beats to leave out
SEARCH = range(176, 216)             # where the join may happen, in beats
at = lambda j: FIRST_BEAT + BEAT * j

w = wave.open('work/song.wav')
assert w.getframerate() == SR and w.getnchannels() == 2
X = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float)
mid = X.mean(1)
low = mid[:len(mid) // 6 * 6].reshape(-1, 6).mean(1)      # 8 kHz is enough to compare beats

# describe every beat by its sound, then compare all beats with each other
B = []
for j in range(int((len(low) / 8000 - 1) / BEAT)):
    s = low[int(at(j) * 8000):][:3000]
    if len(s) < 3000:
        break
    S = np.log1p(np.array([np.abs(np.fft.rfft(s[i:i + 1000] * np.hanning(1000))) for i in range(0, 2001, 500)])[:, 8:250])
    B.append(((S - S.mean()) / (S.std() + 1e-9)).ravel())
B = np.array(B)
G = B @ B.T / B.shape[1]
match = lambda a, b: float(np.mean([G[a + d, b + d] for d in range(-6, 6)]))

def voice(j):
    """How loud the singing range is around a beat; a join is best hidden between words."""
    p = int(at(j) * SR)
    s = mid[p - 7200:p + 4800]
    S = np.abs(np.fft.rfft(s * np.hanning(len(s))))
    f = np.fft.rfftfreq(len(s), 1 / SR)
    return float(np.sqrt((S[(f > 500) & (f < 3500)] ** 2).mean()))

v = {a: voice(a) + voice(a + SKIP) for a in SEARCH}
m = np.median(list(v.values()))
a = max(SEARCH, key=lambda a: match(a, a + SKIP) - .35 * v[a] / m)

# line the drums up exactly
q = mid[int((at(a) - .4) * SR):int((at(a) + .4) * SR)][::6]
best = (-2, 0)
for d in range(-1440, 1441, 12):
    k = int((at(a + SKIP) - .4) * SR) + d
    best = max(best, (np.corrcoef(q, mid[k:k + len(q) * 6][::6])[0, 1], d))
shift = best[1] if best[0] > .3 else 0

n, pre = int(.03 * SR), int(.02 * SR)
g = np.sin(np.linspace(0, np.pi / 2, 2 * n)[:, None]) ** 2
head = X[:int(at(a) * SR) - pre + n]
s2 = int(at(a + SKIP) * SR) + shift - pre - n
o = np.vstack([head[:-2 * n], head[-2 * n:] * (1 - g) + X[s2:s2 + 2 * n] * g, X[s2 + 2 * n:]])[:SECONDS * SR] * .97
f = 4 * SR
o[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 1.3)[:, None]
w = wave.open('work/song90.wav', 'wb')
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(o.clip(-32768, 32767).astype(np.int16).tobytes())
w.close()
print(f'join at {at(a):.1f} s, similarity {match(a, a + SKIP):.2f}')
