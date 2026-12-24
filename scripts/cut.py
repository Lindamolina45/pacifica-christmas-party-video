"""Turn the chosen moments into an exact frame list (work/plan.json).

Each entry is "second in the source : length in beats". A * means the clip may
contain cuts of its own (the photo slideshows).
"""
import json

FPS = 24000 / 1001
FIRST_BEAT, BEAT = .3, .375          # 160 beats per minute
TOTAL = 2158                         # 90 seconds
MOMENTS = '''
0:8 4.65:4 6.23:14* 12.3:3 13.62:4 15.27:3 18.2:3 19.56:14* 26.4:4 28.9:4 37.82:2 38.82:11*
45.2:4 47.95:4 50.9:4 52.59:18* 60.45:3 61.9:3 64.95:3 69.11:19* 78.25:3 79.7:3 81.53:1 82.0:1
82.66:3 84.35:3 90.16:2 118.93:3 105.25:3 99.55:3 91.9:2 94.75:3 103.45:3 109.45:3 112.95:3
114.24:4 115.8:3 120.12:6* 122.9:6* 129.0:2 132.33:3 133.85:3 136.6:3 138.0:4 101.02:2
106.6:3 130.3:3'''.split()

frame = lambda beat: round((FIRST_BEAT + BEAT * beat) * FPS) if beat else 0
src = json.load(open('work/cuts.json'))
plan, beat = [], 0
for m in MOMENTS:
    t, n = m.split(':')
    n, inner = int(n.strip('*')), n.endswith('*')
    a, k = round(float(t) * FPS), frame(beat + n) - frame(beat)
    if a and not inner and any(a < c < a + k for c in src['cuts']):
        print('warning: there is a cut inside', m)
    plan.append((a, k))
    beat += n
k = TOTAL - frame(beat)              # the ending runs to the last frame of the source
plan.append((src['frames'] - k, k))
json.dump(plan, open('work/plan.json', 'w'))
print(len(plan), 'shots,', sum(k for _, k in plan), 'frames')
