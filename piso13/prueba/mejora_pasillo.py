"""Demostración de animación 2D mejorada por código: el plano 9 (pasillo del 13).

Capas separadas y cámara con inercia, polvo en la luz verde, parpadeo real de
las lámparas y un susto: en un apagón, la silueta aparece más cerca.
Uso: python3 piso13/prueba/mejora_pasillo.py  ->  prueba/mejora_pasillo.mp4 (7 s)
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import estilo as E

AQUI = Path(__file__).resolve().parent
W, H, FPS, DUR = E.W, E.H, 30, 7.0
F, VX, VY, S = 700, 540, 860, 1.45

fondo_on = E.pasillo(textos=False, silueta=False)
# versión con las lámparas casi apagadas: más oscura y menos verde
a = np.asarray(fondo_on, dtype=np.float32)
gris = a.mean(axis=2, keepdims=True)
fondo_off = Image.fromarray(np.clip((a * 0.35 + gris * 0.25) * 0.55, 0, 255).astype(np.uint8))
GRANO = np.random.default_rng(0).normal(0, 9, (H, W, 1)).astype(np.int16)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def silueta(capa, z, alfa=255):
    """Silueta a profundidad z (más chica = más cerca), con contorno verde de la luz."""
    d = ImageDraw.Draw(capa)
    cx, base = VX, VY + S * F / z
    e = F / z
    cuerpo = [(cx - 0.3 * e, base), (cx + 0.3 * e, base), (cx + 0.24 * e, base - 1.6 * e), (cx - 0.24 * e, base - 1.6 * e)]
    cab = [cx - 0.16 * e, base - 1.95 * e, cx + 0.16 * e, base - 1.6 * e]
    borde = max(2, int(e * 0.02))
    d.polygon(cuerpo, fill=(*E.NEGRO, alfa), outline=(*E.VERDE_S, alfa), width=borde)
    d.ellipse(cab, fill=(*E.NEGRO, alfa), outline=(*E.VERDE_S, alfa), width=borde)


# polvo: posición 3D, se mueve despacio y brilla cerca de la luz
rng = np.random.default_rng(13)
N = 140
polvo = np.stack([rng.uniform(-1.4, 1.4, N), rng.uniform(-1.4, 1.2, N), rng.uniform(1.0, 8.5, N)], 1)
vel = np.stack([rng.normal(0, 0.03, N), rng.normal(0.02, 0.02, N), np.zeros(N)], 1)


def luz(t):
    """1 = encendida, 0 = apagada. Parpadeo nervioso y un apagón de 0,5 s en t=4,0."""
    if 4.0 <= t < 4.5:
        return 0.0
    r = np.random.default_rng(int(t * FPS) * 31)
    base = 1.0 if r.random() > 0.08 else 0.25
    if 3.6 <= t < 4.0:
        base = 1.0 if r.random() > 0.45 else 0.1
    return base


def cuadro(f):
    t = f / FPS
    k = luz(t)
    img = Image.blend(fondo_off, fondo_on, k)
    # silueta: al fondo hasta el apagón, después mucho más cerca
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    z = 8.6 if t < 4.5 else 3.2
    silueta(capa, z, 255)
    img.paste(capa, (0, 0), capa)
    # polvo con parallax (se dibuja en coordenadas de cámara)
    pos = polvo + vel * t
    cam_z = 0.35 * suave(t / DUR)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for x, y, z in pos:
        zz = z - cam_z
        if zz < 0.6:
            continue
        sx, sy = VX + x * F / zz, VY + y * F / zz
        r = max(1.0, 4.5 / zz)
        brillo = int(220 * k * min(1, 2.2 / zz + 0.3))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(*E.VERDE, brillo))
    capa = capa.filter(ImageFilter.GaussianBlur(1.2))
    img.paste(capa, (0, 0), capa)
    # cámara: avance lento con inercia y balanceo de mano; sacudida tras el susto
    s = 1.0 + 0.12 * suave(t / DUR)
    dx = 6 * np.sin(t * 1.3) + 3 * np.sin(t * 2.9 + 1)
    dy = 4 * np.sin(t * 1.1 + 2)
    if 4.5 <= t < 5.2:
        q = 1 - (t - 4.5) / 0.7
        s += 0.05 * q
        dx += np.random.default_rng(f).uniform(-22, 22) * q
        dy += np.random.default_rng(f + 1).uniform(-22, 22) * q
    cw, ch = W / s, H / s
    x0 = min(max(VX - cw / 2 + dx, 0), W - cw)
    y0 = min(max(VY - ch / 2 + dy - 40, 0), H - ch)
    img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    # aberración cromática leve en el susto
    if 4.5 <= t < 4.8:
        r, g, b = img.split()
        img = Image.merge("RGB", (r.transform(img.size, Image.AFFINE, (1, 0, 8, 0, 1, 0)), g, b))
    d = ImageDraw.Draw(img, "RGBA")
    E.marca(d)
    if 0.6 < t < 3.6:
        E.subtitulo(img, "En este edificio hay una regla:")
    elif t >= 5.0:
        E.subtitulo(img, "uno no se baja en el 13.", clave="13")
    a = np.asarray(img, dtype=np.int16) + GRANO
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    # sonido: zumbido que se corta con la luz y golpe en el susto
    sr = 48000
    t = np.arange(int(sr * DUR)) / sr
    k = np.array([luz(x) for x in np.arange(0, DUR, 1 / FPS)])
    env = np.repeat(k, sr // FPS)[: t.size]
    env = np.convolve(env, np.ones(200) / 200, "same")
    zum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.08 * env
    zum += np.convolve(np.random.default_rng(1).normal(0, 1, t.size), np.ones(40) / 40, "same") * 0.1 * env
    drone = (np.sin(2 * np.pi * 41 * t) + 0.6 * np.sin(2 * np.pi * 55 * t)) * 0.06
    golpe = np.zeros_like(t)
    i = int(4.5 * sr)
    tt = t[: t.size - i]
    golpe[i:] = np.sin(2 * np.pi * 40 * tt * (1 - 0.3 * tt)) * np.exp(-tt * 3) * 0.9
    pista = zum + drone + golpe
    pista /= np.abs(pista).max() / 0.9
    wav = AQUI / "mejora_pasillo.wav"
    import wave
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((pista * 32767).astype(np.int16).tobytes())
    salida = AQUI / "mejora_pasillo.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
           "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        proc.stdin.write(cuadro(f).tobytes())
    proc.stdin.close(); proc.wait()
    print("listo", salida)


if __name__ == "__main__":
    main()
