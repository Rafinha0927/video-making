#!/usr/bin/env python3
"""Testron: "Follow the ball". Tres vasos, una pelota, tres niveles de velocidad.

    python bolas/vasos.py                 # video completo
    python bolas/vasos.py --cuadro 6      # imagen fija
    python bolas/vasos.py --semilla 5     # otra mezcla
"""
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
SLOTS = [250, 540, 830]
PISO = 1250
NIVELES = [("LEVEL 1", "HUMAN", 5, 0.55), ("LEVEL 2", "EXPERT", 9, 0.33), ("LEVEL 3", "ROBOT", 15, 0.19)]
T_INTRO, T_MOSTRAR, T_PREGUNTA, T_REVELAR, T_FINAL = 1.3, 1.4, 2.6, 1.8, 2.6

semilla = 3
if "--semilla" in sys.argv:
    semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
rng = random.Random(semilla)

# ---------------------------------------------------------------- guion
fases = []      # (inicio, fin, tipo, datos)
t = 0.0
for i, (nivel, nombre, n_swaps, dur) in enumerate(NIVELES):
    pos = [0, 1, 2]          # pos[vaso] = ranura
    pelota = 1               # vaso con la pelota (empieza en el centro)
    fases.append((t, t + T_INTRO, "intro", (nivel, nombre))); t += T_INTRO
    fases.append((t, t + T_MOSTRAR, "mostrar", (list(pos), pelota))); t += T_MOSTRAR
    swaps = []
    ultimo = None
    for _ in range(n_swaps):
        while True:
            a, b = rng.sample([0, 1, 2], 2)
            if {a, b} != ultimo:
                break
        ultimo = {a, b}
        antes = list(pos)
        va, vb = antes.index(a), antes.index(b)
        pos[va], pos[vb] = b, a
        swaps.append((t, t + dur, antes, va, vb))
        t += dur
    fases.append((swaps[0][0], t, "mezcla", swaps))
    respuesta = pos[pelota] + 1
    fases.append((t, t + T_PREGUNTA, "pregunta", (list(pos), pelota))); t += T_PREGUNTA
    fases.append((t, t + T_REVELAR, "revelar", (list(pos), pelota, respuesta))); t += T_REVELAR
fases.append((t, t + T_FINAL, "final", None)); t += T_FINAL
T = t

# ---------------------------------------------------------------- dibujo
base = fondo_testron(W, H)
d0 = ImageDraw.Draw(base)
marca(d0, W)
texto_centrado(d0, W, 150, "Follow the ball", cargar_fuente(104), TESTRON["blanco"])
d0.line((90, PISO + 8, W - 90, PISO + 8), fill=(60, 60, 90), width=4)
f_num, f_nivel = cargar_fuente(70), cargar_fuente(60)
f_grande, f_media = cargar_fuente(120), cargar_fuente(62)
for k, x in enumerate(SLOTS):
    bb = d0.textbbox((0, 0), str(k + 1), font=f_num)
    d0.text((x - (bb[2] - bb[0]) / 2 - bb[0], PISO + 40), str(k + 1), font=f_num, fill=TESTRON["gris"])

CUERPO = aggdraw.Brush((205, 30, 70))
SOMBRA = aggdraw.Brush((140, 15, 45))
BRILLO = aggdraw.Brush((255, 110, 140), 160)
BORDE = aggdraw.Pen((40, 0, 15), 4)
BOLA = aggdraw.Brush(TESTRON["amarillo"])


def vaso(dr, x, y, levanta=0):
    y = y - levanta
    h, ab, ar = 300, 240, 150
    dr.polygon((x - ab / 2, y, x + ab / 2, y, x + ar / 2, y - h, x - ar / 2, y - h), CUERPO, BORDE)
    dr.polygon((x + ab / 2 - 50, y, x + ab / 2, y, x + ar / 2, y - h, x + ar / 2 - 30, y - h), SOMBRA)
    dr.polygon((x - ab / 2 + 25, y - 10, x - ab / 2 + 55, y - 10, x - ar / 2 + 40, y - h + 15, x - ar / 2 + 20, y - h + 15), BRILLO)
    dr.ellipse((x - ar / 2, y - h - 18, x + ar / 2, y - h + 18), aggdraw.Brush((230, 60, 95)), BORDE)
    dr.rectangle((x - ab / 2 - 6, y - 26, x + ab / 2 + 6, y), aggdraw.Brush((170, 20, 55)), BORDE)


def escena(im, xs, ys, pelota, levanta):
    dr = aggdraw.Draw(im)
    r = 52
    xb, yb = xs[pelota], ys[pelota]   # la pelota viaja escondida dentro de su vaso
    dr.ellipse((xb - r, yb - 2 * r, xb + r, yb), BOLA)
    dr.ellipse((xb - r * 0.55, yb - 1.7 * r, xb - r * 0.1, yb - 1.25 * r), aggdraw.Brush((255, 250, 220), 170))
    orden = sorted(range(3), key=lambda v: ys[v])
    for v in orden:
        vaso(dr, xs[v], ys[v], levanta[v])
    dr.flush()


def dibujar(t):
    im = base.copy()
    fase = next((f for f in fases if f[0] <= t < f[1] and f[2] != "mezcla"), None)
    mezcla = next((f for f in fases if f[0] <= t < f[1] and f[2] == "mezcla"), None)
    d = ImageDraw.Draw(im)
    # etiqueta del nivel actual
    nivel_actual = sum(1 for f in fases if f[2] == "intro" and f[0] <= t)
    if 0 < nivel_actual <= 3:
        n, nombre = NIVELES[nivel_actual - 1][:2]
        col = TESTRON["rojo"] if nombre == "ROBOT" else TESTRON["amarillo"]
        texto_centrado(d, W, 300, f"{n} · {nombre}", f_nivel, col)
    if mezcla:
        sw = next(s for s in mezcla[3] if s[0] <= t < s[1]) if any(s[0] <= t < s[1] for s in mezcla[3]) else mezcla[3][-1]
        t0, t1, antes, va, vb = sw
        u = suave((t - t0) / (t1 - t0))
        xs, ys = [0, 0, 0], [PISO] * 3
        for v in range(3):
            ranura = antes[v]
            xs[v] = SLOTS[ranura]
        a, b = antes[va], antes[vb]
        xa, xb = SLOTS[a], SLOTS[b]
        xs[va] = xa + (xb - xa) * u
        xs[vb] = xb + (xa - xb) * u
        ys[va] = PISO - math.sin(math.pi * u) * 90
        ys[vb] = PISO + math.sin(math.pi * u) * 50
        pelota = next(f[3][1] for f in fases if f[2] == "mostrar" and f[0] <= t)
        escena(im, xs, ys, pelota, [0, 0, 0])
        return im
    tipo = fase[2] if fase else "final"
    if tipo == "intro":
        prev = [f for f in fases if f[2] == "revelar" and f[1] <= t]
        if prev:
            pos, pelota, _ = prev[-1][3]
        else:
            pos, pelota = [0, 1, 2], 1
        escena(im, [SLOTS[p] for p in pos], [PISO] * 3, pelota, [0, 0, 0])
        u = (t - fase[0]) / (fase[1] - fase[0])
        al = min(1, u * 5) * min(1, (1 - u) * 5)
        n, nombre = fase[3]
        col = TESTRON["rojo"] if nombre == "ROBOT" else TESTRON["amarillo"]
        return cartel(im, [(n, f_media, TESTRON["blanco"]), (nombre, f_grande, col)], al, 860)
    if tipo == "mostrar":
        pos, pelota = fase[3]
        u = (t - fase[0]) / (fase[1] - fase[0])
        lev = 230 * (suave(u / 0.3) - suave((u - 0.7) / 0.3))
        levanta = [0, 0, 0]
        levanta[pelota] = lev
        escena(im, [SLOTS[p] for p in pos], [PISO] * 3, pelota, levanta)
        return im
    if tipo == "pregunta":
        pos, pelota = fase[3]
        escena(im, [SLOTS[p] for p in pos], [PISO] * 3, pelota, [0, 0, 0])
        u = (t - fase[0]) / (fase[1] - fase[0])
        quedan = math.ceil((1 - u) * 3)
        return cartel(im, [("Where is the ball?", f_media, TESTRON["blanco"]),
                           ("Comment 1, 2 or 3", f_media, TESTRON["amarillo"]),
                           (str(max(1, quedan)), f_grande, TESTRON["rojo"])], min(1, u * 6), 640, 230)
    if tipo == "revelar":
        pos, pelota, resp = fase[3]
        u = (t - fase[0]) / (fase[1] - fase[0])
        lev = 230 * suave(u / 0.25)
        escena(im, [SLOTS[p] for p in pos], [PISO] * 3, pelota, [lev] * 3)
        if u > 0.25:
            dr = ImageDraw.Draw(im)
            x = SLOTS[resp - 1]
            dr.ellipse((x - 90, PISO - 150, x + 90, PISO + 30), outline=TESTRON["amarillo"], width=8)
            texto_centrado(dr, W, 520, f"It was #{resp}", f_grande, TESTRON["amarillo"])
        return im
    # final
    escena(im, SLOTS, [PISO] * 3, 1, [0, 0, 0])
    u = (t - fases[-1][0]) / T_FINAL
    return cartel(im, [("How many did", f_media, TESTRON["blanco"]), ("you get right?", f_media, TESTRON["blanco"]),
                       ("Comment your score /3", f_media, TESTRON["amarillo"])], min(1, u * 5), 760, 240)


# ---------------------------------------------------------------- sonido
pista = Pista(T)
for f in fases:
    if f[2] == "intro":
        pista.poner(silbido(pista.sr, 0.5, 200, 900, 1), f[0], 0.5, 0.35)
        pista.poner(pista.nota(50, 1.0, 0.4, 0.6), f[0] + 0.1, 0.5, 0.3)
    elif f[2] == "mostrar":
        pista.poner(pista.nota(74, 0.4, 0.12), f[0] + 0.3, 0.5, 0.3)
    elif f[2] == "mezcla":
        for k, (t0, t1, antes, va, vb) in enumerate(f[3]):
            pista.poner(silbido(pista.sr, (t1 - t0) * 0.9, 250, 1200, k), t0, 0.3 + 0.4 * (k % 2), 0.4)
            pista.poner(pista.nota(55, 0.08, 0.02, 0.5), t1 - 0.02, 0.5, 0.25)
    elif f[2] == "pregunta":
        for k in range(3):
            tic(pista, f[0] + k * (T_PREGUNTA / 3), fuerte=True)
    elif f[2] == "revelar":
        acierto(pista, f[0] + 0.3)

ejecutar("out/testron_1_follow_the_ball.mp4", T, dibujar, pista)
