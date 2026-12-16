#!/usr/bin/env python3
"""Plantilla de videos de simulación "¿Se desbordará?".

Un círculo, un obstáculo que gira en el centro y bolas que se dividen en dos
cada vez que golpean, hasta llenar el círculo. Al final todo se recoge en una
sola bola y el video vuelve a empezar (bucle perfecto). El sonido se sintetiza
con los choques. No usa ningún servicio externo.

Uso:
    python bolas/bolas.py bolas/configs/ejemplo.json
    python bolas/bolas.py bolas/configs/ejemplo.json --rapido      # prueba barata
    python bolas/bolas.py --variar 7                                # video aleatorio, semilla 7
    python bolas/bolas.py bolas/configs/ejemplo.json --cuadro 20    # una imagen fija del segundo 20
"""
import argparse
import json
import math
import os
import random
import sys

import aggdraw
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree

_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
from comun import ESCALAS, Pista, Video, cargar_fuente, hex_rgb, suave, texto_centrado  # noqa: E402

# ---------------------------------------------------------------- parámetros

DEFECTO = {
    "titulo": "¿Se desbordará?",
    "subtitulo": "",
    "texto_final": "¡LLENO!",
    "salida": "out/bolas.mp4",
    "ancho": 1080,
    "alto": 1920,
    "fps": 60,
    "duracion": 50.0,          # segundos totales del video
    "fraccion_llenado": 0.78,  # en qué parte del video se llena el círculo
    "duracion_bucle": 1.6,     # segundos finales en que todo vuelve a una bola
    "semilla": 1,
    # escena
    "radio_circulo": 430,
    "centro_y": 1060,
    "radio_bola": 13,
    "llenado": 0.52,           # fracción del área del círculo que ocupan las bolas al final
    "max_bolas": 0,            # 0 = se calcula con "llenado"
    # obstáculo: barra | cruz | aspas | triangulo | rampa | anillo_roto
    "obstaculo": "barra",
    "tamano_obstaculo": 0.62,  # relativo al radio del círculo
    "grosor_obstaculo": 16,
    "cara_activa": "una",      # una = solo la cara de color duplica | ambas = cualquier lado
    "color_cara": "",          # color de la cara que duplica ("" = color_acento)
    # giro: constante | acelera | vaiven
    "giro": "constante",
    "vueltas_por_segundo": 0.18,
    "sentido": 1,
    # regla de división: obstaculo | pared | ambos
    "regla": "obstaculo",
    "espera_division": 0.15,   # segundos mínimos entre divisiones de una misma bola
    "apertura": 28,            # grados entre las dos bolas nuevas
    # física
    "gravedad": 1500.0,
    "rebote_pared": 0.98,
    "rebote_obstaculo": 1.0,
    "rebote_bolas": 0.9,
    "impulso_pared": 1050.0,   # velocidad mínima con la que rebota en la pared (0 = física pura)
    "subpasos": 8,
    # colores
    "fondo": ["#0b0d1a", "#1a1030"],
    "color_circulo": "#e9e6ff",
    "color_obstaculo": "#ffffff",
    "paleta": ["#ff4d6d", "#ffb703", "#3ddc97", "#4cc9f0", "#b15cff"],
    "color_texto": "#ffffff",
    "color_acento": "#ffb703",
    # sonido
    "escala": "pentatonica",   # pentatonica | mayor | menor
    "nota_base": 60,           # MIDI (60 = do central)
    "volumen": 0.8,
}

PALETAS = [
    ["#ff4d6d", "#ffb703", "#3ddc97", "#4cc9f0", "#b15cff"],
    ["#f72585", "#7209b7", "#4361ee", "#4cc9f0"],
    ["#ffbe0b", "#fb5607", "#ff006e", "#8338ec", "#3a86ff"],
    ["#06d6a0", "#118ab2", "#ffd166", "#ef476f"],
    ["#e0fbfc", "#98c1d9", "#ee6c4d"],
    ["#f94144", "#f3722c", "#f8961e", "#f9c74f", "#90be6d", "#43aa8b"],
    ["#ffffff", "#ffd60a"],
]
FONDOS = [
    ["#0b0d1a", "#1a1030"], ["#05070d", "#0d2233"], ["#120712", "#2a0f2a"],
    ["#0a0a0a", "#202020"], ["#06130f", "#0f2e25"],
]
TITULOS = ["¿Se desbordará?", "¿Se llenará el círculo?", "¿Cuántas bolas caben?",
           "¿Llegará a llenarse?", "Cada golpe = 2 bolas"]


def variar(semilla):
    """Config aleatoria pero válida, para que cada video sea distinto."""
    r = random.Random(semilla)
    return {
        "semilla": semilla,
        "titulo": r.choice(TITULOS),
        "obstaculo": r.choice(["barra", "cruz", "aspas", "triangulo", "rampa", "anillo_roto"]),
        "giro": r.choice(["constante", "acelera", "vaiven"]),
        "vueltas_por_segundo": round(r.uniform(0.12, 0.3), 3),
        "sentido": r.choice([1, -1]),
        "regla": r.choice(["obstaculo", "obstaculo", "ambos", "pared"]),
        "radio_bola": r.choice([10, 12, 13, 15, 18]),
        "tamano_obstaculo": round(r.uniform(0.5, 0.72), 2),
        "paleta": r.choice(PALETAS),
        "fondo": r.choice(FONDOS),
        "escala": r.choice(list(ESCALAS)),
        "nota_base": r.choice([55, 57, 60, 62, 64]),
        "duracion": r.choice([45.0, 50.0, 55.0, 60.0]),
        "salida": f"out/bolas_variante_{semilla}.mp4",
    }


# ---------------------------------------------------------------- obstáculo

def segmentos_obstaculo(tipo, L):
    """Segmentos (x1, y1, x2, y2) en coordenadas locales, centrados en 0."""
    if tipo == "barra":
        return [(-L, 0, L, 0)]
    if tipo == "cruz":
        return [(-L, 0, L, 0), (0, -L, 0, L)]
    if tipo == "aspas":
        return [(0, 0, L * math.cos(a), L * math.sin(a))
                for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
    if tipo == "triangulo":
        pts = [(L * math.cos(a), L * math.sin(a))
               for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
        return [(*pts[i], *pts[(i + 1) % 3]) for i in range(3)]
    if tipo == "rampa":   # rampa inclinada fuera del centro
        return [(-L * 0.2, L * 0.55, L * 0.95, -L * 0.1)]
    if tipo == "anillo_roto":  # arco con una abertura, aproximado por segmentos
        segs, n = [], 18
        for i in range(n):
            a1 = 0.7 + (2 * math.pi - 1.4) * i / n
            a2 = 0.7 + (2 * math.pi - 1.4) * (i + 1) / n
            segs.append((L * 0.7 * math.cos(a1), L * 0.7 * math.sin(a1),
                         L * 0.7 * math.cos(a2), L * 0.7 * math.sin(a2)))
        return segs
    raise ValueError(f"obstáculo desconocido: {tipo}")


SIMETRIA = {"barra": 2, "cruz": 4, "aspas": 3, "triangulo": 3, "rampa": 1, "anillo_roto": 1}


def curva_angulo(c, T, fps):
    """Ángulo del obstáculo en cada cuadro. Termina en un múltiplo de su simetría
    para que el bucle no salte."""
    n = int(round(T * fps)) + 1
    t = np.arange(n) / fps
    w = 2 * math.pi * c["vueltas_por_segundo"] * c["sentido"]
    periodo = 2 * math.pi / SIMETRIA[c["obstaculo"]]
    if c["giro"] == "vaiven":
        # va y vuelve: cierra solo, la amplitud crece con la velocidad
        ciclos = max(1, round(T * c["vueltas_por_segundo"] / 2))
        amp = abs(w) * T / (2 * math.pi * ciclos)
        return c["sentido"] * amp * np.sin(2 * math.pi * ciclos * t / T)
    if c["giro"] == "acelera":
        vel = w * (0.4 + 1.6 * np.sin(math.pi * t / T) ** 2)
    else:
        vel = np.full(n, w)
    ang = np.concatenate([[0], np.cumsum((vel[1:] + vel[:-1]) / 2) / fps])
    final = ang[-1]
    objetivo = round(final / periodo) * periodo
    if objetivo == 0:
        objetivo = periodo * (1 if final >= 0 else -1)
    return ang * (objetivo / final)


# ---------------------------------------------------------------- simulación

class Sim:
    def __init__(self, c):
        self.c = c
        self.rng = np.random.default_rng(c["semilla"])
        self.C = np.array([c["ancho"] / 2, c["centro_y"]], float)
        self.R = float(c["radio_circulo"])
        self.r = float(c["radio_bola"])
        self.maxb = c["max_bolas"] or int(c["llenado"] * (self.R / self.r) ** 2)
        self.L = c["tamano_obstaculo"] * self.R
        self.segs = np.array(segmentos_obstaculo(c["obstaculo"], self.L), float)
        self.inicio = self.C + np.array([-self.R * 0.35, -self.R * 0.6])
        self.p = self.inicio[None, :].copy()
        self.v = np.zeros((1, 2))
        self.col = np.zeros(1, int)
        self.espera = np.zeros(1)
        self.n_color = 1
        self.ultima_division = -1.0
        self.eventos = []  # (t, tipo, x_normalizada, intensidad)

    def objetivo(self, t):
        """Cuántas bolas se permiten en el tiempo t (crecimiento exponencial)."""
        tl = self.c["duracion"] * self.c["fraccion_llenado"]
        return math.exp(math.log(self.maxb) * min(1.0, t / tl))

    def paso(self, t, dt, ang, w):
        c = self.c
        p, v = self.p, self.v
        v[:, 1] += c["gravedad"] * dt
        p += v * dt
        self.espera -= dt
        r = self.r
        golpe_obs = np.zeros(len(p), bool)
        golpe_activo = np.zeros(len(p), bool)
        golpe_pared = np.zeros(len(p), bool)

        # bola contra bola
        if len(p) > 1:
            pares = cKDTree(p).query_pairs(2 * r, output_type="ndarray")
            if len(pares):
                i, j = pares[:, 0], pares[:, 1]
                d = p[j] - p[i]
                dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
                n = d / dist[:, None]
                sol = (2 * r - dist)[:, None] * n * 0.5
                np.add.at(p, i, -sol)
                np.add.at(p, j, sol)
                vn = np.einsum("ij,ij->i", v[j] - v[i], n)
                imp = np.where(vn < 0, -(1 + c["rebote_bolas"]) * vn / 2, 0)[:, None] * n
                np.add.at(v, i, -imp)
                np.add.at(v, j, imp)

        # bola contra obstáculo (segmentos con grosor que giran)
        ca, sa = math.cos(ang), math.sin(ang)
        rot = np.array([[ca, -sa], [sa, ca]])
        th = c["grosor_obstaculo"] / 2
        for s in self.segs:
            a = self.C + rot @ s[:2]
            b = self.C + rot @ s[2:]
            ab = b - a
            k = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
            q = a + k[:, None] * ab
            d = p - q
            dist = np.linalg.norm(d, axis=1)
            toca = dist < r + th
            if not toca.any():
                continue
            idx = np.where(toca)[0]
            n = d[idx] / np.maximum(dist[idx], 1e-6)[:, None]
            p[idx] = q[idx] + n * (r + th)
            rel = q[idx] - self.C
            vs = w * np.stack([-rel[:, 1], rel[:, 0]], 1)   # velocidad de la superficie
            vr = v[idx] - vs
            vn = np.einsum("ij,ij->i", vr, n)
            entra = vn < 0
            v[idx[entra]] -= (1 + c["rebote_obstaculo"]) * vn[entra, None] * n[entra]
            fuerte = entra & (-vn > 120)
            golpe_obs[idx[fuerte]] = True
            # cara de color: el lado hacia donde apunta la normal del segmento
            nrm = np.array([-ab[1], ab[0]])
            if c["cara_activa"] == "ambas":
                golpe_activo[idx[fuerte]] = True
            else:
                golpe_activo[idx[fuerte & (n @ nrm > 0)]] = True

        # bola contra la pared del círculo
        d = p - self.C
        dist = np.linalg.norm(d, axis=1)
        fuera = dist > self.R - r
        if fuera.any():
            idx = np.where(fuera)[0]
            n = d[idx] / dist[idx, None]
            p[idx] = self.C + n * (self.R - r)
            vn = np.einsum("ij,ij->i", v[idx], n)
            sale = vn > 0
            v[idx[sale]] -= (1 + c["rebote_pared"]) * vn[sale, None] * n[sale]
            # impulso mínimo: la pared nunca deja que una bola se quede quieta
            if c["impulso_pared"] > 0:
                ii = idx[sale]
                vn2 = np.einsum("ij,ij->i", v[ii], n[sale])  # negativo = hacia adentro
                falta = np.maximum(0, c["impulso_pared"] + vn2)
                v[ii] -= falta[:, None] * n[sale]
            golpe_pared[idx[sale & (vn > 150)]] = True

        # sonidos de golpes simples
        W = c["ancho"]
        for i in np.where(golpe_obs)[0][:3]:
            self.eventos.append((t, "obs", p[i, 0] / W, min(1, np.linalg.norm(v[i]) / 1500)))
        for i in np.where(golpe_pared)[0][:2]:
            self.eventos.append((t, "pared", p[i, 0] / W, min(1, np.linalg.norm(v[i]) / 1800)))

        # divisiones
        regla = c["regla"]
        cand = np.zeros(len(p), bool)
        if regla in ("obstaculo", "ambos"):
            cand |= golpe_activo
        if regla in ("pared", "ambos"):
            cand |= golpe_pared
        cand &= self.espera <= 0
        nuevos = []
        for i in np.where(cand)[0]:
            if len(p) + len(nuevos) >= min(self.maxb, self.objetivo(t)):
                break
            ap = math.radians(c["apertura"]) / 2
            vi = v[i].copy()
            for sgn, dest in ((1, "orig"), (-1, "nuevo")):
                cs, sn = math.cos(sgn * ap), math.sin(sgn * ap)
                vv = np.array([cs * vi[0] - sn * vi[1], sn * vi[0] + cs * vi[1]])
                if dest == "orig":
                    v[i] = vv
                else:
                    perp = np.array([-vi[1], vi[0]]) / max(np.linalg.norm(vi), 1e-6)
                    nuevos.append((p[i] + perp * r * 0.6, vv))
            self.espera[i] = c["espera_division"]
            self.eventos.append((t, "division", p[i, 0] / W, 1.0))
            self.ultima_division = t
        if nuevos:
            np_ = np.array([a for a, _ in nuevos])
            nv = np.array([b for _, b in nuevos])
            self.p = np.vstack([p, np_])
            self.v = np.vstack([v, nv])
            ncol = np.arange(self.n_color, self.n_color + len(nuevos))
            self.n_color += len(nuevos)
            self.col = np.concatenate([self.col, ncol])
            self.espera = np.concatenate([self.espera, np.full(len(nuevos), c["espera_division"])])

        # tope de velocidad para que nada atraviese el obstáculo
        sp = np.linalg.norm(self.v, axis=1)
        tope = 2600.0
        rap = sp > tope
        if rap.any():
            self.v[rap] *= (tope / sp[rap])[:, None]


# ---------------------------------------------------------------- dibujo

class Pintor:
    def __init__(self, c, sim):
        self.c = c
        self.sim = sim
        self.t = 0.0
        W, H = c["ancho"], c["alto"]
        # fondo con degradado radial + anillo con brillo, hecho una vez
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        c1, c2 = np.array(hex_rgb(c["fondo"][0]), np.float32), np.array(hex_rgb(c["fondo"][1]), np.float32)
        d = np.sqrt((x - sim.C[0]) ** 2 + (y - sim.C[1]) ** 2) / (H * 0.7)
        k = np.clip(1 - d, 0, 1)[..., None]
        fondo = (c1 * (1 - k) + c2 * k).astype(np.uint8)
        base = Image.fromarray(fondo, "RGB")
        brillo = Image.new("RGB", (W, H), (0, 0, 0))
        g = ImageDraw.Draw(brillo)
        cx, cy, R = sim.C[0], sim.C[1], sim.R
        col = hex_rgb(c["color_circulo"])
        g.ellipse((cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6), outline=col, width=14)
        brillo = brillo.filter(ImageFilter.GaussianBlur(18))
        base = Image.fromarray(np.clip(np.asarray(base, np.int16) + np.asarray(brillo, np.int16) // 2, 0, 255).astype(np.uint8))
        dr = aggdraw.Draw(base)
        dr.ellipse((cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4), aggdraw.Pen(col, 6))
        dr.flush()
        self.base = base
        tam = 96   # el título se encoge hasta caber con margen
        while tam > 40:
            self.f_titulo = cargar_fuente(tam)
            bb = ImageDraw.Draw(base).textbbox((0, 0), c["titulo"], font=self.f_titulo)
            if bb[2] - bb[0] <= W - 120:
                break
            tam -= 4
        self.f_sub = cargar_fuente(46)
        self.f_cont = cargar_fuente(64)
        self.f_final = cargar_fuente(120)
        pal = [hex_rgb(h) for h in c["paleta"]]
        self.brochas = [aggdraw.Brush(p) for p in pal]
        self.brillos = [aggdraw.Brush(tuple(min(255, int(v * 0.35 + 255 * 0.65)) for v in p)) for p in pal]
        g = c["grosor_obstaculo"]
        self.pen_obs = aggdraw.Pen(hex_rgb(c["color_obstaculo"]), g)
        cara = hex_rgb(c["color_cara"] or c["color_acento"])
        self.pen_cara = aggdraw.Pen(cara, g * 0.5)
        self.pen_cara_flash = aggdraw.Pen(cara, g * 2.2, 110)
        self.pen_obs_glow = aggdraw.Pen(hex_rgb(c["color_obstaculo"]), c["grosor_obstaculo"] + 10, 60)

    def texto_centrado(self, d, y, txt, fuente, color):
        texto_centrado(d, self.c["ancho"], y, txt, fuente, color)

    def cuadro(self, pos, rad, cols, ang, cuenta, lleno, mostrar_final):
        c = self.c
        im = self.base.copy()
        dr = aggdraw.Draw(im)
        # obstáculo
        ca, sa = math.cos(ang), math.sin(ang)
        C = self.sim.C
        g4 = self.c["grosor_obstaculo"] / 4
        destello = 0 <= self.t - self.sim.ultima_division < 0.07
        for s in self.sim.segs:
            x1 = C[0] + ca * s[0] - sa * s[1]; y1 = C[1] + sa * s[0] + ca * s[1]
            x2 = C[0] + ca * s[2] - sa * s[3]; y2 = C[1] + sa * s[2] + ca * s[3]
            dr.line((x1, y1, x2, y2), self.pen_obs_glow)
            dr.line((x1, y1, x2, y2), self.pen_obs)
            # media barra de color sobre la cara que duplica
            lx, ly = x2 - x1, y2 - y1
            ln = math.hypot(lx, ly) or 1
            for lado in ((1,) if self.c["cara_activa"] == "una" else (1, -1)):
                ox, oy = -ly / ln * g4 * lado, lx / ln * g4 * lado
                if destello:
                    dr.line((x1 + ox * 2, y1 + oy * 2, x2 + ox * 2, y2 + oy * 2), self.pen_cara_flash)
                dr.line((x1 + ox, y1 + oy, x2 + ox, y2 + oy), self.pen_cara)
        dr.ellipse((C[0] - 7, C[1] - 7, C[0] + 7, C[1] + 7), aggdraw.Brush(hex_rgb(c["color_obstaculo"])))
        # bolas
        n = len(self.brochas)
        for (x, y), r, k in zip(pos, rad, cols):
            if r < 0.5:
                continue
            dr.ellipse((x - r, y - r, x + r, y + r), self.brochas[k % n])
            h = r * 0.38
            dr.ellipse((x - r * 0.45 - h, y - r * 0.45 - h, x - r * 0.45 + h, y - r * 0.45 + h), self.brillos[k % n])
        dr.flush()
        # textos
        d = ImageDraw.Draw(im)
        blanco = hex_rgb(c["color_texto"])
        acento = hex_rgb(c["color_acento"])
        self.texto_centrado(d, 250, c["titulo"], self.f_titulo, blanco)
        if c["subtitulo"]:
            self.texto_centrado(d, 370, c["subtitulo"], self.f_sub, acento)
        yb = C[1] + self.sim.R + 70
        self.texto_centrado(d, yb, f"{cuenta} bola" if cuenta == 1 else f"{cuenta} bolas", self.f_cont, blanco)
        # barra de llenado
        W = c["ancho"]
        bw, bh, by = 560, 18, yb + 100
        bx = (W - bw) / 2
        d.rounded_rectangle((bx, by, bx + bw, by + bh), 9, fill=(38, 38, 56), outline=(90, 90, 110))
        if lleno > 0.002:
            d.rounded_rectangle((bx, by, bx + max(bh, bw * lleno), by + bh), 9, fill=acento)
        if mostrar_final > 0:
            capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dc = ImageDraw.Draw(capa)
            a = int(255 * mostrar_final)
            txt = c["texto_final"]
            bb = dc.textbbox((0, 0), txt, font=self.f_final)
            x = (W - (bb[2] - bb[0])) / 2 - bb[0]
            y = C[1] - (bb[3] - bb[1]) / 2 - bb[1]
            dc.text((x + 5, y + 6), txt, font=self.f_final, fill=(0, 0, 0, a))
            dc.text((x, y), txt, font=self.f_final, fill=(*acento, a), stroke_width=4, stroke_fill=(0, 0, 0, a))
            im = Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB")
        return im


# ---------------------------------------------------------------- sonido

def sintetizar(eventos, c, T, t_lleno, t_bucle):
    pista = Pista(T)
    escala = ESCALAS[c["escala"]]
    rng = np.random.default_rng(c["semilla"])
    paso_div = 0
    por_ventana = {}
    for t, tipo, x, inten in sorted(eventos):
        ventana = (tipo, int(t * 30))
        tope = {"division": 3, "obs": 2, "pared": 1}[tipo]
        if por_ventana.get(ventana, 0) >= tope:
            continue
        por_ventana[ventana] = por_ventana.get(ventana, 0) + 1
        if tipo == "division":   # cada división sube un paso en la escala
            g = paso_div % (len(escala) * 3)
            midi = c["nota_base"] + 12 * (g // len(escala)) + escala[g % len(escala)]
            paso_div += 1
            pista.poner(pista.nota(midi, 0.5, 0.16), t, x, 0.32)
        elif tipo == "obs":
            midi = c["nota_base"] + 24 + escala[rng.integers(len(escala))]
            pista.poner(pista.nota(midi, 0.12, 0.03, 0.1), t, x, 0.12 * inten)
        else:
            midi = c["nota_base"] - 12 + escala[rng.integers(len(escala))]
            pista.poner(pista.nota(midi, 0.2, 0.05, 0.6), t, x, 0.18 * inten)
    # acorde cuando se llena
    base = c["nota_base"]
    for k, m in enumerate([base, base + escala[2], base + 7, base + 12]):
        pista.poner(pista.nota(m, 2.5, 0.9, 0.2), t_lleno + 0.04 * k, 0.5, 0.22)
    # barrido de "rebobinado" para el bucle
    sr, dur = pista.sr, c["duracion_bucle"]
    n = int(dur * sr)
    t = np.arange(n) / sr
    ruido = np.random.default_rng(3).standard_normal(n)
    fase = 2 * np.pi * np.cumsum(200 + 2400 * (t / dur) ** 2) / sr
    env = np.sin(np.pi * t / dur) ** 2
    pista.poner(env * (0.5 * np.sin(fase) + 0.25 * ruido * np.sin(fase * 0.5)), t_bucle, 0.5, 0.25)
    return pista


# ---------------------------------------------------------------- principal

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?", help="archivo JSON con los parámetros")
    ap.add_argument("--variar", type=int, metavar="SEMILLA", help="genera una variante aleatoria")
    ap.add_argument("--rapido", action="store_true", help="prueba barata: 540x960 a 30 fps")
    ap.add_argument("--cuadro", type=float, metavar="SEG", help="solo guarda una imagen fija de ese segundo")
    ap.add_argument("--salida", help="ruta del mp4 (sobrescribe la del JSON)")
    a = ap.parse_args()

    c = dict(DEFECTO)
    if a.config:
        with open(a.config, encoding="utf-8") as f:
            c.update(json.load(f))
    if a.variar is not None:
        c.update(variar(a.variar))
    if a.salida:
        c["salida"] = a.salida
    escala_px = 1.0
    if a.rapido:
        escala_px = 0.5
        c["fps"] = 30
        c["salida"] = c["salida"].replace(".mp4", "_rapido.mp4")

    T, fps = float(c["duracion"]), int(c["fps"])
    nfr = int(round(T * fps))
    angs = curva_angulo(c, T, fps)
    sim = Sim(c)
    pintor = Pintor(c, sim)
    t_bucle = T - c["duracion_bucle"]
    sub = c["subpasos"] * (2 if fps < 60 else 1)
    dt = 1 / fps / sub

    W, H = c["ancho"], c["alto"]
    ow, oh = int(W * escala_px), int(H * escala_px)
    video = Video(c["salida"], ow, oh, fps) if a.cuadro is None else None

    t_lleno = None
    congelado = None
    for f in range(nfr):
        t = f / fps
        ang = angs[f]
        w = (angs[min(f + 1, nfr)] - angs[f]) * fps
        if t < t_bucle:
            for s in range(sub):
                a_s = ang + (angs[min(f + 1, nfr)] - ang) * s / sub
                sim.paso(t + s * dt, dt, a_s, w)
            if t_lleno is None and len(sim.p) >= sim.maxb:
                t_lleno = t
            pos, rad, cols = sim.p, np.full(len(sim.p), sim.r), sim.col
            cuenta = len(sim.p)
            lleno = min(1, len(sim.p) / sim.maxb)
            final = 0.0 if t_lleno is None else suave((t - t_lleno) / 0.4)
        else:
            if congelado is None:
                congelado = (sim.p.copy(), sim.col.copy())
            u = suave((t - t_bucle) / c["duracion_bucle"])
            p0, cols = congelado
            pos = p0 + (sim.inicio - p0) * u
            rad = np.full(len(p0), sim.r * (1 - u))
            rad[0] = sim.r
            cols = cols.copy(); cols[0] = 0
            cuenta = max(1, int(round(1 + (len(p0) - 1) * (1 - u))))
            lleno = (len(p0) / sim.maxb) * (1 - u) if len(p0) > 1 else 0
            lleno = min(1, lleno)
            final = 1 - suave((t - t_bucle) / 0.3) if t_lleno is not None else 0
            # que la bola 0 quede encima al final
            orden = np.argsort(-np.arange(len(p0)))
            pos, rad, cols = pos[orden], rad[orden], cols[orden]
        pintor.t = t
        if a.cuadro is not None:
            if t + 1e-9 >= a.cuadro:
                im = pintor.cuadro(pos, rad, cols, ang, cuenta, lleno, final)
                if escala_px != 1:
                    im = im.resize((ow, oh), Image.LANCZOS)
                ruta = c["salida"].replace(".mp4", f"_{a.cuadro:g}s.jpg")
                im.save(ruta, quality=88)
                print(ruta, "| bolas:", cuenta)
                return
            continue
        video.escribir(pintor.cuadro(pos, rad, cols, ang, cuenta, lleno, final))
        if f % (fps * 5) == 0:
            print(f"  {t:5.1f}s / {T:.0f}s  bolas={len(sim.p)}", flush=True)

    if t_lleno is None:
        print("AVISO: el círculo no llegó a llenarse; sube 'fraccion_llenado' o baja 'espera_division'.")
        t_lleno = t_bucle - 1
    video.cerrar(sintetizar(sim.eventos, c, T, t_lleno, t_bucle), c["volumen"])
    print("Listo:", c["salida"], f"| bolas al final: {len(sim.p)} | lleno en t={t_lleno:.1f}s")


if __name__ == "__main__":
    main()
