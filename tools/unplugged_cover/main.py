"""Talk cover (1200x630) for an Open Source Unplugged Live session, built from
the announcement's 16:9 PNG layers (01 Background ... 13 Percona Community logo).

Usage: python tools/unplugged_cover/main.py <layers_dir> <output.png>
Example output: assets/talks/2027/2027-01-14-recap-and-roadmap-postgresql-and-cloud-native.png
Needs Pillow (same requirements as tools/talks_images).
"""
import sys, os
from PIL import Image
L, out = sys.argv[1], sys.argv[2]
def lay(n):
    import glob
    return Image.open(glob.glob(os.path.join(L, n + ' *.png'))[0]).convert('RGBA')
W, H = 1920, 1008
c = Image.new('RGBA', (1920, 1080))
for n in ('01', '02'): c.alpha_composite(lay(n))
def paste(n, scale, x, y):
    im = lay(n); bb = im.getbbox(); im = im.crop(bb)
    if scale != 1: im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    c.alpha_composite(im, (x, y)); return im.size
# right: date panel shortened (drop QR area), date, speakers, goat
p = lay('05').crop((1060, 325, 1760, 1007))
from PIL import ImageDraw, ImageChops
panel = p.crop((0, 0, 700, 530))
m = Image.new('L', panel.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, -60, 699, 529), radius=28, fill=255)
panel.putalpha(ImageChops.multiply(panel.getchannel('A'), m))
PY = 270
c.alpha_composite(panel, (1060, PY))
for n in ('06', '07', '12'):
    im = lay(n); bb = im.getbbox(); c.alpha_composite(im.crop(bb), (bb[0], bb[1] - 325 + PY))
paste('13', 1, 1352, 55)
# left: event name (title layer, small) above the talk title (subtitle layer, big), then intro
Y0 = 300
w, h = paste('09', 0.62, 130, Y0)
w2, h2 = paste('10', 1.3, 130, Y0 + h + 36)
paste('11', 1.0, 130, Y0 + h + 36 + h2 + 48)
c = c.crop((0, 36, W, 36 + H)).convert('RGB').resize((1200, 630), Image.LANCZOS)
c.save(out, optimize=True)
