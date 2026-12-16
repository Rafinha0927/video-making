#!/usr/bin/env python3
"""Testron: "Count the bounces". Dos bolas rebotan en una caja; hay que contar
cuántas veces la amarilla toca las paredes. Luego una repetición rápida con contador.

    python bolas/rebotes.py
    python bolas/rebotes.py --semilla 3
    python bolas/rebotes.py --cuadro 8
"""
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (TESTRON, Pista, acierto, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, silbido, texto_centrado)

W, H, FPS = 1080, 1920, 60
CAJA = (140, 560, 940, 1360)
R = 40
T_INTRO, T_JUEGO, T_PREGUNTA, VEL_REP, T_RESP = 2.4, 12.0, 2.8, 2.0, 2.8

semilla = 2
if "--semilla" in sys.argv:
    semilla = int(sys.argv[sys.argv.index("--semilla") + 1])


def simular(semilla, dur, sub=8):
    rng = np.random.default_rng(semilla)
    p = np.array([[360.0, 800.0], [720.0, 1120.0]])
    vel = [rng.uniform(780, 900), rng.uniform(560, 680)]
    v = np.array([[vel[i] * math.cos(a), vel[i] * math.sin(a)] for i, a in enumerate(rng.uniform(0, 2 * math.pi, 2))])
    dt = 1 / FPS / sub
    estados, golpes = [], []
    x0, y0, x1, y1 = CAJA
    for f in range(int(dur * FPS)):
        for s in range(sub):
            t = (f * sub + s) * dt
            p += v * dt
            for i in range(2):
                for eje, lo, hi, nombre in ((0, x0, x1, ("izq", "der")), (1, y0, y1, ("arr", "aba"))):
                    if p[i, eje] < lo + R and v[i, eje] < 0:
                        v[i, eje] *= -1
                        golpes.append((t, i, nombre[0]))
                    elif p[i, eje] > hi - R and v[i, eje] > 0:
                        v[i, eje] *= -1
                        golpes.append((t, i, nombre[1]))
            d = p[1] - p[0]
            dist = math.hypot(*d)
            if dist < 2 * R:
                n = d / dist
                vn = (v[1] - v[0]) @ n
                if vn < 0:
                    v[0] += vn * n
                    v[1] -= vn * n
                    golpes.append((t, -1, "bolas"))
        estados.append(p.copy())
    return estados, golpes


estados, golpes = simular(semilla, T_JUEGO)
amarillos = [g for g in golpes if g[1] == 0]
RESP = len(amarillos)
T_REP = T_JUEGO / VEL_REP
t_juego0 = T_INTRO
t_preg = t_juego0 + T_JUEGO
t_rep = t_preg + T_PREGUNTA
t_resp = t_rep + T_REP
T = t_resp + T_RESP

fondo = fondo_testron(W, H)
d0 = ImageDraw.Draw(fondo)
marca(d0, W)
texto_centrado(d0, W, 150, "Count the bounces", cargar_fuente(100), TESTRON["blanco"])
texto_centrado(d0, W, 290, "Only the YELLOW ball", cargar_fuente(60), TESTRON["amarillo"])
f_media, f_grande, f_cont = cargar_fuente(62), cargar_fuente(92), cargar_fuente(150)
COLS = [TESTRON["amarillo"], TESTRON["rojo"]]


def caja(dr, tj, mostrar_golpes):
    x0, y0, x1, y1 = CAJA
    lados = {"izq": (x0, y0, x0, y1), "der": (x1, y0, x1, y1), "arr": (x0, y0, x1, y0), "aba": (x0, y1, x1, y1)}
    for nombre, seg in lados.items():
        dr.line(seg, aggdraw.Pen((200, 200, 225), 10))
    if mostrar_golpes:
        for t, i, lado in golpes:
            if i >= 0 and 0 <= tj - t < 0.15:
                dr.line(lados[lado], aggdraw.Pen(COLS[i], 22, 200))


def bolas(dr, f):
    p = estados[min(len(estados) - 1, max(0, f))]
    for i in (1, 0):
        x, y = p[i]
        dr.ellipse((x - R, y - R, x + R, y + R), aggdraw.Brush(COLS[i]))
        dr.ellipse((x - R * 0.55, y - R * 0.6, x - R * 0.1, y - R * 0.15), aggdraw.Brush((255, 255, 255), 150))


def dibujar(t):
    im = fondo.copy()
    dr = aggdraw.Draw(im)
    if t < t_juego0:
        caja(dr, -1, False); bolas(dr, 0); dr.flush()
        u = t / T_INTRO
        return cartel(im, [("Count how many times", f_media, TESTRON["blanco"]),
                           ("YELLOW hits a wall", f_grande, TESTRON["amarillo"])], min(1, u * 5) * min(1, (1 - u) * 6), 960, 200)
    if t < t_preg:
        tj = t - t_juego0
        caja(dr, tj, True); bolas(dr, int(tj * FPS)); dr.flush()
        d = ImageDraw.Draw(im)
        texto_centrado(d, W, 1430, f"{T_JUEGO - tj:0.1f}", f_cont, TESTRON["blanco"])
        return im
    if t < t_rep:
        caja(dr, -1, False); bolas(dr, len(estados) - 1); dr.flush()
        u = (t - t_preg) / T_PREGUNTA
        return cartel(im, [("How many bounces?", f_grande, TESTRON["amarillo"]),
                           ("Comment your number", f_media, TESTRON["blanco"])], min(1, u * 6), 960, 200)
    tj = min(T_JUEGO, (t - t_rep) * VEL_REP)
    caja(dr, tj, True); bolas(dr, int(tj * FPS)); dr.flush()
    d = ImageDraw.Draw(im)
    cuenta = sum(1 for g in amarillos if g[0] <= tj)
    texto_centrado(d, W, 380, "REPLAY x2", f_media, TESTRON["rojo"])
    texto_centrado(d, W, 1430, str(cuenta), f_cont, TESTRON["amarillo"])
    if t >= t_resp:
        u = (t - t_resp) / 0.4
        im = cartel(im, [(f"Answer: {RESP}", f_grande, TESTRON["amarillo"]),
                         ("Did you get it right?", f_media, TESTRON["blanco"])], min(1, u), 960, 200)
    return im


pista = Pista(T)
pista.poner(silbido(pista.sr, 0.6, 200, 1400, 1), 0.2, 0.5, 0.3)
for t, i, lado in golpes:
    pan = 0.5
    if i == 0:
        pista.poner(pista.nota(76, 0.25, 0.07, 0.2), t_juego0 + t, pan, 0.4)
        pista.poner(pista.nota(76, 0.25, 0.07, 0.2), t_rep + t / VEL_REP, pan, 0.4)
    elif i == 1:
        pista.poner(pista.nota(57, 0.25, 0.07, 0.6), t_juego0 + t, pan, 0.4)
        pista.poner(pista.nota(57, 0.25, 0.07, 0.6), t_rep + t / VEL_REP, pan, 0.3)
    else:
        pista.poner(pista.nota(88, 0.06, 0.015, 0.0), t_juego0 + t, pan, 0.2)
pista.poner(silbido(pista.sr, 0.5, 1500, 200, 4), t_preg, 0.5, 0.3)
acierto(pista, t_resp)

ejecutar("out/testron_6_count_the_bounces.mp4", T, dibujar, pista)
print("Respuesta:", RESP)
