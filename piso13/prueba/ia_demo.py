"""Demo con ilustraciones de IA (prueba/ia/*.png) animadas por código: visor, don Ernesto y pasillo.

Uso: python3 piso13/prueba/ia_demo.py  ->  prueba/ia_demo.mp4 y prueba/ia_comparacion.jpg
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import estilo as E

AQUI = Path(__file__).resolve().parent
W, H, FPS, SR = E.W, E.H, 30, 48000
VOCES = json.loads((AQUI / "voces.json").read_text())


def cubrir(img, caja):
    """Recorta la caja (fracciones x0, y0, x1, y1) y la ajusta a 9:16 rellenando."""
    w, h = img.size
    x0, y0, x1, y1 = caja[0] * w, caja[1] * h, caja[2] * w, caja[3] * h
    cw, ch = x1 - x0, y1 - y0
    if cw / ch > W / H:
        nw = ch * W / H
        x0 += (cw - nw) / 2
        cw = nw
    else:
        nh = cw * H / W
        y0 += (ch - nh) / 2
        ch = nh
    # se guarda 1,15 veces más grande para tener margen de zoom con nitidez
    return img.convert("RGB").resize((int(W * 1.15), int(H * 1.15)), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


VISOR = cubrir(Image.open(AQUI / "ia/visor.png"), (0.12, 0.03, 0.88, 0.75))
ERNESTO = cubrir(Image.open(AQUI / "ia/ernesto.png"), (0.035, 0.03, 0.965, 0.97))
PASILLO = cubrir(Image.open(AQUI / "ia/pasillo.png"), (0.035, 0.03, 0.965, 0.97))


def mascara_verde(img):
    a = np.asarray(img, dtype=np.int16)
    m = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 30) * 3, 0, 255).astype(np.uint8)
    return Image.fromarray(m).filter(ImageFilter.GaussianBlur(2))


VERDE_P = mascara_verde(PASILLO)
VERDE_V = mascara_verde(VISOR)
GRANO = np.random.default_rng(0).normal(0, 7, (H, W, 1)).astype(np.int16)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def camara(img, s, cx=0.5, cy=0.5, dx=0, dy=0):
    bw, bh = img.size
    cw, ch = bw / (1.15 * s) * 1.0, bh / (1.15 * s)
    x0 = min(max(cx * bw - cw / 2 + dx, 0), bw - cw)
    y0 = min(max(cy * bh - ch / 2 + dy, 0), bh - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def apagar(img, mascara, k):
    """Baja la luz verde (k=1 encendida, 0 apagada) y oscurece todo un poco con ella."""
    if k >= 0.999:
        return img
    oscuro = Image.eval(img, lambda v: int(v * (0.35 + 0.45 * k)))
    sin_verde = Image.composite(Image.eval(img, lambda v: int(v * 0.25)), img, mascara)
    return Image.blend(oscuro, sin_verde, 0.5)


PLANOS = [
    dict(nombre="visor", dur=3.0, voz=None),
    dict(nombre="ernesto", dur=None, voz="e4"),
    dict(nombre="pasillo", dur=None, voz="e5"),
]
T_VOZ = 0.4
for p in PLANOS:
    if p["voz"]:
        v = VOCES[p["voz"]]
        p["dur"] = T_VOZ + (v["fin"] - v["inicio"]) + 0.8
t = 0
for p in PLANOS:
    p["t0"] = t
    t += p["dur"]
TOTAL = t

rng = np.random.default_rng(5)
POLVO = np.stack([rng.uniform(0.15, 0.85, 90), rng.uniform(0.05, 0.75, 90), rng.uniform(0.5, 2.0, 90)], 1)


def luz(t, f):
    r = np.random.default_rng(f * 31)
    return 1.0 if r.random() > 0.1 else 0.3


def subt(p, tl):
    if not p["voz"]:
        return None
    v = VOCES[p["voz"]]
    x = tl - T_VOZ
    if x < -0.05 or x > v["fin"] - v["inicio"] + 0.4:
        return None
    txt = v["bloques"][0]["texto"]
    for b in v["bloques"]:
        if x >= b["desde"]:
            txt = b["texto"]
    return txt


def cuadro(f):
    tg = f / FPS
    p = next(p for p in reversed(PLANOS) if tg >= p["t0"])
    tl, u = tg - p["t0"], (tg - p["t0"]) / p["dur"]
    if p["nombre"] == "visor":
        k = luz(tl, f)
        base = apagar(VISOR, VERDE_V, k)
        s = 1.0 + 0.35 * suave(u)
        dx = dy = 0
        if 1.2 <= tl < 1.8:
            q = 1 - (tl - 1.2) / 0.6
            dx, dy = np.random.default_rng(f).uniform(-18, 18, 2) * q
        img = camara(base, s, 0.5, 0.18 + 0.0 * u, dx, dy)
    elif p["nombre"] == "ernesto":
        s = 1.0 + 0.1 * suave(u)
        img = camara(ERNESTO, s, 0.55, 0.42, 4 * np.sin(tl * 1.2), 3 * np.sin(tl))
        # la lámpara titila un poco
        if np.random.default_rng(f * 7).random() < 0.06:
            img = Image.eval(img, lambda v: int(v * 0.85))
    else:
        k = luz(tl, f)
        base = apagar(PASILLO, VERDE_P, k)
        s = 1.0 + 0.22 * suave(u)
        img = camara(base, s, 0.5 + 0.004 * np.sin(tl * 1.3), 0.45, 5 * np.sin(tl * 1.3), 3 * np.sin(tl * 1.1))
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for x, y, z in POLVO:
            px = (x + 0.01 * np.sin(tl * 0.7 + z * 5)) * W
            py = ((y + 0.012 * tl * z) % 0.8) * H
            r = 1.5 * z
            d.ellipse([px - r, py - r, px + r, py + r], fill=(*E.VERDE, int(170 * k)))
        capa = capa.filter(ImageFilter.GaussianBlur(1))
        img.paste(capa, (0, 0), capa)
    d = ImageDraw.Draw(img, "RGBA")
    E.marca(d)
    txt = subt(p, tl)
    if txt:
        E.subtitulo(img, txt, clave="13" if "13" in txt else None)
    a = np.asarray(img, dtype=np.int16) + GRANO
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def leer_wav(ruta):
    with wave.open(str(ruta)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def audio(ruta):
    n = int(SR * TOTAL) + SR
    t = np.arange(n) / SR
    pista = (np.sin(2 * np.pi * 41 * t) + 0.6 * np.sin(2 * np.pi * 55 * t)) * 0.06
    pista += np.convolve(np.random.default_rng(1).normal(0, 1, n), np.ones(40) / 40, "same") * 0.06
    i = int(1.2 * SR)
    tt = t[: n - i]
    pista[i:] += np.sin(2 * np.pi * 42 * tt * (1 - 0.3 * tt)) * np.exp(-tt * 3) * 0.8
    for p in PLANOS:
        if p["voz"]:
            v = VOCES[p["voz"]]
            a = leer_wav(AQUI / "voces" / v["archivo"])[int(v["inicio"] * SR): int(v["fin"] * SR)]
            j = int((p["t0"] + T_VOZ) * SR)
            pista[j:j + a.size] += a
    pista /= np.abs(pista).max() / 0.9
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((pista * 32767).astype(np.int16).tobytes())


def comparacion():
    viejos = [Image.open(AQUI / n) for n in ("01_visor.png", "02_pasillo.png")]
    import dibujos as D
    viejos.append(D.ernesto_cerca())
    nuevos = [cuadro(int((p["t0"] + p["dur"] * 0.5) * FPS)) for p in PLANOS]
    w, h = 300, 533
    hoja = Image.new("RGB", (w * 3 + 80, h * 2 + 140), (20, 20, 20))
    d = ImageDraw.Draw(hoja)
    f = E.fuente(E.BEBAS, 44)
    d.text((20, 15), "ANTES: DIBUJO POR CÓDIGO", font=f, fill=E.HUESO)
    d.text((20, h + 80), "AHORA: ILUSTRACIÓN IA + MOVIMIENTO POR CÓDIGO", font=f, fill=E.VERDE)
    for i, im in enumerate(viejos):
        hoja.paste(im.resize((w, h)), (20 + i * (w + 20), 60))
    for i, im in enumerate(nuevos):
        hoja.paste(im.resize((w, h)), (20 + i * (w + 20), h + 125))
    hoja.save(AQUI / "ia_comparacion.jpg", quality=88)


def main():
    comparacion()
    wav = AQUI / "ia_demo.wav"
    audio(wav)
    salida = AQUI / "ia_demo.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
           "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)):
        proc.stdin.write(cuadro(f).tobytes())
    proc.stdin.close(); proc.wait()
    print("listo", salida, round(TOTAL, 2), "s")


if __name__ == "__main__":
    main()
