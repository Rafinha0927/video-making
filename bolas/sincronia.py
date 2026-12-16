#!/usr/bin/env python3
"""Testron: "Will they all line up again?". Arcos de colores, uno dentro de otro;
cada bola va y viene a su propio ritmo y toca una nota al llegar al suelo. Se
desordenan, a la mitad forman dos grupos (la pista) y al final todas caen juntas.

    python bolas/sincronia.py
    python bolas/sincronia.py --cuadro 12
"""
import colorsys
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import ESCALAS, TESTRON, Pista, cargar_fuente, cartel, ejecutar, fondo_testron, marca, suave, texto_centrado  # noqa: E402

W, H = 1080, 1920
CX, SUELO = 540, 1330
N = 12
R0, PASO = 120, 31
CICLO = 24.0               # segundos hasta que vuelven a coincidir
N0 = 10                    # idas y vueltas de la bola más lenta en un ciclo
T_PAUSA, T_FINAL = 1.3, 3.6
T_CONGELA = CICLO - 0.45
T = CICLO + T_PAUSA + T_FINAL
COLORES = [tuple(int(c * 255) for c in colorsys.hsv_to_rgb(i / N * 0.85, 0.75, 1.0)) for i in range(N)]
ESC = ESCALAS["pentatonica"]
NOTAS = [48 + 12 * (j // 5) + ESC[j % 5] for j in range(N)][::-1]   # arco grande = nota grave


def trav(i):
    """Recorridos (de un extremo al otro) de la bola i en un ciclo. Todos pares: vuelven juntos."""
    return 2 * (N0 + (N - 1 - i))   # los arcos chicos van más rápido


def theta(i, tj):
    """0 = extremo izquierdo, 1 = derecho."""
    x = trav(i) * tj / CICLO
    f = x % 2
    return f if f <= 1 else 2 - f


def golpes(i):
    return [k * CICLO / trav(i) for k in range(1, trav(i) + 1)]


GOLPES = sorted((t, i) for i in range(N) for t in golpes(i))


def tj_de(tv):
    if tv < T_CONGELA:
        return tv, None
    if tv < T_CONGELA + T_PAUSA:
        return T_CONGELA, (tv - T_CONGELA) / T_PAUSA
    return tv - T_PAUSA, None


fondo = fondo_testron(W, H, (CX, SUELO - 200))
d0 = ImageDraw.Draw(fondo)
marca(d0, W)
texto_centrado(d0, W, 150, "Will they all", cargar_fuente(110), TESTRON["blanco"])
texto_centrado(d0, W, 275, "line up again?", cargar_fuente(110), TESTRON["amarillo"])
F_MED, F_GRANDE, F_CH = cargar_fuente(62), cargar_fuente(116), cargar_fuente(48)


def arco(dr, r, color, ancho, alfa):
    pts = []
    for k in range(73):
        a = math.pi * k / 72
        pts += [CX + r * math.cos(a), SUELO - r * math.sin(a)]
    dr.line(pts, aggdraw.Pen(color, ancho, alfa))


def dibujar(tv):
    tj, pausa = tj_de(tv)
    im = fondo.copy()
    dr = aggdraw.Draw(im)
    juntas = tj >= CICLO - 0.01
    for i in range(N):
        r = R0 + PASO * i
        # brillo cuando la bola toca el suelo
        ult = max((t for t in golpes(i) if t <= tj), default=-9)
        brillo = max(0.0, 1 - (tj - ult) / 0.35)
        if juntas:
            brillo = max(brillo, max(0.0, 1 - (tj - CICLO) / 1.2))
        arco(dr, r, COLORES[i], 4, 70)
        if brillo > 0:
            arco(dr, r, COLORES[i], 14, int(180 * brillo))
        # bola
        th = theta(i, min(tj, CICLO))
        a = math.pi * (1 - th)
        x, y = CX + r * math.cos(a), SUELO - r * math.sin(a)
        for j in range(1, 6):   # estela
            th2 = theta(i, max(0, min(tj, CICLO) - j * 0.02))
            a2 = math.pi * (1 - th2)
            x2, y2 = CX + r * math.cos(a2), SUELO - r * math.sin(a2)
            s = 13 * (1 - j / 7)
            dr.ellipse((x2 - s, y2 - s, x2 + s, y2 + s), aggdraw.Brush(COLORES[i], int(90 * (1 - j / 6))))
        dr.ellipse((x - 14, y - 14, x + 14, y + 14), aggdraw.Brush(COLORES[i]))
        dr.ellipse((x - 6, y - 9, x + 1, y - 2), aggdraw.Brush((255, 255, 255), 170))
        # onda al golpear
        if 0 <= tj - ult < 0.4:
            u = (tj - ult) / 0.4
            lado = CX - r if theta(i, ult) < 0.5 else CX + r
            rr = 14 + 50 * u
            dr.ellipse((lado - rr, SUELO - rr, lado + rr, SUELO + rr), None, aggdraw.Pen(COLORES[i], 4, int(200 * (1 - u))))
    dr.line((CX - R0 - PASO * N - 30, SUELO, CX + R0 + PASO * N + 30, SUELO), aggdraw.Pen((230, 230, 245), 6))
    dr.flush()
    d = ImageDraw.Draw(im)
    # contador de tiempo
    texto_centrado(d, W, SUELO + 60, f"{max(0.0, CICLO - tj):0.1f}s", F_CH, (180, 180, 210))
    if abs(tj - CICLO / 2) < 0.8:
        al = 1 - abs(tj - CICLO / 2) / 0.8
        texto_centrado(d, W, SUELO + 140, "Notice the pattern?", F_MED,
                       tuple(int(c * al + 20 * (1 - al)) for c in TESTRON["amarillo"]))
    if pausa is not None:
        im = cartel(im, [("Will they ALL", F_GRANDE, TESTRON["blanco"]), ("line up again?", F_GRANDE, TESTRON["amarillo"]),
                         ("Comment YES or NO", F_MED, TESTRON["blanco"])], min(1, pausa * 6), 620, 260)
    if juntas and tj > CICLO + 0.5:
        al = suave((tj - CICLO - 0.5) / 0.4)
        im = cartel(im, [("THEY DID!", F_GRANDE, TESTRON["amarillo"]),
                         ("If you said YES,", F_MED, TESTRON["blanco"]),
                         ("your brain spotted the pattern", F_MED, TESTRON["blanco"])], al, 620, 260)
    return im


def campana(midi, dur=1.2):
    sr = 44100
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(dur * sr)) / sr
    env = np.minimum(1, t / 0.002) * np.exp(-t / 0.35)
    return env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.1)
                  + 0.2 * np.sin(2 * np.pi * f * 2 * t))


pista = Pista(T)
SONIDOS = [campana(m) for m in NOTAS]


def a_video(tj):
    return tj if tj < T_CONGELA else tj + T_PAUSA


for t, i in GOLPES:
    if t >= CICLO - 0.01:
        continue
    lado = 0.3 if theta(i, t) < 0.5 else 0.7
    pista.poner(SONIDOS[i], a_video(t), lado, 0.16)
# el golpe final: todas juntas + acorde
tf = a_video(CICLO)
for i in range(N):
    pista.poner(SONIDOS[i], tf, 0.5, 0.18)
for k, m in enumerate([48, 55, 60, 64, 67, 72]):
    pista.poner(pista.nota(m, 3.0, 1.1, 0.25), tf + 0.02 * k, 0.5, 0.16)
# pausa: zumbido que sube
sr = pista.sr
n = int(T_PAUSA * sr); tt = np.arange(n) / sr
tono = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (tt / T_PAUSA)) / sr) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
pista.poner(tono * np.minimum(1, tt / 0.05), T_CONGELA, 0.5, 0.15)

ejecutar("out/testron_line_up.mp4", T, dibujar, pista)
