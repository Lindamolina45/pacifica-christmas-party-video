# Pacifica Christmas Party 2026 Video

A 90-second company party video (1920x1080, 23.976 fps) and its thumbnail, made by chatting with Claude in Claude Code. Claude wrote Python scripts that choose the moments, cut on the beat and shorten the song, and FFmpeg turned the result into a video.

## Source material

- One edited party video, 2 minutes 31 seconds long, at 160 beats per minute
- One Christmas song
- Six party photos and the company logo, for the thumbnail

These files are **not included**, because they show employees and their families, or are licensed.

## How it was made

1. Claude found every cut in the longer video and looked at each shot (`scripts/scan.py`).
2. It picked 48 moments and gave each one a length in beats, so the cuts land on the music (`scripts/cut.py`).
3. It copied those exact frames into the new video (`scripts/render.py`).
4. It compared every beat of the song with every other beat, and joined two places in the chorus that sound almost the same (`scripts/song.py`).
5. It compared the finished video with the original frame by frame. This found one stray frame and some doubled frames, which were fixed.
6. It made a collage thumbnail, checked against the title and play bar that Vimeo puts on top (`scripts/collage.py`).

The requests are in [PROMPTS.md](PROMPTS.md).

## Files

| File | What it does |
|---|---|
| `scripts/scan.py` | Finds the cuts and makes contact sheets |
| `scripts/cut.py` | Holds the chosen moments and turns them into exact frames |
| `scripts/render.py` | Renders the chosen shots |
| `scripts/song.py` | Shortens the song to 90 seconds with one hidden join |
| `scripts/collage.py` | Makes the thumbnail |

No custom skills were used.

## Run it with your own files

You need Windows (for the Georgia and Segoe UI fonts), Python and FFmpeg. Create an `assets` folder with `party.mp4` (1920x1080, 23.976 fps), `music.mp3`, `logo-white.png` (transparent background) and `collage/1.jpg` to `collage/6.jpg`. Create an empty `work` folder too.

The moments in `cut.py`, the tempo and join settings in `song.py`, and the crops in `collage.py` belong to this video, so change them for yours.

```
pip install -r requirements.txt
ffmpeg -i assets/music.mp3 -ar 48000 -ac 2 work/song.wav
python scripts/scan.py
python scripts/cut.py
python scripts/song.py
python scripts/render.py work/part0.mp4 0 13
python scripts/render.py work/part1.mp4 13 30
python scripts/render.py work/part2.mp4 30 48
(echo file 'part0.mp4'& echo file 'part1.mp4'& echo file 'part2.mp4') > work/list.txt
ffmpeg -f concat -i work/list.txt -i work/song90.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart work/party90.mp4
python scripts/collage.py
```

The `list.txt` line is for Command Prompt. You can also type those three lines into a text file yourself.
