#!/usr/bin/env python3
"""Minijuego "¿Escapará?": una pelota dentro de un anillo que gira con una abertura.

Cada rebote hace la pelota un poco más grande, así que cada vez le cuesta más salir.
Antes del desenlace el video se congela con "¿Sale o no?" para que la gente apueste.
Si sale, el anillo explota; si no, "¡ATRAPADA!". Termina en bucle.

Uso:
    python bolas/escapa.py --buscar sale        # busca una semilla con escape al final
    python bolas/escapa.py --buscar atrapada    # busca una semilla donde no sale
    python bolas/escapa.py --semilla 42         # renderiza esa semilla
    python bolas/escapa.py --semilla 42 --cuadro 12   # imagen fija del segundo 12
    python bolas/escapa.py bolas/configs/escapa.json --semilla 42
"""
import argparse
import json
import math
import os
import sys

import aggdraw
import numpy as np
from PIL import Image, ImageDraw

_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
from comun import ESCALAS, Pista, Video, cargar_fuente, hex_rgb, suave, texto_centrado  # noqa: E402

DEFECTO = {
    "titulo": "Will it escape in {limite}s?",
    "texto_pausa": "Will it get out?",
    "texto_pausa2": "Comment YES or NO",
    "texto_sale": "ESCAPED!",
    "texto_atrapada": "TRAPPED!",
    "salida": "out/escapa_{semilla}.mp4",
    "ancho": 1080, "alto": 1920, "fps": 60,
    "limite": 30,              # segundos del reto (temporizador)
    "pausa": 1.2,              # segundos congelados antes del desenlace
    "duracion_final": 3.0,     # segundos después del desenlace
    "duracion_bucle": 0.8,     # fundido de vuelta al primer cuadro
    "semilla": 1,
    "radio_anillo": 400, "centro_y": 1040, "grosor_anillo": 14,
    "abertura_grados": 34,
    "vueltas_por_segundo": 0.22, "sentido": 1,
    "radio_inicial": 20, "crece_por_rebote": 0.55, "radio_max": 90,
    "gravedad": 1300.0, "impulso_pared": 1150.0, "azar_rebote": 0.12,
    "subpasos": 10,
    "fondo": ["#0a0c18", "#1b1236"],
    "color_anillo": "#ffffff", "color_borde_abertura": "#ff3b6b",
    "color_bola": "#ffd60a", "color_texto": "#ffffff", "color_acento": "#ffd60a",
    "color_peligro": "#ff3b6b",
    "escala": "pentatonica", "nota_base": 62, "volumen": 0.8,
}


# ---------------------------------------------------------------- simulación

def simular(c, semilla, t_max):
    """Simula la partida. Devuelve estados por cuadro y eventos."""
    rng = np.random.default_rng(semilla)
    fps, sub = c["fps"], c["subpasos"]
    dt = 1 / fps / sub
    C = np.array([c["ancho"] / 2, c["centro_y"]], float)
    R = float(c["radio_anillo"])
    th = c["grosor_anillo"] / 2
    medio = math.radians(c["abertura_grados"]) / 2
    w = 2 * math.pi * c["vueltas_por_segundo"] * c["sentido"]
    ang0 = -math.pi / 2 + rng.uniform(-1, 1) * 1.2   # la abertura arranca cerca de arriba
    p = C + np.array([rng.uniform(-60, 60), rng.uniform(-40, 60)])
    v = np.array([rng.uniform(-500, 500), rng.uniform(-200, 100)])
    r = float(c["radio_inicial"])
    estados, eventos = [], []
    rebotes, casi = 0, 0
    t_escape = None
    en_abertura = False
    nf = int(t_max * fps)
    for f in range(nf):
        for s in range(sub):
            t = (f * sub + s) * dt
            ang = ang0 + w * t
            v[1] += c["gravedad"] * dt
            p += v * dt
            d = p - C
            dist = math.hypot(*d)
            if t_escape is None and dist > R + th + r:
                t_escape = t
                eventos.append((t, "escape", p[0] / c["ancho"], rebotes))
            if t_escape is not None:
                continue
            phi = math.atan2(d[1], d[0])
            dphi = (phi - ang + math.pi) % (2 * math.pi) - math.pi
            dentro_hueco = abs(dphi) < medio
            # bordes de la abertura: dos puntos redondos
            for sg in (-1, 1):
                a = ang + sg * medio
                E = C + R * np.array([math.cos(a), math.sin(a)])
                dE = p - E
                de = math.hypot(*dE)
                if de < r + th:
                    n = dE / max(de, 1e-6)
                    p[:] = E + n * (r + th)
                    vs = w * np.array([-(E - C)[1], (E - C)[0]])
                    vn = (v - vs) @ n
                    if vn < 0:
                        v -= 2 * vn * n
                        casi += 1
                        eventos.append((t, "casi", p[0] / c["ancho"], casi))
            if not dentro_hueco and dist > R - th - r and dist < R + th:
                n = d / dist
                p[:] = C + n * (R - th - r)
                vn = v @ n
                if vn > 0:
                    v -= 2 * vn * n
                    vn2 = v @ n
                    falta = max(0, c["impulso_pared"] + vn2)
                    v -= falta * n
                    # un poco de azar para que cada semilla sea distinta
                    tang = np.array([-n[1], n[0]])
                    v += tang * rng.normal(0, c["azar_rebote"]) * np.linalg.norm(v)
                    rebotes += 1
                    r = min(c["radio_max"], r + c["crece_por_rebote"])
                    eventos.append((t, "rebote", p[0] / c["ancho"], rebotes))
            # pasó por el hueco sin salir = casi
            if dentro_hueco and dist > R - th - r:
                en_abertura = True
            elif en_abertura and dist < R - th - r - 4:
                en_abertura = False
        estados.append((p.copy(), r, ang0 + w * (f + 1) / fps, rebotes, casi))
    return estados, eventos, t_escape, (C, R, th, medio)


def buscar(c, tipo, desde=1, cuantas=400):
    lim = c["limite"]
    mejor = None
    for s in range(desde, desde + cuantas):
        _, ev, te, _ = simular(c, s, lim)
        casi = sum(1 for e in ev if e[1] == "casi")
        if tipo == "sale" and te is not None and lim - 6 <= te <= lim - 0.8:
            puntos = casi + te
        elif tipo == "atrapada" and te is None:
            puntos = casi
        else:
            continue
        if mejor is None or puntos > mejor[0]:
            mejor = (puntos, s, te, casi)
            print(f"  semilla {s}: escape={te}, casi={casi}", flush=True)
    return mejor


# ---------------------------------------------------------------- dibujo

class Pintor:
    def __init__(self, c, geo):
        self.c = c
        self.C, self.R, self.th, self.medio = geo
        W, H = c["ancho"], c["alto"]
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        c1 = np.array(hex_rgb(c["fondo"][0]), np.float32)
        c2 = np.array(hex_rgb(c["fondo"][1]), np.float32)
        d = np.sqrt((x - self.C[0]) ** 2 + (y - self.C[1]) ** 2) / (H * 0.7)
        k = np.clip(1 - d, 0, 1)[..., None]
        self.base = Image.fromarray((c1 * (1 - k) + c2 * k).astype(np.uint8), "RGB")
        self.f_titulo = self._ajustar(c["titulo"], 92)
        self.f_reloj = cargar_fuente(150)
        self.f_info = cargar_fuente(52)
        self.f_grande = cargar_fuente(130)
        self.f_media = cargar_fuente(64)

    def _ajustar(self, txt, tam):
        d = ImageDraw.Draw(self.base)
        while tam > 40:
            f = cargar_fuente(tam)
            bb = d.textbbox((0, 0), txt, font=f)
            if bb[2] - bb[0] <= self.c["ancho"] - 120:
                return f
            tam -= 4
        return cargar_fuente(tam)

    def anillo(self, dr, ang, alfa=255, piezas=None):
        c, C, R = self.c, self.C, self.R
        col = hex_rgb(c["color_anillo"])
        a0, a1 = ang + self.medio, ang + 2 * math.pi - self.medio
        n = 120
        pts = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            pts += [C[0] + R * math.cos(a), C[1] + R * math.sin(a)]
        dr.line(pts, aggdraw.Pen(col, c["grosor_anillo"] + 16, int(50 * alfa / 255)))
        dr.line(pts, aggdraw.Pen(col, c["grosor_anillo"], alfa))
        rojo = hex_rgb(c["color_borde_abertura"])
        for a in (a0, a1):
            x, y = C[0] + R * math.cos(a), C[1] + R * math.sin(a)
            rr = c["grosor_anillo"] * 0.9
            dr.ellipse((x - rr, y - rr, x + rr, y + rr), aggdraw.Brush(rojo, alfa))

    def bola(self, dr, p, r, estela, alfa=255):
        col = hex_rgb(self.c["color_bola"])
        for i, (q, rq) in enumerate(estela):
            a = int(alfa * 0.25 * (i + 1) / (len(estela) + 1))
            rr = rq * (0.5 + 0.5 * (i + 1) / (len(estela) + 1))
            dr.ellipse((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr), aggdraw.Brush(col, a))
        dr.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), aggdraw.Brush(col, alfa))
        h = r * 0.35
        hx, hy = p[0] - r * 0.4, p[1] - r * 0.4
        dr.ellipse((hx - h, hy - h, hx + h, hy + h), aggdraw.Brush((255, 255, 240), int(alfa * 0.7)))

    def textos(self, im, reloj, rebotes, casi, peligro):
        c = self.c
        d = ImageDraw.Draw(im)
        W = c["ancho"]
        blanco, acento = hex_rgb(c["color_texto"]), hex_rgb(c["color_acento"])
        texto_centrado(d, W, 170, c["titulo"], self.f_titulo, blanco)
        col = hex_rgb(c["color_peligro"]) if peligro else acento
        texto_centrado(d, W, 300, f"{reloj:0.1f}", self.f_reloj, col)
        yb = self.C[1] + self.R + 90
        texto_centrado(d, W, yb, f"Bounces: {rebotes}   ·   Close calls: {casi}", self.f_info, blanco)

    def cartel(self, im, lineas, alfa, yc=None):
        """Textos grandes centrados sobre el anillo con fondo oscuro."""
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        W = self.c["ancho"]
        a = int(255 * alfa)
        yc = self.C[1] if yc is None else yc
        d.rectangle((0, yc - 190, W, yc + 190), fill=(8, 8, 16, int(235 * alfa)))
        y = yc - 60 * len(lineas)
        for txt, fuente, col in lineas:
            bb = d.textbbox((0, 0), txt, font=fuente)
            x = (W - (bb[2] - bb[0])) / 2 - bb[0]
            d.text((x, y), txt, font=fuente, fill=(*col, a), stroke_width=5, stroke_fill=(0, 0, 0, a))
            y += (bb[3] - bb[1]) + 40
        return Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB")


# ---------------------------------------------------------------- sonido "uhhh"

def sintetizar_uhh(sr, dur=1.1, voces=7):
    """Un "uhhh" de público: varias voces con formantes de la vocal "uh"
    y un tono que cae al final. Todo sintetizado."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(5)
    total = np.zeros(n)
    formantes = [(620, 80, 1.0), (1150, 110, 0.5), (2500, 160, 0.15)]
    for _ in range(voces):
        f0 = rng.uniform(140, 240) * (1 - 0.18 * (t / dur) ** 1.5)
        vib = 1 + 0.012 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * t + rng.uniform(0, 6))
        fase = 2 * np.pi * np.cumsum(f0 * vib) / sr
        voz = np.zeros(n)
        for h in range(1, 25):   # armónicos filtrados por los formantes de la vocal
            peso = sum(a / (1 + ((f0 * h - fc) / bw) ** 2) for fc, bw, a in formantes)
            voz += peso * np.sin(h * fase) / h ** 0.3
        retraso = int(rng.uniform(0, 0.08) * sr)
        total += np.concatenate([np.zeros(retraso), voz[:n - retraso]])
    total /= voces
    aire = rng.standard_normal(n) * 0.15 * np.abs(total).mean()
    env = np.minimum(1, t / 0.12) * np.clip((dur - t) / 0.45, 0, 1) ** 1.5
    sig = (total + aire) * env
    return sig / (np.abs(sig).max() or 1)


# ---------------------------------------------------------------- principal

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?")
    ap.add_argument("--semilla", type=int)
    ap.add_argument("--buscar", choices=["sale", "atrapada"])
    ap.add_argument("--cuadro", type=float)
    ap.add_argument("--salida")
    a = ap.parse_args()
    c = dict(DEFECTO)
    if a.config:
        with open(a.config, encoding="utf-8") as f:
            c.update(json.load(f))
    if a.semilla is not None:
        c["semilla"] = a.semilla
    if a.buscar:
        m = buscar(c, a.buscar)
        if not m:
            print("No encontré ninguna; cambia abertura_grados o crece_por_rebote.")
            return
        print(f"Mejor semilla para '{a.buscar}': {m[1]} (escape={m[2]}, casi={m[3]})")
        print(f"Renderízala con: python bolas/escapa.py --semilla {m[1]}")
        return
    if a.salida:
        c["salida"] = a.salida
    c["titulo"] = c["titulo"].format(limite=c["limite"])
    c["salida"] = c["salida"].format(semilla=c["semilla"])

    fps, lim = c["fps"], c["limite"]
    estados, eventos, t_escape, geo = simular(c, c["semilla"], lim + c["duracion_final"])
    sale = t_escape is not None and t_escape <= lim
    if not sale:
        t_escape = None
    # momento del desenlace en tiempo de juego y dónde se congela
    t_fin_juego = t_escape if sale else lim
    t_congela = max(0.5, t_fin_juego - (0.08 if sale else 1.2))
    P = c["pausa"]
    dur_juego = t_fin_juego + c["duracion_final"]
    T = dur_juego + P + c["duracion_bucle"]
    nfr = int(round(T * fps))

    def tiempo_juego(tv):
        if tv < t_congela:
            return tv, 0.0
        if tv < t_congela + P:
            return t_congela, (tv - t_congela) / P
        return tv - P, None

    pintor = Pintor(c, geo)
    C, R = geo[0], geo[1]
    rng = np.random.default_rng(7)
    # piezas del anillo para la explosión
    n_piezas = 48
    piezas = None
    video = None if a.cuadro is not None else Video(c["salida"], c["ancho"], c["alto"], fps)
    primer = None
    casi_t = [e[0] for e in eventos if e[1] == "casi"]

    for f in range(nfr):
        tv = f / fps
        tj, pausa_u = tiempo_juego(min(tv, dur_juego + P))
        fj = min(len(estados) - 1, int(tj * fps))
        if not sale:   # se acabó el tiempo: todo se queda quieto
            fj = min(fj, int(lim * fps) - 1)
        p, r, ang, reb, casi = estados[fj]
        tc = min(tj, t_fin_juego)   # los contadores se detienen en el desenlace
        reb = sum(1 for e in eventos if e[1] == "rebote" and e[0] <= tc)
        casi = sum(1 for t in casi_t if t <= tc)
        im = pintor.base.copy()
        dr = aggdraw.Draw(im)
        tras = tj - t_fin_juego  # tiempo después del desenlace
        if sale and tras > 0:
            if piezas is None:
                piezas = []
                a0 = ang + geo[3]
                for i in range(n_piezas):
                    aa = a0 + (2 * math.pi - 2 * geo[3]) * (i + 0.5) / n_piezas
                    pos = C + R * np.array([math.cos(aa), math.sin(aa)])
                    vel = np.array([math.cos(aa), math.sin(aa)]) * rng.uniform(300, 900) + rng.normal(0, 150, 2)
                    piezas.append((pos, vel, aa, rng.uniform(-8, 8)))
            col = hex_rgb(c["color_anillo"])
            al = int(255 * max(0, 1 - tras / 2.2))
            largo = R * (2 * math.pi - 2 * geo[3]) / n_piezas * 0.45
            for pos, vel, aa, giro in piezas:
                q = pos + vel * tras + np.array([0, 0.5 * 900 * tras ** 2])
                b = aa + math.pi / 2 + giro * tras
                dx, dy = math.cos(b) * largo, math.sin(b) * largo
                dr.line((q[0] - dx, q[1] - dy, q[0] + dx, q[1] + dy), aggdraw.Pen(col, c["grosor_anillo"], al))
        else:
            pintor.anillo(dr, ang)
        estela = [(estados[max(0, fj - k)][0], estados[max(0, fj - k)][1]) for k in range(10, 0, -2)]
        if not (sale and tras > 1.5):
            pintor.bola(dr, p, r, estela)
        dr.flush()
        reloj = max(0.0, lim - min(tj, t_fin_juego))
        pintor.textos(im, reloj, reb, casi, reloj <= 5)
        # destello en un casi
        if any(0 <= tj - t < 0.25 for t in casi_t if t <= t_fin_juego):
            d = ImageDraw.Draw(im)
            texto_centrado(d, c["ancho"], C[1] - R - 110, "SO CLOSE!", pintor.f_media, hex_rgb(c["color_peligro"]))
        if pausa_u is not None and pausa_u > 0:
            al = min(1, pausa_u * 5)
            im = pintor.cartel(im, [(c["texto_pausa"], pintor.f_grande, hex_rgb(c["color_acento"])),
                                    (c["texto_pausa2"], pintor.f_media, (255, 255, 255))], al, yc=330)
        if tras > 0.15:
            al = suave((tras - 0.15) / 0.3)
            if tv > T - c["duracion_bucle"]:
                al *= 1 - suave((tv - (T - c["duracion_bucle"])) / (c["duracion_bucle"] * 0.6))
            if sale:
                lineas = [(c["texto_sale"], pintor.f_grande, hex_rgb(c["color_acento"])),
                          (f"in {t_escape:0.1f}s", pintor.f_media, (255, 255, 255))]
            else:
                lineas = [(c["texto_atrapada"], pintor.f_grande, hex_rgb(c["color_peligro"])),
                          (f"{reb} bounces", pintor.f_media, (255, 255, 255))]
            im = pintor.cartel(im, lineas, al)
        # bucle: fundido al primer cuadro
        if f == 0:
            primer = im.copy()
        tb = tv - (T - c["duracion_bucle"])
        if tb > 0 and primer is not None:
            im = Image.blend(im, primer, suave(tb / c["duracion_bucle"]))
        if a.cuadro is not None:
            if tv + 1e-9 >= a.cuadro:
                ruta = c["salida"].replace(".mp4", f"_{a.cuadro:g}s.jpg")
                im.save(ruta, quality=88)
                print(ruta, "| sale" if sale else "| atrapada", t_escape)
                return
            continue
        video.escribir(im)

    # sonido
    pista = Pista(T)
    esc = ESCALAS[c["escala"]]
    base = c["nota_base"]

    def a_video(tj):
        return tj if tj < t_congela else tj + P

    uhh = sintetizar_uhh(pista.sr)
    ultimo_uh = -9.0
    for t, tipo, x, k in eventos:
        if t > t_fin_juego + 0.01 or (tipo == "rebote" and t > t_fin_juego):
            continue
        tv = a_video(t)
        if tipo == "rebote":
            g = (k - 1) % (len(esc) * 2)
            m = base + 12 * (g // len(esc)) + esc[g % len(esc)]
            pista.poner(pista.nota(m, 0.6, 0.18), tv, x, 0.4)
        elif tipo == "casi" and tv - ultimo_uh > 0.9:
            pista.poner(uhh, tv + 0.05, 0.5, 0.55)
            ultimo_uh = tv
    # tic del reloj en cada segundo; más fuerte los últimos 5
    for s in range(1, int(t_fin_juego) + 1):
        fuerte = lim - s <= 5
        pista.poner(pista.nota(base + 31, 0.05, 0.012, 0.0), a_video(s), 0.5, 0.25 if fuerte else 0.08)
    # pausa: tono sostenido que tiembla
    sr = pista.sr
    n = int(P * sr)
    tt = np.arange(n) / sr
    f0 = 440 * 2 ** ((base - 69) / 12)
    tono = (np.sin(2 * np.pi * f0 * tt) + np.sin(2 * np.pi * f0 * 1.5 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    tono *= np.minimum(1, tt / 0.05) * np.minimum(1, (P - tt) / 0.05)
    pista.poner(tono, t_congela, 0.5, 0.18)
    t_res = a_video(t_fin_juego)
    if sale:
        ruido = np.random.default_rng(1).standard_normal(int(0.6 * sr)) * np.exp(-np.arange(int(0.6 * sr)) / sr / 0.12)
        pista.poner(ruido, t_res, 0.5, 0.35)
        for i, st in enumerate([0, esc[2], 7, 12, 12 + esc[2], 19]):
            pista.poner(pista.nota(base + st, 0.8, 0.25), t_res + 0.08 * i, 0.5, 0.3)
    else:
        for i, st in enumerate([0, -1, -5]):
            pista.poner(pista.nota(base - 12 + st, 0.9, 0.3, 0.6), t_res + 0.18 * i, 0.5, 0.35)
    video.cerrar(pista, c["volumen"])
    print("Listo:", c["salida"], "| sale en %.1fs" % t_escape if sale else "| atrapada", f"| {T:.1f}s de video")


if __name__ == "__main__":
    main()
