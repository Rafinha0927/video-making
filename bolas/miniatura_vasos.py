#!/usr/bin/env python3
"""Miniatura vertical (1080x1920) para "Follow the ball"."""
import os
import sys

import aggdraw
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import TESTRON, cargar_fuente, fondo_testron, marca, texto_centrado  # noqa: E402

W, H = 1080, 1920
PISO = 1330
im = fondo_testron(W, H, (540, 1150))
# brillo rojo detrás de los vasos
glow = Image.new("RGB", (W, H))
ImageDraw.Draw(glow).ellipse((140, 850, 940, 1450), fill=(120, 10, 40))
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120)), 0.45)

dr = aggdraw.Draw(im)


def vaso(x, y, h=360, ab=280, ar=175):
    borde = aggdraw.Pen((40, 0, 15), 5)
    dr.polygon((x - ab / 2, y, x + ab / 2, y, x + ar / 2, y - h, x - ar / 2, y - h), aggdraw.Brush((205, 30, 70)), borde)
    dr.polygon((x + ab / 2 - 60, y, x + ab / 2, y, x + ar / 2, y - h, x + ar / 2 - 35, y - h), aggdraw.Brush((140, 15, 45)))
    dr.polygon((x - ab / 2 + 30, y - 12, x - ab / 2 + 65, y - 12, x - ar / 2 + 45, y - h + 18, x - ar / 2 + 22, y - h + 18),
               aggdraw.Brush((255, 110, 140), 160))
    dr.ellipse((x - ar / 2, y - h - 20, x + ar / 2, y - h + 20), aggdraw.Brush((230, 60, 95)), borde)
    dr.rectangle((x - ab / 2 - 7, y - 30, x + ab / 2 + 7, y), aggdraw.Brush((170, 20, 55)), borde)


# vaso del centro levantado, la pelota asomando
r = 62
dr.ellipse((540 - r, PISO - 2 * r, 540 + r, PISO), aggdraw.Brush(TESTRON["amarillo"]))
dr.ellipse((540 - r * 0.55, PISO - 1.7 * r, 540 - r * 0.1, PISO - 1.25 * r), aggdraw.Brush((255, 250, 220), 170))
vaso(230, PISO)
vaso(850, PISO)
vaso(540, PISO - 190)
dr.flush()

d = ImageDraw.Draw(im)
marca(d, W, 90)
texto_centrado(d, W, 200, "ONLY 1%", cargar_fuente(210), TESTRON["amarillo"])
texto_centrado(d, W, 430, "CAN FOLLOW", cargar_fuente(130), TESTRON["blanco"])
texto_centrado(d, W, 570, "THE BALL", cargar_fuente(130), TESTRON["blanco"])
# etiqueta LEVEL 3 · ROBOT
f = cargar_fuente(72)
txt = "LEVEL 3 · ROBOT"
bb = d.textbbox((0, 0), txt, font=f)
w = bb[2] - bb[0]
d.rounded_rectangle(((W - w) / 2 - 40, 1440, (W + w) / 2 + 40, 1560), 24, fill=TESTRON["rojo"])
d.text(((W - w) / 2 - bb[0], 1500 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=(255, 255, 255))
for k, x in enumerate((230, 540, 850)):
    fn = cargar_fuente(90)
    s = "?"
    b = d.textbbox((0, 0), s, font=fn)
    d.text((x - (b[2] - b[0]) / 2 - b[0], 1620), s, font=fn, fill=TESTRON["amarillo"], stroke_width=4, stroke_fill=(0, 0, 0))
ruta = "out/miniatura_follow_the_ball.jpg"
im.save(ruta, quality=92)
print(ruta)
