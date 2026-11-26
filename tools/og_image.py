"""Builds portafolio/og-image.png (1200x630): the link preview for WhatsApp/LinkedIn."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 630
OUT = Path(__file__).resolve().parent.parent / 'public' / 'og-image.png'
FONTS = Path('C:/Windows/Fonts')
BG, ACCENT, ACCENT2, TEXT, MUTED = (11, 18, 32), (56, 189, 248), (167, 139, 250), (230, 237, 247), (148, 163, 184)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


img = Image.new('RGB', (W, H), BG)

# Aurora blobs
glow = Image.new('RGB', (W, H), (0, 0, 0))
g = ImageDraw.Draw(glow)
g.ellipse((-250, -300, 550, 400), fill=ACCENT)
g.ellipse((750, 300, 1450, 900), fill=ACCENT2)
glow = glow.filter(ImageFilter.GaussianBlur(140))
img = Image.blend(img, glow, 0.35)

d = ImageDraw.Draw(img, 'RGBA')

# Grid
for x in range(0, W, 56):
    d.line((x, 0, x, H), fill=(230, 237, 247, 12))
for y in range(0, H, 56):
    d.line((0, y, W, y), fill=(230, 237, 247, 12))

# Node network
random.seed(4)
nodes = [(random.randint(0, W), random.randint(0, H)) for _ in range(46)]
for i, a in enumerate(nodes):
    for b in nodes[i + 1:]:
        dist = math.dist(a, b)
        if dist < 170:
            d.line((*a, *b), fill=(*ACCENT, int(70 * (1 - dist / 170))), width=1)
for x, y in nodes:
    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(*ACCENT, 170))

# Watermark </EV>: outline only, on its own transparent layer
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(layer).text((700, 300), '</EV>', font=font('consolab.ttf', 300),
                           fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=(*ACCENT, 60))
img = Image.alpha_composite(img.convert('RGBA'), layer.rotate(8, resample=Image.BICUBIC, center=(950, 450)))
d = ImageDraw.Draw(img, 'RGBA')

# Text block
x0 = 72
d.text((x0, 92), 'SENIOR BACKEND ENGINEER  ·  DISPONIBLE · REMOTO', font=font('segoeuib.ttf', 24), fill=ACCENT)
d.text((x0, 140), 'Edgar David', font=font('segoeuib.ttf', 86), fill=TEXT)
d.text((x0, 238), 'Velasco Pinzón', font=font('segoeuib.ttf', 86), fill=TEXT)
d.text((x0, 356), 'Java · Spring Boot · Microservicios · AWS / Azure', font=font('segoeui.ttf', 34), fill=MUTED)

# Terminal-style pill
pill = font('consola.ttf', 28)
label = '> 12+ años de experiencia · tour con voz · terminal'
tw = d.textlength(label, font=pill)
d.rounded_rectangle((x0, 432, x0 + tw + 48, 492), radius=14, fill=(19, 29, 51, 230), outline=(34, 48, 77, 255), width=2)
d.text((x0 + 24, 446), label, font=pill, fill=(74, 222, 128))

d.text((x0, 540), 'cv.edgarvelasco.workers.dev', font=font('seguisb.ttf', 30), fill=TEXT)

img.convert('RGB').save(OUT, optimize=True)
print(OUT, OUT.stat().st_size)
