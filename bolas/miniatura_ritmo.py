#!/usr/bin/env python3
"""Miniatura vertical (1080x1920) para "Predict the hit"."""
import math
import os
import sys

import aggdraw
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import TESTRON, cargar_fuente, fondo_testron, marca, texto_centrado  # noqa: E402

W, H = 1080, 1920
C, R = (540, 1150), 360
im = fondo_testron(W, H, C)
dr = aggdraw.Draw(im)
dr.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), aggdraw.Pen((90, 90, 130), 8))
# línea roja
dr.line((C[0], C[1] - R - 75, C[0], C[1] - R + 75), aggdraw.Pen(TESTRON["rojo"], 60, 80))
dr.line((C[0], C[1] - R - 75, C[0], C[1] - R + 75), aggdraw.Pen(TESTRON["rojo"], 16))
# bola que se desvanece llegando a la línea
for j in range(9, -1, -1):
    a = -math.pi / 2 - 0.12 - j * 0.11
    x, y = C[0] + R * math.cos(a), C[1] + R * math.sin(a)
    al = int(255 * (1 - j / 10) ** 2) if j > 0 else 70
    dr.ellipse((x - 44, y - 44, x + 44, y + 44), aggdraw.Brush(TESTRON["amarillo"], al))
dr.flush()
d = ImageDraw.Draw(im)
marca(d, W, 90)
texto_centrado(d, W, 210, "WHEN WILL IT", cargar_fuente(130), TESTRON["blanco"])
texto_centrado(d, W, 360, "HIT THE LINE?", cargar_fuente(130), TESTRON["amarillo"])
f = cargar_fuente(300)
bb = d.textbbox((0, 0), "?", font=f)
d.text((C[0] - (bb[2] - bb[0]) / 2 - bb[0], C[1] - (bb[3] - bb[1]) / 2 - bb[1]), "?", font=f, fill=(255, 255, 255))
f2 = cargar_fuente(72)
txt = "LIGHTS OUT"
bb = d.textbbox((0, 0), txt, font=f2)
w = bb[2] - bb[0]
d.rounded_rectangle(((W - w) / 2 - 40, 1600, (W + w) / 2 + 40, 1720), 24, fill=TESTRON["rojo"])
d.text(((W - w) / 2 - bb[0], 1660 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f2, fill=(255, 255, 255))
ruta = "out/miniatura_predict_the_hit.jpg"
im.save(ruta, quality=92)
print(ruta)
