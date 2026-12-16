"""Piezas compartidas por todos los modos de video (bolas y futuros retos).

Un modo nuevo (seguir el punto, tocar al ritmo, test yourself...) solo tiene que:
  1. dibujar cada cuadro como una imagen PIL de ancho x alto,
  2. pasarla a `Video.escribir`,
  3. ir guardando sus sonidos en una `Pista` (notas sintetizadas, sin servicios externos),
  4. llamar a `Video.cerrar(pista)` para unir imagen y audio.
"""
import math
import os
import subprocess
import wave

import numpy as np
from PIL import ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))

ESCALAS = {
    "pentatonica": [0, 2, 4, 7, 9],
    "mayor": [0, 2, 4, 5, 7, 9, 11],
    "menor": [0, 2, 3, 5, 7, 8, 10],
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def suave(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def cargar_fuente(tam):
    ruta = os.path.join(AQUI, "fuentes", "InterDisplay-Black.otf")
    if os.path.exists(ruta):
        return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default(tam)


def texto_centrado(d, ancho, y, txt, fuente, color, sombra=True):
    bb = d.textbbox((0, 0), txt, font=fuente)
    x = (ancho - (bb[2] - bb[0])) / 2 - bb[0]
    if sombra:
        d.text((x + 4, y + 5), txt, font=fuente, fill=(0, 0, 0))
    d.text((x, y), txt, font=fuente, fill=color)


class Pista:
    """Audio estéreo sintetizado en memoria."""

    def __init__(self, duracion, sr=44100):
        self.sr = sr
        self.n = int(duracion * sr) + sr
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.duracion = duracion
        self._cache = {}

    def nota(self, midi, dur, dec, armonico=0.3):
        key = (midi, dur, dec, armonico)
        if key not in self._cache:
            f = 440 * 2 ** ((midi - 69) / 12)
            t = np.arange(int(dur * self.sr)) / self.sr
            env = np.minimum(1, t / 0.003) * np.exp(-t / dec)
            self._cache[key] = env * (np.sin(2 * np.pi * f * t) + armonico * np.sin(4 * np.pi * f * t)
                                      + 0.12 * np.sin(6 * np.pi * f * t))
        return self._cache[key]

    def poner(self, sig, t0, pan=0.5, vol=1.0):
        i = int(t0 * self.sr)
        if i >= self.n or i < 0:
            return
        j = min(self.n, i + len(sig))
        pan = min(1, max(0, pan))
        self.L[i:j] += sig[:j - i] * vol * math.cos(pan * math.pi / 2)
        self.R[i:j] += sig[:j - i] * vol * math.sin(pan * math.pi / 2)

    def guardar(self, ruta, vol=0.8):
        n = int(self.duracion * self.sr)
        est = np.stack([self.L[:n], self.R[:n]], 1)
        pico = np.percentile(np.abs(est), 99.9) or 1
        est = np.tanh(est / pico * 0.9) * vol
        with wave.open(ruta, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(self.sr)
            w.writeframes((est * 32767).astype("<i2").tobytes())


class Video:
    """Recibe cuadros PIL y los codifica en H.264 con ffmpeg."""

    def __init__(self, salida, ancho, alto, fps):
        os.makedirs(os.path.dirname(os.path.abspath(salida)) or ".", exist_ok=True)
        self.salida = salida
        self.tmp = salida + ".sinaudio.mp4"
        self.size = (ancho, alto)
        self.ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
             "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", self.tmp],
            stdin=subprocess.PIPE)

    def escribir(self, im):
        if im.size != self.size:
            im = im.resize(self.size)
        self.ff.stdin.write(im.convert("RGB").tobytes())

    def cerrar(self, pista, vol=0.8):
        self.ff.stdin.close()
        self.ff.wait()
        wav = self.salida + ".wav"
        pista.guardar(wav, vol)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.tmp, "-i", wav,
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", self.salida], check=True)
        os.remove(self.tmp)
        os.remove(wav)


# ---------------------------------------------------------------- estilo Testron

TESTRON = {
    "fondo": ["#06060b", "#1b1236"],
    "amarillo": (255, 214, 10),
    "rojo": (255, 59, 107),
    "blanco": (255, 255, 255),
    "gris": (120, 120, 150),
    "paleta": [(255, 214, 10), (255, 59, 107), (76, 201, 240), (61, 220, 151), (177, 92, 255)],
}


def fondo_testron(ancho, alto, centro=None, colores=None):
    """Degradado radial oscuro con líneas de escaneo tenues (look de Testron)."""
    import numpy as np
    from PIL import Image
    colores = colores or TESTRON["fondo"]
    cx, cy = centro or (ancho / 2, alto * 0.54)
    y, x = np.mgrid[0:alto, 0:ancho].astype(np.float32)
    c1 = np.array(hex_rgb(colores[0]), np.float32)
    c2 = np.array(hex_rgb(colores[1]), np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / (alto * 0.7)
    k = np.clip(1 - d, 0, 1)[..., None]
    img = c1 * (1 - k) + c2 * k
    img[::4] *= 0.93   # líneas de escaneo
    return Image.fromarray(img.astype(np.uint8), "RGB")


def fuente_que_quepa(d, txt, tam, ancho_max, minimo=36):
    while tam > minimo:
        f = cargar_fuente(tam)
        bb = d.textbbox((0, 0), txt, font=f)
        if bb[2] - bb[0] <= ancho_max:
            return f
        tam -= 4
    return cargar_fuente(minimo)


def marca(d, ancho, y=70):
    """Firma TESTRON arriba, en rojo."""
    f = cargar_fuente(34)
    txt = "T E S T R O N"
    bb = d.textbbox((0, 0), txt, font=f)
    x = (ancho - (bb[2] - bb[0])) / 2
    d.text((x, y), txt, font=f, fill=TESTRON["rojo"])
    d.line((x - 70, y + 22, x - 20, y + 22), fill=TESTRON["rojo"], width=3)
    d.line((x + bb[2] - bb[0] + 20, y + 22, x + bb[2] - bb[0] + 70, y + 22), fill=TESTRON["rojo"], width=3)


def cartel(im, lineas, alfa, yc, alto_caja=190):
    """Franja oscura con textos grandes centrados. lineas = [(texto, fuente, color)]."""
    from PIL import Image, ImageDraw
    if alfa <= 0:
        return im
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    W = im.size[0]
    a = int(255 * min(1, alfa))
    d.rectangle((0, yc - alto_caja, W, yc + alto_caja), fill=(6, 6, 12, int(235 * min(1, alfa))))
    alturas = [d.textbbox((0, 0), t, font=f) for t, f, _ in lineas]
    total = sum(b[3] - b[1] for b in alturas) + 30 * (len(lineas) - 1)
    y = yc - total / 2
    for (txt, f, col), bb in zip(lineas, alturas):
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        d.text((x, y - bb[1]), txt, font=f, fill=(*col, a), stroke_width=4, stroke_fill=(0, 0, 0, a))
        y += (bb[3] - bb[1]) + 30
    return Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB")


def silbido(sr, dur=0.25, f1=300, f2=1400, seed=0):
    """Whoosh: ruido con un barrido de tono."""
    import numpy as np
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = f1 + (f2 - f1) * (t / dur)
    fase = 2 * np.pi * np.cumsum(f) / sr
    ruido = np.random.default_rng(seed).standard_normal(n)
    env = np.sin(np.pi * t / dur) ** 2
    return env * (0.5 * np.sin(fase) * 0.4 + 0.6 * ruido * (0.5 + 0.5 * np.sin(fase * 0.5)))


def zumbido_error(pista, t, base=50, vol=0.35):
    for i, st in enumerate([0, -1, -5]):
        pista.poner(pista.nota(base - 12 + st, 0.6, 0.25, 0.6), t + 0.14 * i, 0.5, vol)


def acierto(pista, t, base=62, vol=0.3):
    for i, st in enumerate([0, 4, 7, 12]):
        pista.poner(pista.nota(base + st, 0.7, 0.25), t + 0.07 * i, 0.5, vol)


def tic(pista, t, fuerte=False, base=62):
    pista.poner(pista.nota(base + 31, 0.05, 0.012, 0.0), t, 0.5, 0.3 if fuerte else 0.12)


def ejecutar(salida, T, dibujar, pista, ancho=1080, alto=1920, fps=60, argv=None):
    """Renderiza un video guionizado. dibujar(t) -> imagen PIL.
    Con '--cuadro SEG' en la línea de comandos solo guarda esa imagen fija."""
    import sys
    argv = sys.argv[1:] if argv is None else argv
    if "--cuadro" in argv:
        seg = float(argv[argv.index("--cuadro") + 1])
        ruta = salida.replace(".mp4", f"_{seg:g}s.jpg")
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        dibujar(seg).save(ruta, quality=88)
        print(ruta)
        return
    video = Video(salida, ancho, alto, fps)
    n = int(round(T * fps))
    for f in range(n):
        video.escribir(dibujar(f / fps))
    video.cerrar(pista)
    print("Listo:", salida, f"({T:.1f}s)")
