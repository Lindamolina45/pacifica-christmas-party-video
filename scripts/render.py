"""Render shots a to b of the plan:  python scripts/render.py work/part0.mp4 0 13"""
import json
import subprocess as sp
import sys

out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
FPS, SIZE = 24000 / 1001, 1920 * 1080 * 3 // 2
TITLE = 78                           # the title shot has 78 clean frames; its last one is held
enc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1920x1080',
                '-r', '24000/1001', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-threads', '4',
                '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                out], stdin=sp.PIPE)
total = 0
for s, k in json.load(open('work/plan.json'))[a:b]:
    # seek to half a frame early, and use passthrough so that no frame is doubled
    d = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (s - .5) / FPS):.5f}', '-i', 'assets/party.mp4',
                '-frames:v', str(k), '-fps_mode', 'passthrough', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'],
               stdout=sp.PIPE).stdout
    if s == 0 and k > TITLE:
        d = d[:TITLE * SIZE] + d[(TITLE - 1) * SIZE:TITLE * SIZE] * (k - TITLE)
    assert len(d) == k * SIZE, (s, k)
    enc.stdin.write(d)
    total += k
enc.stdin.close()
print(out, total, 'frames, exit', enc.wait())
