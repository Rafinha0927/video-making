#!/usr/bin/env python3
"""Testron: "Only 1% can see it". Una bola de tono distinto en una cuadrícula, 5 niveles.

    python bolas/ojo.py
    python bolas/ojo.py --cuadro 4
    python bolas/ojo.py --semilla 8
"""
import colorsys
import math
import os
import random
import sys

import aggdraw
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (TESTRON, Pista, acierto, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, silbido, suave, texto_centrado, tic)

W, H = 1080, 1920
# (cuadrícula, diferencia de luminosidad, segundos para buscar)
NIVELES = [(4, 0.16, 4), (5, 0.10, 4), (6, 0.065, 4), (7, 0.04, 4), (8, 0.025, 4)]
NOMBRES = ["EASY", "NORMAL", "HARD", "EXPERT", "TESTRON"]
T_INTRO, T_REVELAR, T_FINAL = 1.0, 1.4, 2.8
CORTO = "--corto" in sys.argv   # versión de ~20 s: 3 niveles, sin pausas largas
if CORTO:
    NIVELES = [(4, 0.13, 4), (6, 0.06, 4), (8, 0.03, 4)]
    NOMBRES = ["EASY", "HARD", "TESTRON"]
    T_INTRO, T_REVELAR, T_FINAL = 0.5, 1.2, 2.0
AREA = (110, 560, 970, 1420)

semilla = 4
if "--semilla" in sys.argv:
    semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
rng = random.Random(semilla)

fases = []
t = 0.0
for i, (n, dif, seg) in enumerate(NIVELES):
    h = rng.random()
    s, v = rng.uniform(0.6, 0.85), rng.uniform(0.75, 0.95)
    base = colorsys.hsv_to_rgb(h, s, v)
    otro = colorsys.hsv_to_rgb(h, s, max(0, v - dif) if rng.random() < 0.5 else min(1, v + dif))
    k = rng.randrange(n * n)
    datos = dict(n=n, base=tuple(int(c * 255) for c in base), otro=tuple(int(c * 255) for c in otro), k=k, nivel=i)
    fases.append((t, t + T_INTRO, "intro", datos)); t += T_INTRO
    fases.append((t, t + seg, "buscar", datos)); t += seg
    fases.append((t, t + T_REVELAR, "revelar", datos)); t += T_REVELAR
fases.append((t, t + T_FINAL, "final", None)); t += T_FINAL
T = t

fondo = fondo_testron(W, H)
d0 = ImageDraw.Draw(fondo)
marca(d0, W)
texto_centrado(d0, W, 150, "Only 1% can see it", cargar_fuente(100), TESTRON["blanco"])
f_nivel, f_reloj = cargar_fuente(60), cargar_fuente(130)
f_grande, f_media = cargar_fuente(120), cargar_fuente(62)


def centros(n):
    x0, y0, x1, y1 = AREA
    paso = (x1 - x0) / n
    return [(x0 + paso * (i % n + 0.5), y0 + paso * (i // n + 0.5)) for i in range(n * n)], paso


def rejilla(im, datos, aparecer=1.0):
    dr = aggdraw.Draw(im)
    cs, paso = centros(datos["n"])
    r = paso * 0.42 * aparecer
    b1, b2 = aggdraw.Brush(datos["base"]), aggdraw.Brush(datos["otro"])
    for i, (x, y) in enumerate(cs):
        dr.ellipse((x - r, y - r, x + r, y + r), b2 if i == datos["k"] else b1)
    dr.flush()
    return cs, paso


def dibujar(t):
    im = fondo.copy()
    fase = next((f for f in fases if f[0] <= t < f[1]), fases[-1])
    ini, fin, tipo, datos = fase
    u = (t - ini) / (fin - ini)
    d = ImageDraw.Draw(im)
    if datos:
        i = datos["nivel"]
        col = TESTRON["rojo"] if i == len(NIVELES) - 1 else TESTRON["amarillo"]
        texto_centrado(d, W, 290, f"LEVEL {i + 1}/{len(NIVELES)} · {NOMBRES[i]}", f_nivel, col)
    if tipo == "intro":
        rejilla(im, datos, suave(u * 1.4))
        return im
    if tipo == "buscar":
        rejilla(im, datos)
        quedan = (fin - t)
        col = TESTRON["rojo"] if quedan < 1.5 else TESTRON["blanco"]
        texto_centrado(d, W, 1480, f"{quedan:0.1f}", f_reloj, col)
        # barra de tiempo
        d.rounded_rectangle((190, 1660, 890, 1684), 12, fill=(38, 38, 56))
        d.rounded_rectangle((190, 1660, 190 + max(24, 700 * (1 - u)), 1684), 12, fill=col)
        return im
    if tipo == "revelar":
        cs, paso = rejilla(im, datos)
        x, y = cs[datos["k"]]
        r = paso * 0.55 + 14 * math.sin(min(1, u * 3) * math.pi)
        d.ellipse((x - r, y - r, x + r, y + r), outline=TESTRON["blanco"], width=8)
        d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), outline=TESTRON["rojo"], width=5)
        texto_centrado(d, W, 1490, "Did you find it?", f_media, TESTRON["amarillo"])
        return im
    u = (t - fases[-1][0]) / T_FINAL
    return cartel(im, [("How many did", f_media, TESTRON["blanco"]), ("you find?", f_media, TESTRON["blanco"]),
                       (f"Comment your score /{len(NIVELES)}", f_media, TESTRON["amarillo"])], min(1, u * 5), 990, 240)


pista = Pista(T)
for ini, fin, tipo, datos in fases:
    if tipo == "intro":
        pista.poner(silbido(pista.sr, 0.45, 300, 1600, datos["nivel"]), ini, 0.5, 0.3)
    elif tipo == "buscar":
        for s in range(int(fin - ini)):
            tic(pista, ini + s, fuerte=(fin - ini - s) <= 2)
        pista.poner(pista.nota(45, 0.3, 0.1, 0.8), fin - 0.05, 0.5, 0.3)
    elif tipo == "revelar":
        acierto(pista, ini + 0.05)

ejecutar("out/testron_2_only_1_percent" + ("_corto" if CORTO else "") + ".mp4", T, dibujar, pista)
