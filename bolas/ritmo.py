#!/usr/bin/env python3
"""Testron: "Predict the hit". Una bola gira al ritmo de un beat y se vuelve invisible.
¿En qué número toca la línea? Tres rondas.

    python bolas/ritmo.py
    python bolas/ritmo.py --cuadro 5
"""
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (TESTRON, Pista, acierto, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, silbido, suave, texto_centrado)

W, H = 1080, 1920
C = (540, 1040)
RADIO = 330
BPM = 100
BEAT = 60 / BPM
CUENTA = 8
# (número en el que toca, vueltas hasta tocar, número en el que se apaga)
RONDAS = [(6, 0.8, 3), (7, 1.35, 3), (8, 1.9, 2)]
T_INTRO, T_PREGUNTA = 1.2, 2.6
ANG_META = -math.pi / 2

fases = []
t = 0.0
# ronda de práctica: la bola se ve todo el tiempo y toca la línea en el 4
PRACTICA = dict(i=-1, k=4, w=0.75 * 2 * math.pi / (3 * BEAT), t_hit=3 * BEAT, apaga=99)
fases.append((t, t + 1.4, "intro_practica", PRACTICA)); t += 1.4
fases.append((t, t + 5 * BEAT + 0.6, "practica", PRACTICA)); t += 5 * BEAT + 0.6
for i, (k, vueltas, apaga) in enumerate(RONDAS):
    t_hit = (k - 1) * BEAT
    w = vueltas * 2 * math.pi / t_hit
    datos = dict(i=i, k=k, w=w, t_hit=t_hit, apaga=(apaga - 1) * BEAT)
    fases.append((t, t + T_INTRO, "intro", datos)); t += T_INTRO
    fases.append((t, t + CUENTA * BEAT, "jugar", datos)); t += CUENTA * BEAT
    fases.append((t, t + T_PREGUNTA, "pregunta", datos)); t += T_PREGUNTA
    dur_rep = t_hit - datos["apaga"] + 1.0
    fases.append((t, t + dur_rep, "repeticion", datos)); t += dur_rep
fases.append((t, t + 2.8, "final", None)); t += 2.8
T = t

fondo = fondo_testron(W, H, C)
d0 = ImageDraw.Draw(fondo)
marca(d0, W)
texto_centrado(d0, W, 150, "Predict the hit", cargar_fuente(104), TESTRON["blanco"])
f_nivel, f_num = cargar_fuente(60), cargar_fuente(220)
f_grande, f_media = cargar_fuente(110), cargar_fuente(62)
dr0 = aggdraw.Draw(fondo)
dr0.ellipse((C[0] - RADIO, C[1] - RADIO, C[0] + RADIO, C[1] + RADIO), aggdraw.Pen((70, 70, 100), 6))
dr0.flush()


def angulo(datos, tr):
    return ANG_META - datos["w"] * (datos["t_hit"] - tr)


def meta(dr, brillo=False):
    x1, y1 = C[0], C[1] - RADIO - 60
    x2, y2 = C[0], C[1] - RADIO + 60
    if brillo:
        dr.line((x1, y1, x2, y2), aggdraw.Pen(TESTRON["rojo"], 40, 90))
    dr.line((x1, y1, x2, y2), aggdraw.Pen(TESTRON["rojo"], 12))


def bola(dr, datos, tr, alfa=255):
    for j in range(6, 0, -1):
        a = angulo(datos, tr - j * 0.025)
        x, y = C[0] + RADIO * math.cos(a), C[1] + RADIO * math.sin(a)
        r = 34 * (1 - j * 0.1)
        dr.ellipse((x - r, y - r, x + r, y + r), aggdraw.Brush(TESTRON["amarillo"], int(alfa * 0.12 * (7 - j))))
    a = angulo(datos, tr)
    x, y = C[0] + RADIO * math.cos(a), C[1] + RADIO * math.sin(a)
    dr.ellipse((x - 38, y - 38, x + 38, y + 38), aggdraw.Brush(TESTRON["amarillo"], alfa))


def numero(im, tr, pulso=True):
    n = min(CUENTA, int(tr / BEAT) + 1)
    fase = (tr % BEAT) / BEAT
    tam = int(220 * (1 + 0.15 * max(0, 1 - fase * 4))) if pulso else 220
    d = ImageDraw.Draw(im)
    f = cargar_fuente(tam) if tam != 220 else f_num
    bb = d.textbbox((0, 0), str(n), font=f)
    d.text((C[0] - (bb[2] - bb[0]) / 2 - bb[0], C[1] - (bb[3] - bb[1]) / 2 - bb[1]), str(n), font=f,
           fill=TESTRON["blanco"])


def dibujar(t):
    im = fondo.copy()
    fase = next((f for f in fases if f[0] <= t < f[1]), fases[-1])
    ini, fin, tipo, datos = fase
    u = (t - ini) / (fin - ini)
    d = ImageDraw.Draw(im)
    if datos and datos["i"] < 0:
        texto_centrado(d, W, 290, "PRACTICE ROUND", f_nivel, TESTRON["blanco"])
    elif datos:
        col = TESTRON["rojo"] if datos["i"] == 2 else TESTRON["amarillo"]
        texto_centrado(d, W, 290, f"ROUND {datos['i'] + 1}/3", f_nivel, col)
        texto_centrado(d, W, 1480, "On which number will it", f_media, TESTRON["blanco"])
        texto_centrado(d, W, 1560, "hit the red line?", f_media, TESTRON["blanco"])
    dr = aggdraw.Draw(im)
    if tipo == "intro_practica":
        meta(dr)
        bola(dr, datos, 0)
        dr.flush()
        return cartel(im, [("Practice first", f_grande, TESTRON["blanco"]),
                           ("Watch when it hits the line", f_media, TESTRON["amarillo"])], min(1, u * 5) * min(1, (1 - u) * 5), C[1], 200)
    if tipo == "practica":
        tr = min(t - ini, datos["t_hit"])   # se queda quieta sobre la línea
        meta(dr, t - ini >= datos["t_hit"] - 0.05)
        bola(dr, datos, tr)
        dr.flush()
        numero(im, tr, pulso=False)
        if t - ini >= datos["t_hit"]:
            im = cartel(im, [(f"HIT on {datos['k']}!", f_grande, TESTRON["amarillo"]),
                             ("Now it's your turn", f_media, TESTRON["blanco"])], 1, 1540, 150)
        return im
    if tipo == "intro":
        meta(dr)
        bola(dr, datos, 0, int(255 * suave(u * 2)))
        dr.flush()
        return im
    if tipo == "jugar":
        tr = t - ini
        meta(dr)
        alfa = 255 * (1 - suave((tr - datos["apaga"]) / 0.35))
        if alfa > 1:
            bola(dr, datos, tr, int(alfa))
        dr.flush()
        numero(im, tr)
        if tr > datos["apaga"]:
            d = ImageDraw.Draw(im)
            texto_centrado(d, W, 380, "LIGHTS OUT", f_media, TESTRON["rojo"])
        return im
    if tipo == "pregunta":
        meta(dr)
        dr.flush()
        return cartel(im, [("Which number?", f_grande, TESTRON["amarillo"]),
                           ("Comment it below", f_media, TESTRON["blanco"])], min(1, u * 6), C[1], 200)
    if tipo == "repeticion":
        tr = datos["apaga"] + (t - ini)
        brillo = abs(tr - datos["t_hit"]) < 0.12
        meta(dr, brillo)
        bola(dr, datos, tr)
        dr.flush()
        numero(im, tr)
        d = ImageDraw.Draw(im)
        texto_centrado(d, W, 380, "REPLAY", f_media, TESTRON["amarillo"])
        if tr >= datos["t_hit"]:
            im = cartel(im, [(f"It hits on {datos['k']}!", f_grande, TESTRON["amarillo"])], 1, 640, 90)
        return im
    u = (t - fases[-1][0]) / 2.8
    return cartel(im, [("How many did", f_media, TESTRON["blanco"]), ("you predict?", f_media, TESTRON["blanco"]),
                       ("Comment your score /3", f_media, TESTRON["amarillo"])], min(1, u * 5), C[1], 240)


def bombo(sr, dur=0.35):
    n = int(dur * sr)
    tt = np.arange(n) / sr
    f = 50 + 120 * np.exp(-tt / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.12)


pista = Pista(T)
kick = bombo(pista.sr)
for ini, fin, tipo, datos in fases:
    if tipo == "practica":
        for b in range(4):
            pista.poner(kick, ini + b * BEAT, 0.5, 0.6)
            pista.poner(pista.nota(74 if b % 4 == 0 else 69, 0.1, 0.03, 0.1), ini + b * BEAT, 0.5, 0.15)
        acierto(pista, ini + datos["t_hit"])
    elif tipo == "intro":
        pista.poner(silbido(pista.sr, 0.5, 200, 1200, datos["i"]), ini + 0.2, 0.5, 0.3)
    elif tipo == "jugar":
        for b in range(CUENTA):
            pista.poner(kick, ini + b * BEAT, 0.5, 0.6)
            pista.poner(pista.nota(74 if b % 4 == 0 else 69, 0.1, 0.03, 0.1), ini + b * BEAT, 0.5, 0.15)
        pista.poner(silbido(pista.sr, 0.4, 1500, 200, 9), ini + datos["apaga"], 0.5, 0.3)
    elif tipo == "repeticion":
        tr0 = datos["apaga"]
        for b in range(CUENTA):
            tb = b * BEAT
            if tr0 <= tb <= fin - ini + tr0:
                pista.poner(kick, ini + tb - tr0, 0.5, 0.6)
        acierto(pista, ini + datos["t_hit"] - tr0)

ejecutar("out/testron_3_predict_the_hit.mp4", T, dibujar, pista)
