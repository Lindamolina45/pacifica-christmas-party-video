"""Find every cut in the finished video. Writes work/cuts.json and contact sheets to look at."""
import json
import cv2
import numpy as np

cap = cv2.VideoCapture('assets/party.mp4')
fps = 24000 / 1001
prev, change, thumbs = None, [], []
while True:
    ok, f = cap.read()
    if not ok:
        break
    s = cv2.resize(f, (256, 144), interpolation=cv2.INTER_AREA)
    g = cv2.resize(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), (64, 36), interpolation=cv2.INTER_AREA).astype(int)
    thumbs.append(s)
    change.append(0 if prev is None else float(abs(g - prev).mean()))
    prev = g

# a cut is one frame that changes far more than its neighbours
cuts = [0]
for i in range(2, len(change) - 1):
    if change[i] > 14 and change[i] > 2.2 * max(change[i - 1], change[i + 1], 1) and i - cuts[-1] >= 4:
        cuts.append(i)
json.dump({'frames': len(change), 'cuts': cuts}, open('work/cuts.json', 'w'))

rows = []
for k, (a, b) in enumerate(zip(cuts, cuts[1:] + [len(change)])):
    m = np.hstack([thumbs[a + int((b - a - 1) * q)] for q in (.1, .5, .9)])
    cv2.putText(m, f'{k}  {a / fps:.1f}s  ({(b - a) / fps:.1f}s)', (4, 18), 0, .55, (0, 255, 255), 2)
    rows.append(m)
for j in range(0, len(rows), 14):
    cv2.imwrite(f'work/shots{j // 14}.jpg', np.vstack(rows[j:j + 14]))
print(len(change), 'frames,', len(cuts), 'shots')
