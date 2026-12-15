"""Personajes de PISO 13 como marionetas por piezas, animados por código.

Cada pieza es una imagen RGBA con un pivote. Las piezas cuelgan unas de otras
(cuerpo > cabeza > gorra, bigote...), así que al girar la cabeza todo lo que
cuelga de ella la sigue. Encima van movimientos secundarios: respiración,
inercia (la gorra y la coleta llegan tarde) y el bigote se mueve con la voz.
"""
import math
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import estilo as E

AQUI = Path(__file__).resolve().parent
W, H, FPS = E.W, E.H, 30
NEGRO, HUESO = E.NEGRO, E.HUESO
PIEL, PIEL_S = (160, 120, 92), (128, 92, 70)
AZUL, AZUL_S = (40, 52, 78), (30, 38, 58)
LINEA = 10


# ---------- motor de marionetas ----------
def mat(a, b, c, d, e, f):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], dtype=np.float64)


def T(x, y):
    return mat(1, 0, x, 0, 1, y)


def R(grados):
    r = math.radians(grados)
    return mat(math.cos(r), -math.sin(r), 0, math.sin(r), math.cos(r), 0)


def S(sx, sy):
    return mat(sx, 0, 0, 0, sy, 0)


class Pieza:
    def __init__(self, img, pivote, padre=None, anclaje=(0, 0), z=0):
        self.img, self.pivote, self.padre, self.anclaje, self.z = img, pivote, padre, anclaje, z


class Marioneta:
    def __init__(self, raiz):
        self.raiz = raiz  # posición del pivote de la pieza raíz en pantalla
        self.piezas = {}

    def add(self, nombre, img, pivote, padre=None, anclaje=(0, 0), z=0):
        self.piezas[nombre] = Pieza(img, pivote, padre, anclaje, z)

    def escalar(self, k):
        for p in self.piezas.values():
            w, h = p.img.size
            p.img = p.img.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
            p.pivote = (p.pivote[0] * k, p.pivote[1] * k)
            p.anclaje = (p.anclaje[0] * k, p.anclaje[1] * k)
        return self

    def _mundo(self, nombre, pose, cache):
        if nombre in cache:
            return cache[nombre]
        p = self.piezas[nombre]
        rot, dx, dy, sx, sy = pose.get(nombre, (0, 0, 0, 1, 1))
        local = T(p.anclaje[0] + dx, p.anclaje[1] + dy) @ R(rot) @ S(sx, sy) @ T(-p.pivote[0], -p.pivote[1])
        m = (self._mundo(p.padre, pose, cache) if p.padre else T(*self.raiz)) @ local
        cache[nombre] = m
        return m

    def dibujar(self, lienzo, pose, alfas=None):
        """Compone las piezas sobre lienzo (RGBA) con la pose {pieza: (rot, dx, dy, sx, sy)}."""
        cache = {}
        for nombre in sorted(self.piezas, key=lambda n: self.piezas[n].z):
            p = self.piezas[nombre]
            a = (alfas or {}).get(nombre, 1.0)
            if a <= 0.01:
                continue
            m = self._mundo(nombre, pose, cache)
            w, h = p.img.size
            esq = m @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]])
            x0, y0 = int(math.floor(esq[0].min())) - 2, int(math.floor(esq[1].min())) - 2
            x1, y1 = int(math.ceil(esq[0].max())) + 2, int(math.ceil(esq[1].max())) + 2
            if x1 < 0 or y1 < 0 or x0 > lienzo.width or y0 > lienzo.height:
                continue
            inv = np.linalg.inv(T(-x0, -y0) @ m)
            img = p.img.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(inv[:2].flatten()), Image.BICUBIC)
            if a < 1:
                img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
            lienzo.alpha_composite(img, (max(x0, 0), max(y0, 0)), (max(-x0, 0), max(-y0, 0)))
        return lienzo


# ---------- utilidades de animación ----------
def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ruido(t, semilla=0, vel=1.0):
    """Ruido suave determinista (suma de senos) entre -1 y 1."""
    s = semilla * 12.9898
    return (math.sin(t * 1.7 * vel + s) * 0.5 + math.sin(t * 2.9 * vel + s * 2.1) * 0.3
            + math.sin(t * 4.3 * vel + s * 0.7) * 0.2)


def resorte(objetivo, t, rigidez=60.0, amort=7.0):
    """Simula un resorte que persigue objetivo(t) desde 0 hasta t (60 pasos por segundo)."""
    pos = vel = 0.0
    paso = 1 / 60
    for i in range(int(t / paso) + 1):
        acc = rigidez * (objetivo(i * paso) - pos) - amort * vel
        vel += acc * paso
        pos += vel * paso
    return pos


@lru_cache(maxsize=None)
def envolvente(archivo, inicio, fin):
    """Amplitud de la voz por cuadro (0 a 1), suavizada, para mover el bigote."""
    with wave.open(str(AQUI / "voces" / archivo)) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    a = a[int(inicio * sr): int(fin * sr)]
    n = sr // FPS
    rms = np.array([np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(0, max(len(a) - n, 1), n)])
    rms = np.convolve(rms, [0.25, 0.5, 0.25], "same")
    return rms / max(rms.max(), 1e-6)


def amplitud(voz, t_local):
    """Amplitud de la voz en t_local segundos desde que empieza a hablar."""
    if voz is None or t_local < 0:
        return 0.0
    env = envolvente(voz["archivo"], voz["inicio"], voz["fin"])
    i = int(t_local * FPS)
    return float(env[i]) if 0 <= i < len(env) else 0.0


# ---------- dibujo de piezas ----------
def lienzo(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def _trama(img, desde_y, hasta_y, celda=12, fuerza=0.75):
    """Trama de puntos dentro de la silueta de la pieza, más densa hacia hasta_y."""
    w, h = img.size
    capa = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(capa)
    for y in range(0, h, celda):
        k = (y - desde_y) / max(hasta_y - desde_y, 1)
        if k <= 0:
            continue
        r = min(k, 1) * celda * 0.55 * fuerza
        off = celda // 2 if (y // celda) % 2 else 0
        for x in range(off, w, celda):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    alfa = img.getchannel("A")
    capa = Image.fromarray(np.minimum(np.asarray(capa), np.asarray(alfa)))
    negro = Image.new("RGBA", (w, h), (*NEGRO, 255))
    img.paste(negro, (0, 0), capa)
    return img


def bigote_mitad(ancho, alto, lado):
    """Media bigote (lado -1 izquierda, 1 derecha). Pivote en el centro, bajo la nariz."""
    img = lienzo(int(ancho) + 20, int(alto * 1.6) + 20)
    d = ImageDraw.Draw(img)
    pts = []
    for k in range(13):
        u = k / 12
        pts.append((10 + u * ancho, 10 + alto * 0.35 * (1 - math.sin(math.pi * (0.5 + u / 2))) + alto * 0.1 * u))
    for k in range(12, -1, -1):
        u = k / 12
        caida = alto * (1.0 + 0.45 * u ** 2)
        pts.append((10 + u * ancho, 10 + caida * (0.75 + 0.25 * math.sin(math.pi * u))))
    d.polygon(pts, fill=HUESO, outline=NEGRO, width=max(2, LINEA // 2))
    for k in range(5):
        x = 10 + ancho * (0.2 + k * 0.15)
        d.line([(x, 10 + alto * 0.5), (x + ancho * 0.04, 10 + alto * 0.95)], fill=(200, 194, 182), width=3)
    if lado < 0:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        return img, (img.width - 10, 10 + alto * 0.3)
    return img, (10, 10 + alto * 0.3)


def ernesto(escala=1.0, raiz=(540, 1920)):
    """Don Ernesto de frente, en primer plano a escala 1 (cara de unos 760 px de ancho)."""
    m = Marioneta(raiz)
    # cuerpo: hombros y cuello de la chaqueta
    c = lienzo(1300, 700)
    d = ImageDraw.Draw(c)
    d.polygon([(0, 700), (1300, 700), (1150, 160), (870, 60), (430, 60), (150, 160)], fill=AZUL, outline=NEGRO, width=LINEA)
    d.polygon([(470, 60), (830, 60), (650, 330)], fill=HUESO, outline=NEGRO, width=LINEA)  # camisa
    d.polygon([(470, 60), (650, 330), (560, 420), (380, 120)], fill=AZUL_S, outline=NEGRO, width=LINEA)  # solapa
    d.polygon([(830, 60), (650, 330), (740, 420), (920, 120)], fill=AZUL_S, outline=NEGRO, width=LINEA)
    for y in (470, 600):
        d.ellipse([635, y, 665, y + 30], fill=(170, 150, 90), outline=NEGRO, width=4)  # botones de latón
    c = _trama(c, 150, 700, 14, 0.8)
    m.add("cuerpo", c, (650, 700), None, (0, 0), z=0)
    # cuello (piel) entre cuerpo y cabeza
    cu = lienzo(300, 260)
    ImageDraw.Draw(cu).rectangle([20, 0, 280, 260], fill=PIEL_S, outline=NEGRO, width=LINEA)
    m.add("cuello", cu, (150, 240), "cuerpo", (650, 120), z=1)
    # cabeza: cara ovalada con orejas y nariz; la sombra de la visera es parte de la cabeza
    cab = lienzo(900, 1120)
    d = ImageDraw.Draw(cab)
    d.ellipse([20, 420, 120, 620], fill=PIEL_S, outline=NEGRO, width=LINEA)  # orejas
    d.ellipse([780, 420, 880, 620], fill=PIEL_S, outline=NEGRO, width=LINEA)
    d.ellipse([70, 40, 830, 1100], fill=PIEL, outline=NEGRO, width=LINEA + 4)
    sombra = Image.new("L", cab.size, 0)
    ImageDraw.Draw(sombra).ellipse([60, 60, 840, 660], fill=240)
    cara = Image.new("L", cab.size, 0)
    ImageDraw.Draw(cara).ellipse([76, 46, 824, 1094], fill=255)
    sombra = Image.fromarray(np.minimum(np.asarray(sombra), np.asarray(cara)))
    cab.paste(Image.new("RGBA", cab.size, (*NEGRO, 255)), (0, 0), sombra)
    d = ImageDraw.Draw(cab)
    d.polygon([(415, 540), (485, 540), (535, 680), (365, 680)], fill=PIEL_S, outline=NEGRO, width=LINEA - 2)  # nariz
    cab = _trama(cab, 820, 1110, 12, 0.6)
    m.add("cabeza", cab, (450, 1060), "cuello", (150, 40), z=2)
    # barbilla: la parte baja de la cara, cae un poco cuando habla
    ba = lienzo(900, 1120)
    d = ImageDraw.Draw(ba)
    d.ellipse([70, 40, 830, 1100], fill=PIEL, outline=NEGRO, width=LINEA + 4)
    corte = Image.new("L", ba.size, 0)
    ImageDraw.Draw(corte).rectangle([0, 820, 900, 1120], fill=255)
    ba.putalpha(Image.fromarray(np.minimum(np.asarray(ba.getchannel("A")), np.asarray(corte))))
    d = ImageDraw.Draw(ba)
    d.line([(370, 925), (530, 922)], fill=NEGRO, width=LINEA - 2)  # labio bajo el bigote
    ba = _trama(ba, 960, 1110, 12, 0.6)
    m.add("barbilla", ba, (450, 820), "cabeza", (450, 820), z=3)
    # brillo de los ojos bajo la visera (solo aparece cuando levanta la cabeza)
    oj = lienzo(500, 80)
    d = ImageDraw.Draw(oj)
    for x in (110, 390):
        d.ellipse([x - 26, 18, x + 26, 62], fill=HUESO)
        d.ellipse([x - 9, 30, x + 9, 50], fill=NEGRO)
    m.add("ojos", oj, (250, 40), "cabeza", (450, 500), z=4)
    # bigote en dos mitades, giran desde el centro
    bi, pv = bigote_mitad(300, 120, -1)
    m.add("bigote_i", bi, pv, "cabeza", (456, 700), z=5)
    bd, pv = bigote_mitad(300, 120, 1)
    m.add("bigote_d", bd, pv, "cabeza", (444, 700), z=5)
    # gorra: copa y visera; cuelga de la cabeza con un poco de retraso
    g = lienzo(1100, 560)
    d = ImageDraw.Draw(g)
    d.chord([120, 0, 980, 640], 180, 360, fill=AZUL, outline=NEGRO, width=LINEA + 2)
    d.rectangle([150, 290, 950, 340], fill=AZUL_S, outline=NEGRO, width=LINEA)
    d.ellipse([500, 200, 600, 280], fill=(170, 150, 90), outline=NEGRO, width=5)  # insignia
    d.chord([0, 300, 1100, 560], 0, 180, fill=NEGRO)
    g = _trama(g, 80, 300, 14, 0.7)
    m.add("gorra", g, (550, 340), "cabeza", (450, 250), z=6)
    return m.escalar(escala) if escala != 1 else m


def pose_ernesto(t, voz=None, t_voz=0.0, mira_arriba=None):
    """Pose de don Ernesto: respira, mueve la cabeza al hablar y el bigote con la voz.
    mira_arriba=(desde, hasta): levanta la cabeza y se le ven los ojos."""
    amp = amplitud(voz, t - t_voz)
    resp = math.sin(2 * math.pi * t / 3.6)
    cabeza_rot = 2.2 * ruido(t, 1, 0.6) + 3.0 * amp * ruido(t, 7, 2.5)
    asiente = 0.0
    if voz:
        dur = voz["fin"] - voz["inicio"]
        for b in voz["bloques"][1:] + [{"desde": dur - 0.1}]:
            x = (t - t_voz) - b["desde"] + 0.25
            if 0 < x < 0.6:
                asiente = max(asiente, math.sin(math.pi * x / 0.6))
    levanta = 0.0
    if mira_arriba:
        a, b = mira_arriba
        levanta = suave((t - a) / 0.5) * (1 - suave((t - b) / 0.5))
    cab_dy = 10 * asiente - 46 * levanta
    gorra_rot = resorte(lambda x: 2.2 * ruido(x, 1, 0.6), t, 40, 6) - cabeza_rot
    pose = {
        "cuerpo": (0.6 * ruido(t, 3, 0.4), 0, -4 * resp, 1 + 0.008 * resp, 1 + 0.012 * resp),
        "cabeza": (cabeza_rot, 0, cab_dy, 1, 1 - 0.05 * levanta),
        "barbilla": (0, 0, 16 * amp, 1, 1),
        "bigote_i": (-7 * amp + 2 * ruido(t, 4, 3), 0, 8 * amp, 1, 1),
        "bigote_d": (7 * amp - 2 * ruido(t, 5, 3), 0, 8 * amp, 1, 1),
        "gorra": (gorra_rot * 0.6, 0, -0.4 * cab_dy * 0, 1, 1),
    }
    return pose, {"ojos": levanta}


def valeria(escala=1.0, raiz=(470, 1920)):
    """Valeria de espaldas: chaqueta, maleta de domicilios, coleta y brazo derecho."""
    m = Marioneta(raiz)
    CH, CH_S = (36, 36, 40), (26, 26, 30)
    PELO = (24, 18, 16)
    c = lienzo(560, 760)
    d = ImageDraw.Draw(c)
    d.polygon([(30, 760), (530, 760), (500, 120), (420, 40), (140, 40), (60, 120)], fill=CH, outline=NEGRO, width=LINEA)
    d.line([(280, 60), (280, 760)], fill=CH_S, width=6)
    c = _trama(c, 300, 760, 14, 0.7)
    m.add("cuerpo", c, (280, 760), None, (0, 0), z=0)
    # brazo derecho (de la pantalla): brazo, antebrazo y mano
    b = lienzo(160, 420)
    ImageDraw.Draw(b).rounded_rectangle([10, 10, 150, 410], 60, fill=CH, outline=NEGRO, width=LINEA)
    m.add("brazo", b, (80, 60), "cuerpo", (470, 140), z=1)
    a = lienzo(110, 380)
    ImageDraw.Draw(a).rounded_rectangle([10, 10, 100, 370], 45, fill=CH, outline=NEGRO, width=LINEA)
    m.add("antebrazo", a, (55, 40), "brazo", (80, 380), z=2)
    mn = lienzo(110, 130)
    ImageDraw.Draw(mn).rounded_rectangle([10, 10, 100, 120], 40, fill=(150, 112, 88), outline=NEGRO, width=LINEA - 2)
    m.add("mano", mn, (55, 20), "antebrazo", (55, 355), z=3)
    # cuello y cabeza (nuca con pelo recogido)
    cu = lienzo(150, 140)
    ImageDraw.Draw(cu).rectangle([15, 0, 135, 140], fill=(130, 96, 74), outline=NEGRO, width=LINEA - 2)
    m.add("cuello", cu, (75, 130), "cuerpo", (280, 60), z=4)
    cab = lienzo(300, 330)
    d = ImageDraw.Draw(cab)
    d.ellipse([10, 10, 290, 320], fill=PELO, outline=NEGRO, width=LINEA)
    for k in range(5):
        d.arc([40 + k * 20, 30, 260 - k * 20, 300], 200, 340, fill=(48, 38, 34), width=4)
    m.add("cabeza", cab, (150, 300), "cuello", (75, 20), z=5)
    # coleta en dos tramos con inercia
    co1 = lienzo(120, 220)
    ImageDraw.Draw(co1).polygon([(15, 10), (105, 10), (90, 210), (30, 210)], fill=PELO, outline=NEGRO, width=5)
    for x in (40, 60, 80):
        ImageDraw.Draw(co1).line([(x, 30), (x - 5 + (x - 60) * 0.2, 200)], fill=(70, 56, 50), width=4)
    ImageDraw.Draw(co1).ellipse([25, 0, 95, 50], fill=(60, 60, 70), outline=NEGRO, width=5)  # liga
    m.add("coleta1", co1, (60, 20), "cabeza", (150, 70), z=6)
    co2 = lienzo(100, 200)
    ImageDraw.Draw(co2).polygon([(20, 5), (80, 5), (55, 195), (45, 195)], fill=PELO, outline=NEGRO, width=5)
    ImageDraw.Draw(co2).line([(50, 10), (50, 180)], fill=(70, 56, 50), width=4)
    m.add("coleta2", co2, (50, 10), "coleta1", (60, 205), z=6)
    # maleta de domicilios sobre la espalda (encima de todo menos la cabeza y la coleta)
    mal = lienzo(520, 480)
    d = ImageDraw.Draw(mal)
    d.rectangle([10, 10, 510, 470], fill=(50, 50, 54), outline=NEGRO, width=LINEA)
    d.rectangle([10, 10, 510, 70], fill=(64, 64, 70), outline=NEGRO, width=LINEA)
    d.rectangle([180, 200, 340, 260], fill=HUESO, outline=NEGRO, width=5)  # etiqueta sin logo
    mal = _trama(mal, 200, 470, 14, 0.6)
    m.add("maleta", mal, (260, 30), "cuerpo", (280, 130), z=5)
    m.piezas["cabeza"].z = 7
    m.piezas["coleta1"].z = 8
    m.piezas["coleta2"].z = 8
    return m.escalar(escala) if escala != 1 else m


def pose_valeria(t, alcanza=(0.9, 2.1)):
    """Respira, mira hacia el panel, levanta la mano hacia los botones y duda."""
    resp = math.sin(2 * math.pi * t / 3.2)
    a, b = alcanza
    sube = suave((t - a) / 0.55) * (1 - suave((t - b) / 0.5))
    duda = math.sin((t - a) * 9) * 3 * sube * suave((t - a - 0.5) / 0.3)
    giro = lambda x: 9 * suave((x - 0.3) / 0.6)
    cab_rot = giro(t) + 1.5 * ruido(t, 2, 0.5)
    # la coleta persigue el movimiento de la cabeza con retraso
    c1 = resorte(lambda x: -giro(x) * 1.6, t, 45, 4.5)
    c2 = resorte(lambda x: -giro(x) * 1.0 + c1 * 0, t, 30, 3.5)
    pose = {
        "cuerpo": (1.2 * ruido(t, 6, 0.4), 0, -5 * resp, 1 + 0.01 * resp, 1 + 0.012 * resp),
        "cuello": (0, 0, 0, 1, 1),
        "cabeza": (cab_rot, 10 * suave((t - 0.3) / 0.6), 0, 1, 1),
        "coleta1": (c1 + 2 * ruido(t, 8, 0.8), 0, 0, 1, 1),
        "coleta2": (c2 * 0.8 + 3 * ruido(t, 9, 0.9), 0, 0, 1, 1),
        "brazo": (-8 - 128 * sube, 0, 0, 1, 1),
        "antebrazo": (6 + 40 * sube + duda, 0, 0, 1, 1),
        "mano": (10 * sube, 0, 0, 1, 1),
        "maleta": (resorte(lambda x: 1.2 * ruido(x, 6, 0.4), t, 30, 5) * 0.8, 0, -4 * resp, 1, 1),
    }
    return pose, {}
