#!/usr/bin/env python3
"""Testron: "Find the one going backwards". Una cuadrícula de molinetes girando;
uno gira al revés. 3 niveles, cada vez más rápido y con más molinetes.

    python bolas/reves.py
    python bolas/reves.py --semilla 4
    python bolas/reves.py --cuadro 3
"""
import math
import os
import random
import sys

import aggdraw
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (TESTRON, Pista, acierto, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, silbido, texto_centrado, tic)

W, H = 1080, 1920
# (lado de la cuadrícula, vueltas por segundo, segundos para buscar)
NIVELES = [(3, 0.7, 7), (4, 1.0, 7), (5, 1.35, 8)]
NOMBRES = ["EASY", "HARD", "TESTRON"]
T_REVELAR, T_FINAL = 1.8, 2.4
AREA = (90, 520, 990, 1420)

# Serie: un Short por nivel con 30 s para buscar ("--nivel 1|2|3")
SERIE = [(5, 0.8, 30, "EASY"), (6, 1.2, 30, "MEDIUM"), (8, 1.7, 30, "IMPOSSIBLE")]
NIVEL_SOLO = None
if "--nivel" in sys.argv:
    NIVEL_SOLO = int(sys.argv[sys.argv.index("--nivel") + 1])
    n_, v_, s_, nom_ = SERIE[NIVEL_SOLO - 1]
    NIVELES, NOMBRES = [(n_, v_, s_)], [nom_]
    T_REVELAR, T_FINAL = 2.2, 2.6

semilla = 2
if "--semilla" in sys.argv:
    semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
rng = random.Random(semilla)

fases = []
t = 0.0
for i, (n, vps, seg) in enumerate(NIVELES):
    datos = dict(i=i, n=n, vps=vps, k=rng.randrange(n * n),
                 fases=[rng.uniform(0, 2 * math.pi) for _ in range(n * n)],
                 colores=[rng.randrange(5) for _ in range(n * n)])
    fases.append((t, t + seg, "buscar", datos)); t += seg
    fases.append((t, t + T_REVELAR, "revelar", datos)); t += T_REVELAR
fases.append((t, t + T_FINAL, "final", None)); t += T_FINAL
T = t

fondo = fondo_testron(W, H)
d0 = ImageDraw.Draw(fondo)
marca(d0, W)
texto_centrado(d0, W, 150, "Find the one", cargar_fuente(104), TESTRON["blanco"])
texto_centrado(d0, W, 270, "going backwards", cargar_fuente(104), TESTRON["amarillo"])
F_NIV, F_RELOJ, F_NUM, F_NUM_CH = cargar_fuente(56), cargar_fuente(120), cargar_fuente(30), cargar_fuente(22)
F_GRANDE, F_MED = cargar_fuente(110), cargar_fuente(62)
PAL = TESTRON["paleta"]


def celdas(n):
    x0, y0, x1, y1 = AREA
    paso = (x1 - x0) / n
    return [(x0 + paso * (j % n + 0.5), y0 + paso * (j // n + 0.5)) for j in range(n * n)], paso


def molinete(dr, cx, cy, r, ang, color):
    """4 aspas asimétricas (tipo molino de papel) para que se note el sentido."""
    for b in range(4):
        a = ang + b * math.pi / 2
        p1 = (cx, cy)
        p2 = (cx + r * math.cos(a), cy + r * math.sin(a))
        p3 = (cx + r * 0.62 * math.cos(a + 0.75), cy + r * 0.62 * math.sin(a + 0.75))
        col = color if b % 2 == 0 else tuple(int(c * 0.62) for c in color)
        dr.polygon((*p1, *p2, *p3), aggdraw.Brush(col), aggdraw.Pen((10, 10, 20), 3))
    dr.ellipse((cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12), aggdraw.Brush((245, 245, 255)))


def rejilla(im, datos, tl, mostrar_numeros=True):
    cs, paso = celdas(datos["n"])
    r = paso * 0.4
    dr = aggdraw.Draw(im)
    w = 2 * math.pi * datos["vps"]
    for j, (x, y) in enumerate(cs):
        sentido = -1 if j == datos["k"] else 1
        molinete(dr, x, y, r, datos["fases"][j] + sentido * w * tl, PAL[datos["colores"][j]])
    dr.flush()
    if mostrar_numeros:
        d = ImageDraw.Draw(im)
        for j, (x, y) in enumerate(cs):
            d.text((x - paso * 0.48, y - paso * 0.48), str(j + 1), font=F_NUM if paso > 130 else F_NUM_CH,
                   fill=(150, 150, 180))
    return cs, paso


def dibujar(t):
    im = fondo.copy()
    fase = next((f for f in fases if f[0] <= t < f[1]), fases[-1])
    ini, fin, tipo, datos = fase
    d = ImageDraw.Draw(im)
    if datos:
        i = datos["i"]
        col = TESTRON["rojo"] if i == len(NIVELES) - 1 else TESTRON["amarillo"]
        if NIVEL_SOLO:
            col = TESTRON["rojo"] if NIVEL_SOLO == 3 else TESTRON["amarillo"]
            texto_centrado(d, W, 400, f"LEVEL {NIVEL_SOLO}/3 · {NOMBRES[i]}", F_NIV, col)
        else:
            texto_centrado(d, W, 400, f"LEVEL {i + 1}/{len(NIVELES)} · {NOMBRES[i]}", F_NIV, col)
    if tipo == "buscar":
        rejilla(im, datos, t - ini)
        quedan = fin - t
        d = ImageDraw.Draw(im)
        col = TESTRON["rojo"] if quedan < 1.5 else TESTRON["blanco"]
        texto_centrado(d, W, 1470, f"{quedan:0.1f}", F_RELOJ, col)
        texto_centrado(d, W, 1640, "Comment the number", F_MED, TESTRON["amarillo"])
        return im
    if tipo == "revelar":
        cs, paso = rejilla(im, datos, NIVELES[datos["i"]][2] + (t - ini))   # sigue girando sin saltos
        x, y = cs[datos["k"]]
        d = ImageDraw.Draw(im)
        r = paso * 0.5
        d.ellipse((x - r, y - r, x + r, y + r), outline=TESTRON["rojo"], width=10)
        texto_centrado(d, W, 1470, f"It was #{datos['k'] + 1}", F_RELOJ, TESTRON["amarillo"])
        return im
    u = (t - fases[-1][0]) / T_FINAL
    last = fases[-2][3]
    rejilla(im, last, 0, False)
    if NIVEL_SOLO:
        sig = {1: "Level 2 is harder…", 2: "Level 3 is IMPOSSIBLE", 3: "Did you find it?"}[NIVEL_SOLO]
        abajo = "Follow for the next level" if NIVEL_SOLO < 3 else "Comment if you got it"
        return cartel(im, [(sig, F_MED, TESTRON["blanco"]), (abajo, F_MED, TESTRON["amarillo"])],
                      min(1, u * 5), 970, 200)
    return cartel(im, [("Did you find", F_MED, TESTRON["blanco"]), ("all 3?", F_GRANDE, TESTRON["amarillo"])],
                  min(1, u * 5), 970, 200)


pista = Pista(T)
for ini, fin, tipo, datos in fases:
    if tipo == "buscar":
        pista.poner(silbido(pista.sr, 0.5, 300, 1500, datos["i"]), ini, 0.5, 0.3)
        # zumbido de molinetes: tono suave que sube con la velocidad
        for s in range(int(fin - ini)):
            tic(pista, ini + s, fuerte=(fin - ini - s) <= 2)
        for b in range(int((fin - ini) * 2)):
            pista.poner(pista.nota(50 + 2 * datos["i"], 0.4, 0.15, 0.5), ini + b * 0.5, 0.5, 0.12)
    elif tipo == "revelar":
        acierto(pista, ini + 0.05)

ejecutar("out/testron_find_backwards" + (f"_nivel{NIVEL_SOLO}" if NIVEL_SOLO else "") + ".mp4", T, dibujar, pista)
