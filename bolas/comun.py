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
