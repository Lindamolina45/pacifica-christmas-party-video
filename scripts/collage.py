"""Make the 1920x1080 collage thumbnail from six photos (assets/collage/1.jpg to 6.jpg) and a white logo."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np

W, H, GAP, FONTS = 1920, 1080, 10, 'C:/Windows/Fonts/'
SIDE, MID, TALL, SHORT = 590, 720, 535, 325
GOLD = (240, 200, 120)
x2, x3, y2 = SIDE + GAP, SIDE + MID + 2 * GAP, TALL + GAP
page = Image.new('RGB', (W, H), 'white')

def cell(name, x, y, w, h, cx, cy, cw):
    """Centre and width of the crop are shares of the photo."""
    a = ImageOps.exif_transpose(Image.open(f'assets/collage/{name}.jpg')).convert('RGB')
    A, B = a.size
    q, r = cw * A, cw * A * h / w
    if r > B:
        q, r = B * w / h, B
    l, t = min(max(cx * A - q / 2, 0), A - q), min(max(cy * B - r / 2, 0), B - r)
    page.paste(a.resize((w, h), Image.LANCZOS if q < w else Image.BICUBIC, box=(l, t, l + q, t + r)), (x, y))

cell(1, 0, 0, SIDE, TALL, .30, .50, .95)
cell(2, 0, y2, SIDE, H - y2, .40, .50, .74)
cell(3, x2, 0, MID, SHORT, .50, .33, 1)
cell(4, x2, H - SHORT, MID, SHORT, .50, .50, 1)
cell(5, x3, 0, SIDE, TALL, .52, .42, .82)
cell(6, x3, y2, SIDE, H - y2, .50, .40, .78)

p = H - 2 * SHORT - 2 * GAP
yy, xx = np.mgrid[0:p, 0:MID]
d = np.clip(np.hypot((xx - MID / 2) / MID, (yy - p / 2) / p) / .75, 0, 1)[..., None]
panel = Image.fromarray((np.array([22, 62, 132]) * (1 - d) + np.array([7, 24, 66]) * d).astype(np.uint8))
draw = ImageDraw.Draw(panel)
draw.rectangle((14, 14, MID - 15, p - 15), outline=GOLD, width=3)
logo = Image.open('assets/logo-white.png').convert('RGBA')
logo = logo.crop(logo.getbbox())
logo.thumbnail((205, 205), Image.LANCZOS)
panel.paste(logo, (42, (p - logo.height) // 2), logo)
size, X = 40, 472
while ImageFont.truetype(FONTS + 'georgiaz.ttf', size + 1).getlength('Christmas') < 408:
    size += 1
big = ImageFont.truetype(FONTS + 'georgiaz.ttf', size)
draw.text((X, p * .30), 'Christmas', font=big, fill='white', anchor='mm')
draw.text((X, p * .30 + size * 1.08), 'Party', font=big, fill='white', anchor='mm')
small, y = ImageFont.truetype(FONTS + 'seguisb.ttf', 58), p * .80
w = sum(small.getlength(c) + 16 for c in '2026') - 16
x = X - w / 2
for a, b in ((X - 200, x - 22), (X + w / 2 + 22, X + 200)):
    draw.line((a, y, b, y), fill=GOLD, width=3)
for c in '2026':
    draw.text((x, y), c, font=small, fill=GOLD, anchor='lm')
    x += small.getlength(c) + 16
page.paste(panel, (x2, SHORT + GAP))
page.save('work/collage.jpg', quality=93, subsampling=0)
print('saved work/collage.jpg')
