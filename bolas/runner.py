#!/usr/bin/env python3
"""Testron: "Beat Runner". Un cubo corre solo por una pista neón y salta pinchos al
ritmo de una música original hecha en código. Antes del último salto el video se
congela: "Will it make it?". Diseño propio (no copia de ningún juego).

    python bolas/runner.py                    # final: se estrella
    python bolas/runner.py --final pasa       # final: lo logra
    python bolas/runner.py --cuadro 5
"""
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import TESTRON, Pista, cargar_fuente, cartel, ejecutar, marca, suave, texto_centrado  # noqa: E402

W, H = 1080, 1920
BPM = 120
BEAT = 60 / BPM
VEL = 700.0                 # px por segundo
SUELO = 1380
CX = 300                    # posición del cubo en pantalla
LADO = 92
PINCHO_W, PINCHO_H = 90, 105
N_BEATS = 30                # beats de carrera antes del salto final
FINAL = "pasa" if ("--final" in sys.argv and sys.argv[sys.argv.index("--final") + 1] == "pasa") else "choca"

# obstáculos: (beat en que el cubo pasa por encima, cantidad de pinchos)
OBST = [(4, 1), (6, 1), (8, 2), (10, 1), (11, 1), (13, 2), (15, 1), (16, 1), (17, 1),
        (19, 2), (21, 1), (22, 2), (24, 1), (25, 1), (26, 1), (28, 2)]
B_FINAL = N_BEATS + 1
T_PAUSA = 1.3
T_SALTO_FINAL = B_FINAL * BEAT          # momento en que el cubo está sobre el triple pincho
DUR_SALTO = BEAT
DUR_SALTO_FINAL = 1.5 * BEAT
t_congela = T_SALTO_FINAL - 0.02        # en la cima del salto final
T_RES = 2.6
T = T_SALTO_FINAL + DUR_SALTO_FINAL / 2 + T_PAUSA + T_RES + 0.6


def saltos():
    s = [(b * BEAT - DUR_SALTO / 2, DUR_SALTO, 290) for b, _ in OBST]
    s.append((T_SALTO_FINAL - DUR_SALTO_FINAL / 2, DUR_SALTO_FINAL, 380))
    return s


SALTOS = saltos()
# el triple pincho: con "choca" el último queda justo donde aterriza
X_ATERRIZA = VEL * (T_SALTO_FINAL + DUR_SALTO_FINAL / 2)
if FINAL == "choca":
    TRIPLE_X0 = X_ATERRIZA - 3 * PINCHO_W + PINCHO_W * 0.55
else:
    TRIPLE_X0 = VEL * T_SALTO_FINAL - 1.5 * PINCHO_W
T_CHOQUE = T_SALTO_FINAL + DUR_SALTO_FINAL / 2 - 0.03


def pinchos_mundo():
    lst = []
    for b, n in OBST:
        x0 = VEL * b * BEAT - n * PINCHO_W / 2
        lst += [x0 + i * PINCHO_W for i in range(n)]
    lst += [TRIPLE_X0 + i * PINCHO_W for i in range(3)]
    return lst


PINCHOS = pinchos_mundo()


def estado(tj):
    """(x mundo, y del cubo, ángulo) en el tiempo de juego tj."""
    x = VEL * tj
    y, ang = SUELO - LADO / 2, 0.0
    for t0, d, h in SALTOS:
        if t0 <= tj <= t0 + d:
            u = (tj - t0) / d
            y = SUELO - LADO / 2 - 4 * h * u * (1 - u)
            ang = 90 * u * (2 if d > DUR_SALTO else 1)
    if FINAL == "choca" and tj >= T_CHOQUE:
        x = VEL * T_CHOQUE
        y = SUELO - LADO / 2 - PINCHO_H * 0.6
    return x, y, ang


def tj_de(tv):
    if tv < t_congela:
        return tv, None
    if tv < t_congela + T_PAUSA:
        return t_congela, (tv - t_congela) / T_PAUSA
    return tv - T_PAUSA, None


# ---------------------------------------------------------------- fondo
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
c1, c2 = np.array([6, 6, 14], np.float32), np.array([40, 14, 70], np.float32)
k = np.clip(1 - np.abs(y - SUELO) / 900, 0, 1)[..., None]
img = c1 * (1 - k) + c2 * k
img[SUELO:] = np.array([10, 6, 22], np.float32)
FONDO = Image.fromarray(img.astype(np.uint8))
d0 = ImageDraw.Draw(FONDO)
marca(d0, W)
F_TIT, F_MED, F_GRANDE, F_PCT = cargar_fuente(104), cargar_fuente(62), cargar_fuente(120), cargar_fuente(54)
texto_centrado(d0, W, 150, "Will it make it?", F_TIT, TESTRON["blanco"])
ROSA = (255, 59, 107)
CIAN = (76, 201, 240)


def dibujar(tv):
    tj, pausa = tj_de(tv)
    xm, yc, ang = estado(tj)
    cam = xm - CX
    im = FONDO.copy()
    dr = aggdraw.Draw(im)
    # pulso del beat
    fb = (tj % BEAT) / BEAT
    if pausa is None and tj < T_CHOQUE:
        al = 70 * max(0, 1 - fb * 3)
        if al > 1:   # destello suave, más fuerte cerca del suelo
            for j in range(14):
                dr.rectangle((0, SUELO - 50 * (j + 1), W, SUELO - 50 * j), aggdraw.Brush((120, 40, 200), int(al * (1 - j / 14))))
    # columnas de fondo (parallax lento)
    for i in range(-1, 12):
        xx = i * 140 - (cam * 0.3) % 140
        dr.line((xx, SUELO - 640, xx, SUELO), aggdraw.Pen((70, 40, 120), 2, 70))
    # suelo con rejilla
    for i in range(-1, 16):
        xx = i * 90 - cam % 90
        dr.line((xx, SUELO, xx - (xx - W / 2) * 0.9, H), aggdraw.Pen(CIAN, 2, 60))
    for j, yy in enumerate((SUELO + 60, SUELO + 150, SUELO + 290, SUELO + 500)):
        dr.line((0, yy, W, yy), aggdraw.Pen(CIAN, 2, 70 - 12 * j))
    dr.line((0, SUELO, W, SUELO), aggdraw.Pen(CIAN, 22, 60))
    dr.line((0, SUELO, W, SUELO), aggdraw.Pen((200, 240, 255), 6))
    # pinchos
    for px in PINCHOS:
        sx = px - cam
        if -100 < sx < W + 100:
            pts = (sx, SUELO, sx + PINCHO_W / 2, SUELO - PINCHO_H, sx + PINCHO_W, SUELO)
            dr.polygon(pts, aggdraw.Brush((40, 6, 20)), aggdraw.Pen(ROSA, 6))
            dr.line((sx + PINCHO_W / 2, SUELO - PINCHO_H, sx + PINCHO_W / 2, SUELO - PINCHO_H + 30), aggdraw.Pen(ROSA, 3, 120))
    choque = FINAL == "choca" and tj >= T_CHOQUE
    if not choque:
        # estela
        for j in range(1, 7):
            x2, y2, _ = estado(max(0, tj - j * 0.03))
            sx = x2 - cam
            a = int(110 * (1 - j / 7))
            s = LADO / 2 * (1 - j / 9)
            dr.rectangle((sx - s, y2 - s, sx + s, y2 + s), aggdraw.Brush(TESTRON["amarillo"], a))
        # cubo de Testron (girado)
        r = LADO / 2
        a = math.radians(ang)
        esq = [(CX + r * math.sqrt(2) * math.cos(a + math.pi / 4 + i * math.pi / 2),
                yc + r * math.sqrt(2) * math.sin(a + math.pi / 4 + i * math.pi / 2)) for i in range(4)]
        plano = [v for p in esq for v in p]
        dr.polygon(plano, aggdraw.Brush(TESTRON["amarillo"]), aggdraw.Pen((40, 30, 0), 5))
        inner = [(CX + 0.55 * (px - CX), yc + 0.55 * (py - yc)) for px, py in esq]
        dr.polygon([v for p in inner for v in p], None, aggdraw.Pen((40, 30, 0), 4))
        ex, ey = CX + 14 * math.cos(a), yc + 14 * math.sin(a)
        dr.ellipse((ex - 13, ey - 13, ex + 13, ey + 13), aggdraw.Brush(ROSA))
    else:
        tr = tj - T_CHOQUE
        rng = np.random.default_rng(4)
        for _ in range(40):
            v = rng.uniform(200, 900)
            th = rng.uniform(-math.pi, 0.2)
            px = CX + math.cos(th) * v * tr
            py = yc + math.sin(th) * v * tr + 700 * tr * tr
            s = rng.uniform(6, 16) * max(0, 1 - tr / 1.5)
            if s > 0:
                dr.rectangle((px - s, py - s, px + s, py + s), aggdraw.Brush(TESTRON["amarillo"], int(255 * max(0, 1 - tr / 1.5))))
    dr.flush()
    d = ImageDraw.Draw(im)
    # barra de progreso
    pct = min(100, int(100 * xm / (X_ATERRIZA + 300)))
    d.rounded_rectangle((140, 300, 940, 326), 13, fill=(38, 38, 56))
    d.rounded_rectangle((140, 300, 140 + max(26, 800 * pct / 100), 326), 13, fill=TESTRON["amarillo"])
    texto_centrado(d, W, 345, f"{pct}%", F_PCT, TESTRON["blanco"])
    if pausa is not None:
        im = cartel(im, [("Will it make it?", F_GRANDE, TESTRON["amarillo"]),
                         ("Comment YES or NO", F_MED, TESTRON["blanco"])], min(1, pausa * 6), 640)
    t_res = T_CHOQUE if FINAL == "choca" else T_SALTO_FINAL + DUR_SALTO_FINAL / 2
    if tj > t_res + 0.3:
        al = suave((tj - t_res - 0.3) / 0.3)
        if FINAL == "choca":
            lineas = [("CRASHED!", F_GRANDE, ROSA), (f"at {pct}% · Did you call it?", F_MED, TESTRON["blanco"])]
        else:
            lineas = [("MADE IT!", F_GRANDE, TESTRON["amarillo"]), ("Did you call it?", F_MED, TESTRON["blanco"])]
        im = cartel(im, lineas, al, 640)
    return im


# ---------------------------------------------------------------- música
pista = Pista(T)
sr = pista.sr


def kick():
    n = int(0.3 * sr); t = np.arange(n) / sr
    return np.sin(2 * np.pi * np.cumsum(45 + 140 * np.exp(-t / 0.025)) / sr) * np.exp(-t / 0.11)


def ruido(dur, dec, seed):
    n = int(dur * sr); t = np.arange(n) / sr
    r = np.random.default_rng(seed).standard_normal(n)
    r = np.diff(r, prepend=0)          # más agudo
    return r * np.exp(-t / dec)


def saw(midi, dur, dec, brillo=8):
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(dur * sr); t = np.arange(n) / sr
    s = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, brillo))
    return s * np.minimum(1, t / 0.004) * np.exp(-t / dec)


KICK, HAT, CLAP = kick(), ruido(0.05, 0.012, 1), ruido(0.2, 0.05, 2)
ACORDES = [(57, [0, 3, 7]), (53, [0, 4, 7]), (48, [0, 4, 7]), (55, [0, 4, 7])]   # Am F C G
fin_musica = t_congela
nb = int(fin_musica / BEAT) + 1
for b in range(nb):
    tb = b * BEAT
    if tb >= fin_musica:
        break
    raiz, tri = ACORDES[(b // 4) % 4]
    pista.poner(KICK, tb, 0.5, 0.9)
    if b % 2 == 1:
        pista.poner(CLAP, tb, 0.5, 0.25)
    for e in range(2):
        te = tb + e * BEAT / 2
        if te < fin_musica:
            pista.poner(HAT, te + BEAT / 4, 0.6, 0.12)
            pista.poner(saw(raiz - 12, BEAT / 2 * 0.9, 0.12, 5), te, 0.5, 0.35)
    # arpegio en semicorcheas
    for s in range(4):
        ts = tb + s * BEAT / 4
        if ts < fin_musica:
            nota = raiz + 12 + tri[(b * 4 + s) % 3] + (12 if s == 3 else 0)
            pista.poner(saw(nota, 0.14, 0.05, 6), ts, 0.35 + 0.3 * (s % 2), 0.12)
# salto: pequeño "blip" en cada despegue
for t0, d, h in SALTOS[:-1]:
    pista.poner(saw(84, 0.08, 0.02, 3), t0, 0.5, 0.08)
# pausa: tono sostenido que sube
n = int(T_PAUSA * sr); tt = np.arange(n) / sr
f = 220 * 2 ** (tt / T_PAUSA)
tono = np.sin(2 * np.pi * np.cumsum(f) / sr) * (0.6 + 0.4 * np.sin(2 * np.pi * 10 * tt))
pista.poner(tono * np.minimum(1, tt / 0.05), t_congela, 0.5, 0.2)


def a_video(tj):
    return tj if tj < t_congela else tj + T_PAUSA


if FINAL == "choca":
    tc = a_video(T_CHOQUE)
    pista.poner(ruido(0.8, 0.18, 7), tc, 0.5, 0.5)
    pista.poner(KICK, tc, 0.5, 1.0)
    for i, m in enumerate([57, 56, 52, 45]):
        pista.poner(saw(m, 0.5, 0.2, 4), tc + 0.12 * i, 0.5, 0.25)
else:
    tc = a_video(T_SALTO_FINAL + DUR_SALTO_FINAL / 2)
    for i, m in enumerate([69, 72, 76, 81]):
        pista.poner(saw(m, 0.6, 0.25, 5), tc + 0.07 * i, 0.5, 0.25)
    for b in range(4):
        pista.poner(KICK, tc + b * BEAT, 0.5, 0.8)

ejecutar(f"out/testron_beat_runner_{FINAL}.mp4", T, dibujar, pista)
