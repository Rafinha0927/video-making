#!/usr/bin/env python3
"""Testron: "Ball race". Cuatro bolas bajan por rampas con aspas que giran. ¿Cuál gana?

    python bolas/carrera.py --buscar        # busca la semilla con el final más reñido
    python bolas/carrera.py --semilla 12    # renderiza esa carrera
    python bolas/carrera.py --semilla 12 --cuadro 10
"""
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (TESTRON, Pista, acierto, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, silbido, texto_centrado, tic)

W, H, FPS = 1080, 1920, 60
X0, X1 = 100, 980
META_Y = 1690
R = 24
NOMBRES = ["YELLOW", "PINK", "BLUE", "GREEN"]
COLORES = [TESTRON["paleta"][i] for i in range(4)]
G = 1400.0

# rampas estáticas (x1, y1, x2, y2)
RAMPAS, ASPAS = [], []
y = 470
for j in range(7):
    caida = 100
    if j % 2 == 0:
        RAMPAS.append((X0, y, X1 - 150, y + caida))
    else:
        RAMPAS.append((X1, y, X0 + 150, y + caida))
    # aspa a media rampa, rozando la cabeza de las bolas
    xa = 540 + (60 if j % 2 == 0 else -60)
    x1, y1, x2, y2 = RAMPAS[-1]
    ya = y1 + (y2 - y1) * (xa - x1) / (x2 - x1)
    ASPAS.append((xa, ya - 92, -1 if j % 2 == 0 else 1))   # empuja cuesta abajo
    y += 180
PAREDES = [(X0, 300, X0, META_Y + 60), (X1, 300, X1, META_Y + 60)]
LARGO_ASPA = 52
W_ASPA = 2 * math.pi * 0.7


def segmentos_aspas(t):
    segs = []
    for k, (cx, cy, sg) in enumerate(ASPAS):
        a = sg * W_ASPA * t + k * 0.9
        dx, dy = math.cos(a) * LARGO_ASPA, math.sin(a) * LARGO_ASPA
        segs.append(((cx - dx, cy - dy, cx + dx, cy + dy), (cx, cy), sg * W_ASPA))
        segs.append(((cx + dy, cy - dx, cx - dy, cy + dx), (cx, cy), sg * W_ASPA))
    return segs


def simular(semilla, t_max=40.0, sub=6):
    rng = np.random.default_rng(semilla)
    p = np.array([[150 + 52 * i + rng.uniform(-3, 3), 420.0] for i in range(4)])
    rng.shuffle(p[:, 0])
    v = np.zeros((4, 2))
    llegada = [None] * 4
    estados, eventos = [], []
    dt = 1 / FPS / sub
    est = [(s, None, 0.0) for s in RAMPAS + PAREDES]
    for f in range(int(t_max * FPS)):
        for s in range(sub):
            t = (f * sub + s) * dt
            activos = np.array([llegada[i] is None for i in range(4)])
            v[activos, 1] += G * dt
            v[activos] *= 0.9995
            p[activos] += v[activos] * dt
            todos = est + [(sg, c, w) for sg, c, w in segmentos_aspas(t)]
            for i in range(4):
                if not activos[i]:
                    continue
                for (x1, y1, x2, y2), c, w in todos:
                    a, b = np.array([x1, y1]), np.array([x2, y2])
                    ab = b - a
                    k = np.clip((p[i] - a) @ ab / (ab @ ab), 0, 1)
                    q = a + k * ab
                    d = p[i] - q
                    dist = math.hypot(*d)
                    th = 7
                    if dist < R + th:
                        n = d / max(dist, 1e-6)
                        p[i] = q + n * (R + th)
                        vs = np.zeros(2) if c is None else w * np.array([-(q[1] - c[1]), q[0] - c[0]])
                        vr = v[i] - vs
                        vn = vr @ n
                        if vn < 0:
                            e = 0.25 if c is None else 0.9
                            tang = vr - vn * n
                            v[i] = vs + tang * (0.9999 if c is None else 1.0) - e * vn * n
                            if -vn > 250:
                                eventos.append((t, "aspa" if c is not None else "golpe", i, min(1, -vn / 1200)))
            # bola contra bola
            for i in range(4):
                for j in range(i + 1, 4):
                    if not (activos[i] and activos[j]):
                        continue
                    d = p[j] - p[i]
                    dist = math.hypot(*d)
                    if dist < 2 * R and dist > 1e-6:
                        n = d / dist
                        corr = (2 * R - dist) / 2 * n
                        p[i] -= corr; p[j] += corr
                        vn = (v[j] - v[i]) @ n
                        if vn < 0:
                            v[i] += 0.9 * vn * n; v[j] -= 0.9 * vn * n
                            eventos.append((t, "choque", i, min(1, -vn / 800)))
            for i in range(4):
                if llegada[i] is None and p[i, 1] > META_Y:
                    llegada[i] = t
                    eventos.append((t, "meta", i, 1))
        estados.append((p.copy(), list(llegada)))
        if all(x is not None for x in llegada):
            break
    return estados, eventos, llegada


def buscar(desde=1, cuantas=60):
    mejor = None
    for s in range(desde, desde + cuantas):
        _, _, ll = simular(s)
        if any(x is None for x in ll):
            continue
        orden = sorted(ll)
        margen = orden[1] - orden[0]
        if 14 <= orden[0] <= 30 and (mejor is None or margen < mejor[0]):
            mejor = (margen, s, orden[0])
            print(f"  semilla {s}: gana en {orden[0]:.1f}s, margen {margen:.2f}s", flush=True)
    return mejor


def main():
    if "--buscar" in sys.argv:
        m = buscar()
        print("Mejor:", m)
        return
    semilla = 1
    if "--semilla" in sys.argv:
        semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
    estados, eventos, llegada = simular(semilla)
    orden = sorted(range(4), key=lambda i: llegada[i] if llegada[i] is not None else 1e9)
    ganador = orden[0]
    T_ELEGIR, T_CUENTA = 2.6, 2.4
    t0 = T_ELEGIR + T_CUENTA
    t_gana = t0 + llegada[ganador]
    T = t_gana + 3.6

    fondo = fondo_testron(W, H)
    d0 = ImageDraw.Draw(fondo)
    marca(d0, W)
    texto_centrado(d0, W, 150, "Ball race", cargar_fuente(104), TESTRON["blanco"])
    dr0 = aggdraw.Draw(fondo)
    pen = aggdraw.Pen((225, 225, 240), 14)
    for x1, y1, x2, y2 in RAMPAS + PAREDES:
        dr0.line((x1, y1, x2, y2), pen)
    for x in range(X0, X1, 40):
        dr0.rectangle((x, META_Y + 20, x + 20, META_Y + 40), aggdraw.Brush((255, 255, 255)))
        dr0.rectangle((x + 20, META_Y + 40, x + 40, META_Y + 60), aggdraw.Brush((255, 255, 255)))
    for cx, cy, _ in ASPAS:
        dr0.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), aggdraw.Brush(TESTRON["rojo"]))
    dr0.flush()
    f_media, f_grande, f_cuenta, f_chica = cargar_fuente(62), cargar_fuente(120), cargar_fuente(260), cargar_fuente(40)
    pen_aspa = aggdraw.Pen(TESTRON["rojo"], 12)

    def bolas(dr, p, marcar=None):
        for i in range(4):
            x, y = p[i]
            dr.ellipse((x - R, y - R, x + R, y + R), aggdraw.Brush(COLORES[i]))
            dr.ellipse((x - R * 0.55, y - R * 0.6, x - R * 0.1, y - R * 0.15), aggdraw.Brush((255, 255, 255), 150))
            if marcar == i:
                dr.ellipse((x - R - 10, y - R - 10, x + R + 10, y + R + 10), aggdraw.Pen((255, 255, 255), 5))

    def dibujar(t):
        im = fondo.copy()
        tc = max(0.0, t - t0)
        f = min(len(estados) - 1, int(tc * FPS))
        p, ll = estados[f]
        dr = aggdraw.Draw(im)
        for sg, _, _ in segmentos_aspas(tc):
            dr.line(sg, pen_aspa)
        # líder = la más avanzada en el recorrido (más abajo)
        lider = max(range(4), key=lambda i: (ll[i] is not None, -(ll[i] or 0), p[i][1]))
        bolas(dr, p, lider if t >= t0 else None)
        dr.flush()
        d = ImageDraw.Draw(im)
        # clasificación en vivo
        if t >= t0:
            rank = sorted(range(4), key=lambda i: (ll[i] is None, ll[i] or 0, -p[i][1]))
            x = 250
            for pos, i in enumerate(rank):
                d.ellipse((x - 26, 1800 - 26, x + 26, 1800 + 26), fill=COLORES[i])
                d.text((x - 10, 1786), str(pos + 1), font=f_chica, fill=(10, 10, 20))
                x += 193
        if t < T_ELEGIR:
            u = t / T_ELEGIR
            im = cartel(im, [("Pick your color!", f_grande, TESTRON["amarillo"]),
                             ("YELLOW · PINK · BLUE · GREEN", f_media, TESTRON["blanco"])], min(1, u * 5), 1100, 190)
            return im
        if t < t0:
            n = 3 - int((t - T_ELEGIR) / (T_CUENTA / 3))
            u = ((t - T_ELEGIR) % (T_CUENTA / 3)) / (T_CUENTA / 3)
            col = TESTRON["rojo"] if n > 1 else TESTRON["amarillo"]
            texto_centrado(d, W, 900, str(max(1, n)), f_cuenta, (*col,))
            return im
        if tc < 0.6:
            texto_centrado(d, W, 900, "GO!", f_cuenta, TESTRON["amarillo"])
        if t >= t_gana + 0.3:
            u = (t - t_gana - 0.3) / 0.4
            im = cartel(im, [(f"{NOMBRES[ganador]} WINS!", f_grande, COLORES[ganador]),
                             ("Did your color win?", f_media, TESTRON["blanco"])], min(1, u), 1100, 200)
        return im

    pista = Pista(T)
    for k in range(3):
        pista.poner(pista.nota(62, 0.3, 0.1), T_ELEGIR + k * T_CUENTA / 3, 0.5, 0.4)
    pista.poner(pista.nota(74, 0.6, 0.2), t0, 0.5, 0.5)
    pista.poner(silbido(pista.sr, 0.8, 200, 1500, 2), T_ELEGIR - 0.6, 0.5, 0.25)
    usados = {}
    for t, tipo, i, fuerza in eventos:
        tv = t0 + t
        if tv > t_gana + 0.5:
            continue
        clave = (tipo, int(tv * 20))
        if usados.get(clave):
            continue
        usados[clave] = True
        pan = 0.2 + 0.2 * i
        if tipo == "aspa":
            pista.poner(pista.nota(67 + 2 * i, 0.15, 0.04, 0.2), tv, pan, 0.25 * fuerza + 0.05)
        elif tipo == "golpe":
            pista.poner(pista.nota(43 + i, 0.12, 0.03, 0.7), tv, pan, 0.2 * fuerza)
        elif tipo == "choque":
            pista.poner(pista.nota(79, 0.06, 0.015, 0.0), tv, pan, 0.2 * fuerza)
        elif tipo == "meta" and i == ganador:
            acierto(pista, tv)
    for s in range(int(t_gana - t0)):
        if s > 0 and s % 2 == 0:
            tic(pista, t0 + s)
    ejecutar(f"out/testron_4_ball_race_{semilla}.mp4", T, dibujar, pista)


if __name__ == "__main__":
    main()
