#!/usr/bin/env python3
"""Testron: "Beat Maze". Una bola baja por un laberinto vertical cuyas compuertas se
abren y cierran con el beat. Abajo hay 5 salidas. Antes del final: "Which exit?".

    python bolas/laberinto.py --buscar         # busca semillas con recorrido sorpresivo
    python bolas/laberinto.py --semilla 7
    python bolas/laberinto.py --semilla 7 --cuadro 6
"""
import math
import os
import random
import sys

import aggdraw
import numpy as np
from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import TESTRON, Pista, cargar_fuente, cartel, ejecutar, fondo_testron, marca, suave, texto_centrado  # noqa: E402

W, H = 1080, 1920
BPM = float(sys.argv[sys.argv.index("--bpm") + 1]) if "--bpm" in sys.argv else 120   # 107 = tempo de 24K Magic
BEAT = 60 / BPM
COLS = 5
FILAS = 6                       # pisos con compuertas
XC = [180 + 180 * c for c in range(COLS)]
X_IZQ, X_DER = 90, 990
Y0, DY = 600, 120               # piso 0 y separación
Y_SALIDA = Y0 + DY * FILAS
RB = 26
T_PAUSA = 2.2
CIAN, ROSA = (76, 201, 240), (255, 59, 107)


def generar(semilla):
    rng = random.Random(semilla)
    pisos = []
    for r in range(FILAS):
        cols = rng.sample(range(COLS), rng.choice([2, 2, 3]))
        compuertas = {c: (rng.choice([2, 3, 4]), rng.randrange(4)) for c in cols}
        pisos.append((compuertas, rng.choice([-1, 1])))
    return pisos


def abierta(pisos, r, c, b):
    g = pisos[r][0].get(c)
    if g is None:
        return False
    periodo, fase = g
    return (b + fase) % periodo == 0


def recorrido(pisos, c0=2, max_beats=60):
    """Lista de pasos por beat: (beat, tipo, fila, col_desde, col_hasta). tipo: rodar|rebote|caer."""
    r, c, d = 0, c0, pisos[0][1]
    pasos = [(0, "entrar", -1, c0, c0)]
    b = 1
    while b < max_beats:
        if abierta(pisos, r, c, b):
            pasos.append((b, "caer", r, c, c))
            r += 1
            b += 1
            if r == FILAS:
                return pasos, c, b
            d = pisos[r][1]
            continue
        if not (0 <= c + d < COLS):
            d = -d
            pasos.append((b, "rebote", r, c, c))
        else:
            pasos.append((b, "rodar", r, c, c + d))
            c += d
        b += 1
    return pasos, None, b


def buscar(desde=1, cuantas=3000):
    buenas = []
    for s in range(desde, desde + cuantas):
        pisos = generar(s)
        pasos, salida, fin = recorrido(pisos)
        if salida is None or not (34 <= fin <= 42):
            continue
        # la bola llega al último piso lejos de la salida final y cambia de rumbo
        ult = [p for p in pasos if p[2] == FILAS - 1]
        if not ult:
            continue
        c_llega = ult[0][3]
        cambios = sum(1 for p in ult if p[1] == "rebote")
        if abs(c_llega - salida) >= 2 and cambios >= 1:
            buenas.append((s, salida, fin))
            print(f"  semilla {s}: salida {salida + 1}, {fin} beats ({fin * BEAT:.1f}s)", flush=True)
    return buenas


def cargar_musica(sr):
    """Pista externa (p. ej. hecha con ElevenLabs). --bpm-musica la estira a 120 BPM,
    --inicio-musica S recorta el comienzo para que el primer golpe caiga en el beat 0."""
    import subprocess
    ruta = sys.argv[sys.argv.index("--musica") + 1]
    filtros = []
    if "--bpm-musica" in sys.argv:
        bpm = float(sys.argv[sys.argv.index("--bpm-musica") + 1])
        filtros.append(f"atempo={60 / BEAT / bpm:.5f}")
    if "--inicio-musica" in sys.argv:
        ini = float(sys.argv[sys.argv.index("--inicio-musica") + 1])
        filtros.insert(0, f"atrim=start={ini}")
    cmd = ["ffmpeg", "-v", "error", "-i", ruta] + (["-af", ",".join(filtros)] if filtros else []) + \
          ["-f", "f32le", "-ac", "2", "-ar", str(sr), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).astype(float) / max(1e-6, np.abs(a).max())


def poner_musica(pista, m, t_congela, t_pausa, T, vol=0.55):
    """Juego: música normal. Pausa: 'tape stop' (se frena y baja de tono). Después sigue donde iba."""
    sr = pista.sr

    def pegar(seg, tv):
        i = int(tv * sr); j = min(pista.n, i + len(seg))
        if j > i:
            pista.L[i:j] += seg[:j - i, 0] * vol
            pista.R[i:j] += seg[:j - i, 1] * vol

    ic = int(t_congela * sr)
    pegar(m[:ic], 0)
    # tape stop de 0.6 s: la velocidad cae de 1 a 0
    n = int(0.6 * sr); vel = np.linspace(1, 0, n) ** 1.3
    idx = np.clip(ic + np.cumsum(vel).astype(int), 0, len(m) - 1)
    pegar(m[idx] * np.linspace(1, 0.2, n)[:, None], t_congela)
    resto = m[ic:]
    n_resto = int((T - t_congela - t_pausa) * sr)
    resto = resto[:n_resto].copy()
    fade = int(1.2 * sr)
    if len(resto) > fade:
        resto[-fade:] *= np.linspace(1, 0, fade)[:, None]
    pegar(resto, t_congela + t_pausa)


def arranque_funk(pista, saw, ruido):
    """Arranque nuevo: scratch de vinilo + golpe de metales (Dm9) en el primer beat."""
    sr = pista.sr
    n = int(0.22 * sr); t = np.arange(n) / sr
    vaiven = np.sin(2 * np.pi * 7 * t)
    fase = np.cumsum(500 + 900 * vaiven) / sr
    scratch = (np.sin(2 * np.pi * fase) * 0.5 + ruido(0.22, 0.2, 5) * 0.3) * np.abs(vaiven) * np.exp(-t / 0.15)
    pista.poner(scratch, 0.0, 0.5, 0.35)
    for i, m in enumerate([62, 65, 69, 72, 76]):          # D F A C E
        pista.poner(saw(m, 0.35, 0.09, 9), 0.0 + 0.004 * i, 0.3 + 0.1 * i, 0.12)


def main():
    if "--buscar" in sys.argv:
        buscar()
        return
    semilla = 7
    if "--semilla" in sys.argv:
        semilla = int(sys.argv[sys.argv.index("--semilla") + 1])
    pisos = generar(semilla)
    pasos, salida, fin = recorrido(pisos)
    assert salida is not None, "esta semilla no llega al final; usa --buscar"
    b_ultimo = next(p[0] for p in pasos if p[2] == FILAS - 1)   # beat en que entra al último piso
    T_CONGELA = b_ultimo * BEAT + 0.05
    T_JUEGO = fin * BEAT + 0.3
    T = T_JUEGO + T_PAUSA + 3.0

    def tj_de(tv):
        if tv < T_CONGELA:
            return tv, None
        if tv < T_CONGELA + T_PAUSA:
            return T_CONGELA, (tv - T_CONGELA) / T_PAUSA
        return tv - T_PAUSA, None

    def pos_bola(tj):
        b = int(tj / BEAT)
        u = (tj - b * BEAT) / BEAT
        paso = next((p for p in pasos if p[0] == b + 1), None)
        # estado en el beat b: buscar el paso que termina en b+1
        if tj >= fin * BEAT:
            return XC[salida], Y_SALIDA + 70, True
        if paso is None:
            paso = pasos[-1]
        _, tipo, r, c1, c2 = paso
        if tipo == "entrar" or b == 0:
            y = (Y0 - 260) + (260 - RB) * min(1, (tj / BEAT) ** 2)
            return XC[c1], y, False
        ys = Y0 + DY * r - RB
        if tipo == "rodar":
            uu = suave(u)
            return XC[c1] + (XC[c2] - XC[c1]) * uu, ys - 14 * math.sin(math.pi * u), False
        if tipo == "rebote":
            pared = X_IZQ + RB if XC[c1] < W / 2 else X_DER - RB
            k = math.sin(math.pi * u)
            return XC[c1] + (pared - XC[c1]) * k, ys - 10 * k, False
        # caer: aceleración, llega al piso siguiente
        y_fin = (Y0 + DY * (r + 1) - RB) if r + 1 < FILAS else Y_SALIDA + 70
        return XC[c1], ys + (y_fin - ys) * u * u, False

    fondo = fondo_testron(W, H, (W / 2, 1000))
    d0 = ImageDraw.Draw(fondo)
    marca(d0, W)
    texto_centrado(d0, W, 150, "Which exit", cargar_fuente(110), TESTRON["blanco"])
    texto_centrado(d0, W, 275, "will it take?", cargar_fuente(110), TESTRON["amarillo"])
    F_NUM, F_MED, F_GRANDE = cargar_fuente(70), cargar_fuente(62), cargar_fuente(120)
    estela = []

    def dibujar(tv):
        tj, pausa = tj_de(tv)
        b = int(tj / BEAT)
        fb = (tj - b * BEAT) / BEAT
        im = fondo.copy()
        dr = aggdraw.Draw(im)
        if pausa is None and tj < fin * BEAT:
            al = int(55 * max(0, 1 - fb * 3))
            if al:
                dr.rectangle((X_IZQ, Y0 - 60, X_DER, Y_SALIDA + 150), aggdraw.Brush((110, 40, 200), al))
        dr.line((X_IZQ, Y0 - 300, X_IZQ, Y_SALIDA + 150), aggdraw.Pen((200, 200, 230), 8))
        dr.line((X_DER, Y0 - 300, X_DER, Y_SALIDA + 150), aggdraw.Pen((200, 200, 230), 8))
        for r in range(FILAS):
            y = Y0 + DY * r
            compuertas = pisos[r][0]
            # tramos sólidos entre compuertas
            bordes = [X_IZQ]
            for c in sorted(compuertas):
                bordes += [XC[c] - 50, XC[c] + 50]
            bordes.append(X_DER)
            for k in range(0, len(bordes), 2):
                dr.line((bordes[k], y, bordes[k + 1], y), aggdraw.Pen(CIAN, 22, 45))
                dr.line((bordes[k], y, bordes[k + 1], y), aggdraw.Pen((220, 245, 255), 7))
            # flecha de dirección del piso
            dd = pisos[r][1]
            for xa in (X_IZQ + 40, X_DER - 40):
                dr.polygon((xa + 14 * dd, y + 22, xa - 10 * dd, y + 12, xa - 10 * dd, y + 32), aggdraw.Brush((120, 120, 160)))
            for c in compuertas:
                ab = abierta(pisos, r, c, b + 1)     # se abre durante el beat que lleva a b+1
                x = XC[c]
                if ab:
                    apertura = suave(min(1, fb * 4))
                else:
                    era = abierta(pisos, r, c, b)
                    apertura = 1 - suave(min(1, fb * 4)) if era else 0
                hueco = 50 * apertura
                col = TESTRON["amarillo"] if ab else ROSA
                dr.line((x - 50, y, x - hueco, y), aggdraw.Pen(col, 9))
                dr.line((x + hueco, y, x + 50, y), aggdraw.Pen(col, 9))
                if apertura > 0.2:
                    dr.line((x - 50, y, x + 50, y), aggdraw.Pen(TESTRON["amarillo"], 30, int(60 * apertura)))
        # salidas
        for c in range(COLS + 1):
            xx = X_IZQ + (X_DER - X_IZQ) * c / COLS
            dr.line((xx, Y_SALIDA, xx, Y_SALIDA + 150), aggdraw.Pen((200, 200, 230), 6))
        dr.line((X_IZQ, Y_SALIDA + 150, X_DER, Y_SALIDA + 150), aggdraw.Pen((200, 200, 230), 8))
        x, y, dentro = pos_bola(tj)
        gano = tj >= fin * BEAT
        if gano:
            u = min(1, (tj - fin * BEAT) / 0.4)
            xx0 = X_IZQ + (X_DER - X_IZQ) * salida / COLS
            dr.rectangle((xx0 + 4, Y_SALIDA, xx0 + (X_DER - X_IZQ) / COLS - 4, Y_SALIDA + 146),
                         aggdraw.Brush(TESTRON["amarillo"], int(150 * u)))
        estela.append((tv, x, y))
        while estela and tv - estela[0][0] > 0.15:
            estela.pop(0)
        for (te, ex, ey) in estela[:-1]:
            a = int(120 * (1 - (tv - te) / 0.15))
            dr.ellipse((ex - RB * 0.8, ey - RB * 0.8, ex + RB * 0.8, ey + RB * 0.8), aggdraw.Brush(TESTRON["amarillo"], max(0, a)))
        dr.ellipse((x - RB, y - RB, x + RB, y + RB), aggdraw.Brush(TESTRON["amarillo"]), aggdraw.Pen((60, 40, 0), 4))
        dr.ellipse((x - RB * 0.5, y - RB * 0.6, x - RB * 0.05, y - RB * 0.15), aggdraw.Brush((255, 255, 240), 170))
        dr.flush()
        d = ImageDraw.Draw(im)
        for c in range(COLS):
            col = (10, 10, 20) if gano and c == salida else TESTRON["blanco"]
            bb = d.textbbox((0, 0), str(c + 1), font=F_NUM)
            d.text((XC[c] - (bb[2] - bb[0]) / 2 - bb[0], Y_SALIDA + 75 - (bb[3] - bb[1]) / 2 - bb[1]), str(c + 1),
                   font=F_NUM, fill=col)
        if pausa is not None:
            im = cartel(im, [("Which exit?", F_GRANDE, TESTRON["amarillo"]), ("Comment 1, 2, 3, 4 or 5", F_MED, TESTRON["blanco"])],
                        min(1, pausa * 6), 1690, 140)
        if gano and tj > fin * BEAT + 0.4:
            al = suave((tj - fin * BEAT - 0.4) / 0.3)
            im = cartel(im, [(f"EXIT {salida + 1}!", F_GRANDE, TESTRON["amarillo"]), ("Did you call it?", F_MED, TESTRON["blanco"])],
                        al, 1690, 140)
        return im

    # ---------------------------------------------------------------- música
    pista = Pista(T)
    sr = pista.sr

    def a_video(tj):
        return tj if tj < T_CONGELA else tj + T_PAUSA

    def kick():
        n = int(0.3 * sr); t = np.arange(n) / sr
        return np.sin(2 * np.pi * np.cumsum(45 + 140 * np.exp(-t / 0.025)) / sr) * np.exp(-t / 0.11)

    def ruido(dur, dec, seed):
        n = int(dur * sr); t = np.arange(n) / sr
        return np.diff(np.random.default_rng(seed).standard_normal(n), prepend=0) * np.exp(-t / dec)

    def saw(midi, dur, dec, brillo=6):
        f = 440 * 2 ** ((midi - 69) / 12)
        n = int(dur * sr); t = np.arange(n) / sr
        return sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, brillo)) * np.minimum(1, t / 0.004) * np.exp(-t / dec)

    KICK, HAT, CLAP, CLICK = kick(), ruido(0.05, 0.012, 1), ruido(0.2, 0.05, 2), ruido(0.03, 0.006, 3)
    ACORDES = [(50, [0, 3, 7]), (46, [0, 4, 7]), (53, [0, 4, 7]), (48, [0, 4, 7])]   # Dm Bb F C
    musica = cargar_musica(sr) if "--musica" in sys.argv else None
    sin_musica = "--sin-musica" in sys.argv   # solo efectos: la canción se agrega en la app de Shorts
    for b in range(fin + 1 if musica is None and not sin_musica else 0):
        tb = b * BEAT
        raiz, tri = ACORDES[(b // 4) % 4]
        tv = a_video(tb)
        pista.poner(KICK, tv, 0.5, 0.8)
        if b % 2 == 1:
            pista.poner(CLAP, tv, 0.5, 0.22)
        for e in range(2):
            pista.poner(HAT, tv + e * BEAT / 2 + BEAT / 4, 0.6, 0.1)
            pista.poner(saw(raiz - 12, BEAT / 2 * 0.9, 0.12, 5), tv + e * BEAT / 2, 0.5, 0.3)
        for s in range(4):
            nota = raiz + 12 + tri[(b * 4 + s) % 3] + (12 if s == 3 else 0)
            pista.poner(saw(nota, 0.13, 0.05), tv + s * BEAT / 4, 0.35 + 0.3 * (s % 2), 0.1)
    if musica is not None:
        poner_musica(pista, musica, T_CONGELA, T_PAUSA, T)
    if not sin_musica:
        arranque_funk(pista, saw, ruido)
    # sonidos del recorrido
    for b, tipo, r, c1, c2 in pasos:
        tv = a_video(b * BEAT)
        pan = 0.15 + 0.7 * c2 / (COLS - 1)
        if tipo == "caer":
            pista.poner(saw(72 + 2 * r, 0.4, 0.12, 3), tv, pan, 0.3)
            pista.poner(CLICK, tv, pan, 0.4)
        elif tipo == "rebote":
            pista.poner(saw(43, 0.15, 0.04, 8), tv + BEAT / 2, pan, 0.35)
        elif tipo == "rodar":
            pista.poner(saw(84, 0.05, 0.015, 2), tv, pan, 0.06)
    # pausa: tono que sube
    n = int(T_PAUSA * sr); tt = np.arange(n) / sr
    tono = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (tt / T_PAUSA)) / sr) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    pista.poner(tono * np.minimum(1, tt / 0.05), T_CONGELA, 0.5, 0.16)
    tf = a_video(fin * BEAT)
    for i, m in enumerate([62, 66, 69, 74, 78]):
        pista.poner(saw(m, 1.0, 0.35, 5), tf + 0.06 * i, 0.5, 0.18)
    ejecutar(f"out/testron_beat_maze_{semilla}" + ("_sin_musica" if sin_musica else "") + (f"_{BPM:g}bpm" if BPM != 120 else "") + ".mp4", T, dibujar, pista)


if __name__ == "__main__":
    main()
