#!/usr/bin/env python3
"""Testron: "Will it escape? Level 2". Tres anillos que giran en sentidos opuestos,
cada uno con su abertura. Cada anillo que la pelota atraviesa se rompe.

    python bolas/anillos.py --buscar         # semilla con el último escape cerca del final
    python bolas/anillos.py --semilla 7
    python bolas/anillos.py --semilla 7 --cuadro 20
"""
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (ESCALAS, TESTRON, Pista, cargar_fuente, cartel, ejecutar, fondo_testron,  # noqa: E402
                   marca, suave, texto_centrado, tic)
from escapa import sintetizar_uhh  # noqa: E402

W, H, FPS = 1080, 1920, 60
C = np.array([540.0, 1040.0])
ANILLOS = [  # radio, abertura (grados), vueltas por segundo, color
    (170, 34, 0.32, TESTRON["amarillo"]),
    (290, 24, -0.24, TESTRON["rojo"]),
    (410, 17, 0.17, (255, 255, 255)),
]
TH = 7
R_BOLA = 22
LIMITE = 40
G, IMPULSO = 1300.0, 900.0


def simular(semilla, t_max, sub=8):
    rng = np.random.default_rng(semilla)
    dt = 1 / FPS / sub
    ang0 = [rng.uniform(0, 2 * math.pi) for _ in ANILLOS]
    p = C + np.array([rng.uniform(-30, 30), rng.uniform(-30, 30)])
    v = np.array([rng.uniform(-400, 400), rng.uniform(-300, 0)])
    k = 0
    roto = [None] * len(ANILLOS)
    estados, eventos = [], []
    for f in range(int(t_max * FPS)):
        for s in range(sub):
            t = (f * sub + s) * dt
            v[1] += G * dt
            p += v * dt
            if k >= len(ANILLOS):
                continue
            R, ab, vps, _ = ANILLOS[k]
            w = 2 * math.pi * vps
            ang = ang0[k] + w * t
            medio = math.radians(ab) / 2
            d = p - C
            dist = math.hypot(*d)
            if dist > R + TH + R_BOLA:
                roto[k] = t
                eventos.append((t, "rompe", k))
                k += 1
                continue
            dphi = (math.atan2(d[1], d[0]) - ang + math.pi) % (2 * math.pi) - math.pi
            for sg in (-1, 1):
                a = ang + sg * medio
                E = C + R * np.array([math.cos(a), math.sin(a)])
                dE = p - E
                de = math.hypot(*dE)
                if de < R_BOLA + TH:
                    n = dE / max(de, 1e-6)
                    p[:] = E + n * (R_BOLA + TH)
                    vs = w * np.array([-(E - C)[1], (E - C)[0]])
                    vn = (v - vs) @ n
                    if vn < 0:
                        v -= 2 * vn * n
                        eventos.append((t, "casi", k))
            if abs(dphi) >= medio and R - TH - R_BOLA < dist < R + TH:
                n = d / dist
                p[:] = C + n * (R - TH - R_BOLA)
                vn = v @ n
                if vn > 0:
                    v -= 2 * vn * n
                    v -= max(0, IMPULSO + v @ n) * n
                    tang = np.array([-n[1], n[0]])
                    v += tang * rng.normal(0, 0.12) * np.linalg.norm(v)
                    eventos.append((t, "rebote", k))
        estados.append((p.copy(), k))
    return estados, eventos, roto, ang0


def buscar(desde=1, cuantas=300):
    mejor = None
    for s in range(desde, desde + cuantas):
        _, ev, roto, _ = simular(s, LIMITE)
        if roto[-1] is None or not (LIMITE - 8 <= roto[-1] <= LIMITE - 1):
            continue
        casi = sum(1 for e in ev if e[1] == "casi")
        if mejor is None or casi > mejor[0]:
            mejor = (casi, s, roto)
            print(f"  semilla {s}: rompe {['%.1f' % r for r in roto]}, casi={casi}", flush=True)
    return mejor


def main():
    if "--buscar" in sys.argv:
        print("Mejor:", buscar())
        return
    semilla = 1
    if "--semilla" in sys.argv:
        semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
    estados, eventos, roto, ang0 = simular(semilla, LIMITE + 3)
    sale = roto[-1] is not None and roto[-1] <= LIMITE
    t_fin = roto[-1] if sale else LIMITE
    PAUSA, DESPUES, BUCLE = 1.2, 3.0, 0.8
    t_congela = max(0.5, t_fin - (0.08 if sale else 1.2))
    T = t_fin + DESPUES + PAUSA + BUCLE

    def tj_de(tv):
        if tv < t_congela:
            return tv, None
        if tv < t_congela + PAUSA:
            return t_congela, (tv - t_congela) / PAUSA
        return tv - PAUSA, None

    fondo = fondo_testron(W, H, tuple(C))
    d0 = ImageDraw.Draw(fondo)
    marca(d0, W)
    texto_centrado(d0, W, 150, "Will it escape? Level 2", cargar_fuente(92), TESTRON["blanco"])
    f_reloj, f_info = cargar_fuente(140), cargar_fuente(52)
    f_grande, f_media = cargar_fuente(120), cargar_fuente(62)
    casi_t = [e[0] for e in eventos if e[1] == "casi"]
    rng = np.random.default_rng(3)
    piezas = {}
    primer = {}

    def dibujar(tv):
        tj, pausa = tj_de(min(tv, T - BUCLE))
        f = min(len(estados) - 1, int(tj * FPS))
        if not sale:
            f = min(f, int(LIMITE * FPS) - 1)
        p, k = estados[f]
        im = fondo.copy()
        dr = aggdraw.Draw(im)
        for i, (R, ab, vps, col) in enumerate(ANILLOS):
            ang = ang0[i] + 2 * math.pi * vps * min(tj, t_fin if not sale else tj)
            medio = math.radians(ab) / 2
            if roto[i] is not None and tj > roto[i]:
                tr = tj - roto[i]
                if i not in piezas:
                    lst = []
                    for j in range(36):
                        aa = ang + medio + (2 * math.pi - 2 * medio) * (j + 0.5) / 36
                        dirv = np.array([math.cos(aa), math.sin(aa)])
                        lst.append((C + R * dirv, dirv * rng.uniform(250, 800) + rng.normal(0, 120, 2), aa))
                    piezas[i] = lst
                al = int(255 * max(0, 1 - tr / 1.6))
                if al > 0:
                    largo = R * (2 * math.pi - 2 * medio) / 36 * 0.45
                    for pos, vel, aa in piezas[i]:
                        q = pos + vel * tr + np.array([0, 450 * tr ** 2])
                        dx, dy = -math.sin(aa) * largo, math.cos(aa) * largo
                        dr.line((q[0] - dx, q[1] - dy, q[0] + dx, q[1] + dy), aggdraw.Pen(col, 2 * TH, al))
                continue
            pts = []
            for j in range(97):
                a = ang + medio + (2 * math.pi - 2 * medio) * j / 96
                pts += [C[0] + R * math.cos(a), C[1] + R * math.sin(a)]
            dr.line(pts, aggdraw.Pen(col, 2 * TH + 14, 45))
            dr.line(pts, aggdraw.Pen(col, 2 * TH))
            for a in (ang + medio, ang - medio):
                x, y = C[0] + R * math.cos(a), C[1] + R * math.sin(a)
                dr.ellipse((x - 11, y - 11, x + 11, y + 11), aggdraw.Brush(TESTRON["rojo"]))
        x, y = p
        for j in range(5, 0, -1):
            q = estados[max(0, f - 2 * j)][0]
            dr.ellipse((q[0] - R_BOLA, q[1] - R_BOLA, q[0] + R_BOLA, q[1] + R_BOLA),
                       aggdraw.Brush((255, 255, 255), 14 * (6 - j)))
        dr.ellipse((x - R_BOLA, y - R_BOLA, x + R_BOLA, y + R_BOLA), aggdraw.Brush((255, 255, 255)))
        dr.flush()
        d = ImageDraw.Draw(im)
        reloj = max(0.0, LIMITE - min(tj, t_fin))
        texto_centrado(d, W, 270, f"{reloj:0.1f}", f_reloj, TESTRON["rojo"] if reloj <= 5 else TESTRON["amarillo"])
        quedan = sum(1 for r in roto if r is None or r > tj)
        texto_centrado(d, W, C[1] + 470, f"Rings left: {quedan}/3", f_info, TESTRON["blanco"])
        if any(0 <= tj - t < 0.25 for t in casi_t if t <= t_fin):
            texto_centrado(d, W, C[1] + 550, "SO CLOSE!", f_media, TESTRON["rojo"])
        if pausa is not None:
            im = cartel(im, [("Will it get out?", f_grande, TESTRON["amarillo"]),
                             ("Comment YES or NO", f_media, TESTRON["blanco"])], min(1, pausa * 5), 330)
        tras = tj - t_fin
        if tras > 0.15:
            al = suave((tras - 0.15) / 0.3)
            if sale:
                lineas = [("ESCAPED!", f_grande, TESTRON["amarillo"]), (f"in {t_fin:0.1f}s", f_media, (255, 255, 255))]
            else:
                lineas = [("TRAPPED!", f_grande, TESTRON["rojo"]), (f"{3 - quedan}/3 rings broken", f_media, (255, 255, 255))]
            tb = tv - (T - BUCLE)
            if tb > 0:
                al *= 1 - suave(tb / (BUCLE * 0.6))
            im = cartel(im, lineas, al, C[1])
        if tv == 0:
            primer["im"] = im.copy()
        tb = tv - (T - BUCLE)
        if tb > 0:
            if "im" not in primer:
                primer["im"] = dibujar(0)
            from PIL import Image
            im = Image.blend(im, primer["im"], suave(tb / BUCLE))
        return im

    def a_video(t):
        return t if t < t_congela else t + PAUSA

    pista = Pista(T)
    esc = ESCALAS["menor"]
    uhh = sintetizar_uhh(pista.sr)
    ultimo_uh, n_reb = -9, 0
    for t, tipo, k in eventos:
        if t > t_fin + 0.01:
            continue
        tv = a_video(t)
        if tipo == "rebote":
            g = n_reb % (len(esc) * 2)
            n_reb += 1
            m = 57 + 7 * k + 12 * (g // len(esc)) + esc[g % len(esc)]
            pista.poner(pista.nota(m, 0.5, 0.15), tv, p_x(t, estados), 0.35)
        elif tipo == "casi" and tv - ultimo_uh > 0.9:
            pista.poner(uhh, tv + 0.05, 0.5, 0.55)
            ultimo_uh = tv
        elif tipo == "rompe":
            ruido = np.random.default_rng(k).standard_normal(int(0.5 * pista.sr))
            ruido *= np.exp(-np.arange(len(ruido)) / pista.sr / 0.1)
            pista.poner(ruido, tv, 0.5, 0.35)
            for j, st in enumerate([0, 7, 12]):
                pista.poner(pista.nota(57 + 5 * k + st, 0.8, 0.3), tv + 0.06 * j, 0.5, 0.25)
    for s in range(1, int(t_fin) + 1):
        tic(pista, a_video(s), fuerte=LIMITE - s <= 5)
    tt = np.arange(int(PAUSA * pista.sr)) / pista.sr
    f0 = 220
    tono = (np.sin(2 * np.pi * f0 * tt) + np.sin(2 * np.pi * f0 * 1.5 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    pista.poner(tono * np.minimum(1, tt / 0.05), t_congela, 0.5, 0.15)
    if not sale:
        for j, st in enumerate([0, -1, -5]):
            pista.poner(pista.nota(38 + st, 0.9, 0.3, 0.6), a_video(t_fin) + 0.18 * j, 0.5, 0.35)
    ejecutar(f"out/testron_5_escape_level2_{semilla}.mp4", T, dibujar, pista)


def p_x(t, estados):
    return float(estados[min(len(estados) - 1, int(t * FPS))][0][0] / W)


if __name__ == "__main__":
    main()
