"""Prueba animada de PISO 13: los planos 1 a 9 del episodio 1 (unos 26 s).

Uso: python3 piso13/prueba/arranque.py [--fijas]
  --fijas  solo guarda un cuadro por plano en prueba/arranque_fijas/ (barato).
Necesita las voces cortadas en prueba/voces/ (ver voces.json) y ffmpeg.
Salida: prueba/arranque.mp4 (1080x1920, 30 fps).
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import dibujos as D
import estilo as E
import personajes as PJ

AQUI = Path(__file__).resolve().parent
FPS, W, H, SR = 30, E.W, E.H, 48000
VOCES = json.loads((AQUI / "voces.json").read_text())


def voz(clave):
    return VOCES[clave]


def dur_voz(clave):
    v = voz(clave)
    return v["fin"] - v["inicio"]


# ---------- planos ----------
# cada plano: imágenes (lista de (desde_s, imagen)), duración mínima, voz, efectos
def planos():
    v = D.visor
    lista = [
        dict(n=1, imgs=[(0, v("10", False)), (0.55, v("11", False)), (1.1, v("12", False)), (1.65, v("13"))],
             min=2.6, voz=None, zoom=(1.0, 1.1), sacude=[(1.65, 0.5, 18)], sfx=[("ding", 1.65), ("golpe", 1.65)]),
        dict(n=2, imgs=[(0, "titulo")], min=2.2, voz="e1", zoom=(1.0, 1.04), parpadeo=True, marca=False),
        dict(n=3, imgs=[(0, None)], min=3.0, voz="e2", zoom=(1.02, 1.1), centro=(0.4, 0.45), sfx=[("tictac", 0)]),
        dict(n=4, imgs=[(0, D.entrada())], min=3.0, voz="e3", zoom=(1.12, 1.02), sfx=[("lluvia", 0)]),
        dict(n=5, imgs=[(0, D.celular())], min=2.5, voz="v1", zoom=(1.0, 1.08), sfx=[("noti", 0.1)]),
        dict(n=6, imgs=[(0, None)], min=3.0, voz="e4", zoom=(1.08, 1.0)),
        dict(n=7, imgs=[(0, None)], min=2.5, voz=None, zoom=(1.0, 1.06), sfx=[("zumbido", 0)]),
        dict(n=8, imgs=[(0, None)], min=2.5, voz=None,
             zoom=(1.06, 1.1), sacude=[(0.8, 0.7, 26)], parpadeo_desde=0.8, sfx=[("golpe", 0.8)]),
        dict(n=9, imgs=[(0, D.pasillo())], min=3.5, voz="e5", zoom=(1.0, 1.14), puertas=True, parpadeo=True,
             sfx=[("zumbido", 0)]),
    ]
    t = 0.0
    for p in lista:
        inicio_voz = 0.35 if p["n"] != 9 else 0.9
        if p["voz"]:
            p["t_voz"] = inicio_voz
            p["dur"] = max(p["min"], inicio_voz + dur_voz(p["voz"]) + 0.45)
        else:
            p["dur"] = p["min"]
        if p["n"] == 6:  # al final levanta la cabeza y se le ven los ojos
            p["dur"] += 0.9
        p["t0"] = t
        t += p["dur"]
    animar(lista)
    return lista, t


def animar(lista):
    """Planos con personajes articulados (personajes.py) en lugar de dibujos fijos."""
    por_n = {p["n"]: p for p in lista}
    # plano 3: don Ernesto tras el mostrador
    fondo3 = D.porteria(ernesto=False, mostrador=False).convert("RGBA")
    mostrador = mostrador_rgba()
    er3 = PJ.ernesto(0.28, (400, 1176))
    p3 = por_n[3]

    def a3(t, p=p3):
        pose, al = PJ.pose_ernesto(t, voz(p["voz"]), p["t_voz"])
        img = er3.dibujar(fondo3.copy(), pose, al)
        img.alpha_composite(mostrador)
        return img.convert("RGB")
    p3["anim"] = a3
    # plano 6: primer plano; al terminar de hablar levanta la cabeza
    fondo6 = Image.new("RGBA", (W, H), (22, 22, 26, 255))
    er6 = PJ.ernesto(1.0, (540, 1960))
    p6 = por_n[6]
    fin = p6["t_voz"] + dur_voz(p6["voz"])

    def a6(t, p=p6):
        pose, al = PJ.pose_ernesto(t, voz(p["voz"]), p["t_voz"], mira_arriba=(fin - 0.1, fin + 3))
        return er6.dibujar(fondo6.copy(), pose, al).convert("RGB")
    p6["anim"] = a6
    # planos 7 y 8: Valeria en el ascensor; en el 8 todo se vuelve verde y ella se sobresalta
    f7 = D.ascensor_interior(False, valeria=False).convert("RGBA")
    f8 = D.ascensor_interior(True, valeria=False).convert("RGBA")
    va = PJ.valeria(1.0, (470, 1960))
    d7 = por_n[7]["dur"]

    def a7(t):
        pose, al = PJ.pose_valeria(t, alcanza=(0.8, 2.0))
        return va.dibujar(f7.copy(), pose, al).convert("RGB")

    def a8(t):
        verde = t >= 0.8
        pose, al = PJ.pose_valeria(d7 + t, alcanza=(-9, -8))
        if verde:  # sobresalto: se encoge y gira la cabeza hacia arriba, al visor
            k = PJ.suave((t - 0.8) / 0.15) * (1 - 0.4 * PJ.suave((t - 1.3) / 0.6))
            r, dx, dy, sx, sy = pose["cuerpo"]
            pose["cuerpo"] = (r, dx, dy + 18 * k, sx, sy - 0.02 * k)
            pose["cabeza"] = (pose["cabeza"][0] - 6 * k, pose["cabeza"][1], -14 * k, 1, 1 - 0.06 * k)
        img = va.dibujar((f8 if verde else f7).copy(), pose, al)
        if verde:
            img = Image.blend(img, Image.new("RGBA", (W, H), (*E.VERDE_S, 255)), 0.3)
        return img.convert("RGB")
    por_n[7]["anim"] = a7
    por_n[8]["anim"] = a8


def mostrador_rgba():
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rectangle([0, 1180, W, 1600], fill=(70, 52, 40, 255), outline=E.NEGRO, width=12)
    for y in range(1230, 1600, 70):
        d.line([(0, y), (W, y)], fill=(52, 38, 30), width=4)
    d.polygon([(560, 1180), (900, 1180), (930, 1130), (590, 1130)], fill=E.HUESO, outline=E.NEGRO)
    d.line([(745, 1130), (745, 1180)], fill=E.NEGRO, width=4)
    puntos = E.semitono(Image.linear_gradient("L").resize((W, H)).point(lambda v: max(0, int((v - 150) * 1.6))), 16)
    capa.paste(Image.new("RGBA", (W, H), (*E.NEGRO, 255)), (0, 0), Image.fromarray(
        np.minimum(np.asarray(puntos), np.asarray(capa.getchannel("A")))))
    return capa


# ---------- imagen por cuadro ----------
def titulo(t):
    img = Image.new("RGB", (W, H), E.NEGRO)
    d = ImageDraw.Draw(img)
    d.text((W / 2, H * 0.42), "PISO 13", font=E.fuente(E.BEBAS, 260), anchor="mm", fill=E.VERDE)
    d.text((W / 2, H * 0.42 + 170), "EPISODIO 1 · LA ENTREGA", font=E.fuente(E.BEBAS, 64), anchor="mm", fill=E.HUESO)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((W / 2, H * 0.42), "PISO 13", font=E.fuente(E.BEBAS, 260), anchor="mm", fill=255)
    return E.resplandor(img, m, E.VERDE, 60, 0.9)


def zoom(img, s, centro=(0.5, 0.5), dx=0, dy=0):
    cw, ch = W / s, H / s
    cx, cy = centro[0] * W, centro[1] * H
    x0 = min(max(cx - cw / 2 + dx, 0), W - cw)
    y0 = min(max(cy - ch / 2 + dy, 0), H - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def puertas(img, t):
    """Las puertas del ascensor se abren durante el primer segundo del plano 9."""
    a = min(max(t / 1.0, 0), 1)
    a = a * a * (3 - 2 * a)
    if a >= 1:
        return img
    img = img.copy()
    d = ImageDraw.Draw(img)
    ancho = (W / 2) * (1 - a)
    d.rectangle([0, 0, ancho, H], fill=(70, 72, 76), outline=E.NEGRO, width=12)
    d.rectangle([W - ancho, 0, W, H], fill=(64, 66, 70), outline=E.NEGRO, width=12)
    return img


def subtitulo_actual(p, t):
    if not p["voz"]:
        return None
    v = voz(p["voz"])
    tl = t - p["t_voz"]
    if tl < -0.05 or tl > v["fin"] - v["inicio"] + 0.3:
        return None
    bloques = v["bloques"]
    actual = bloques[0]
    for b in bloques:
        if tl >= b["desde"]:
            actual = b
    return actual["texto"]


GRANOS = [np.random.default_rng(i).normal(0, 9, (H, W, 1)).astype(np.int16) for i in range(6)]


def cuadro(p, t, f):
    base = None
    for desde, im in p["imgs"]:
        if t >= desde:
            base = im
    if "anim" in p:
        base = p["anim"](t)
    if base == "titulo":
        base = titulo(t)
    dur = p["dur"]
    z0, z1 = p["zoom"]
    s = z0 + (z1 - z0) * (t / dur)
    dx = dy = 0
    for desde, largo, amp in p.get("sacude", []):
        if desde <= t < desde + largo:
            k = 1 - (t - desde) / largo
            rng = np.random.default_rng(f)
            dx, dy = rng.uniform(-amp, amp) * k, rng.uniform(-amp, amp) * k
            s = max(s, 1.03)
    img = zoom(base, s, p.get("centro", (0.5, 0.5)), dx, dy)
    if p.get("puertas"):
        img = puertas(img, t)
    if p.get("parpadeo") or (p.get("parpadeo_desde") is not None and t >= p["parpadeo_desde"]):
        rng = np.random.default_rng(f * 7 + 3)
        if rng.random() < 0.09:
            img = Image.eval(img, lambda v: int(v * 0.45))
    d = ImageDraw.Draw(img, "RGBA")
    if p.get("marca", True):
        E.marca(d)
    texto = subtitulo_actual(p, t)
    if texto:
        E.subtitulo(img, texto, clave="13" if "13" in texto else None)
    a = np.asarray(img, dtype=np.int16) + GRANOS[0]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------- sonido ----------
def leer_wav(ruta):
    with wave.open(str(ruta)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a


def sfx(nombre, dur):
    t = np.arange(int(SR * dur)) / SR
    rng = np.random.default_rng(len(nombre))
    if nombre == "ding":
        s = (np.sin(2 * np.pi * 1046 * t) + 0.8 * np.sin(2 * np.pi * 1109 * t)) * np.exp(-t * 2.2) * 0.22
    elif nombre == "golpe":
        s = np.sin(2 * np.pi * 42 * t * (1 - 0.3 * t)) * np.exp(-t * 3) * 0.9
        s += rng.normal(0, 1, t.size) * np.exp(-t * 25) * 0.25
    elif nombre == "tictac":
        s = np.zeros_like(t)
        for k in np.arange(0, dur, 0.5):
            i = int(k * SR)
            n = min(400, s.size - i)
            s[i:i + n] += rng.normal(0, 1, n) * np.exp(-np.arange(n) / 60) * 0.18
    elif nombre == "lluvia":
        n = rng.normal(0, 1, t.size)
        s = np.convolve(n, np.ones(8) / 8, "same") * 0.18
    elif nombre == "noti":
        s = np.zeros_like(t)
        for k, fr in ((0, 880), (0.12, 1320)):
            i = int(k * SR)
            n = min(int(0.1 * SR), s.size - i)
            tt = np.arange(n) / SR
            s[i:i + n] += np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 30) * 0.2
    elif nombre == "zumbido":
        s = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.06
        s += np.convolve(rng.normal(0, 1, t.size), np.ones(40) / 40, "same") * 0.12
    else:
        s = np.zeros_like(t)
    return s


def mezcla(lista, total, ruta):
    n = int(SR * total) + SR
    pista = np.zeros(n, dtype=np.float32)
    t = np.arange(n) / SR
    # drone grave desde el plano 2, con silencio corto al final
    drone = (np.sin(2 * np.pi * 41 * t) + 0.6 * np.sin(2 * np.pi * 55 * t + np.sin(t * 0.7))) * 0.07
    drone *= np.clip((t - lista[1]["t0"]) / 2, 0, 1)
    pista += drone
    for p in lista:
        i0 = int(p["t0"] * SR)
        for nombre, desde in p.get("sfx", []):
            largo = p["dur"] - desde if nombre in ("tictac", "lluvia", "zumbido") else 2.5
            s = sfx(nombre, largo)
            a = i0 + int(desde * SR)
            pista[a:a + s.size] += s[: n - a]
        if p["voz"]:
            v = voz(p["voz"])
            audio = leer_wav(AQUI / "voces" / v["archivo"])
            seg = audio[int(v["inicio"] * SR): int(v["fin"] * SR)]
            a = i0 + int(p["t_voz"] * SR)
            pista[a:a + seg.size] += seg * 1.0
    pista /= max(1.0, np.abs(pista).max() / 0.95)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pista * 32767).astype(np.int16).tobytes())


def main():
    lista, total = planos()
    if "--fijas" in sys.argv:
        out = AQUI / "arranque_fijas"
        out.mkdir(exist_ok=True)
        ims = []
        for p in lista:
            t = p["dur"] * 0.6
            im = cuadro(p, t, int((p["t0"] + t) * FPS))
            im.save(out / f"plano_{p['n']:02d}.jpg", quality=85)
            ims.append(im)
        E.hoja(ims[:5], out / "hoja_a.jpg")
        E.hoja(ims[5:], out / "hoja_b.jpg")
        print("fijas listas; duración total", round(total, 2), "s")
        return
    wav = AQUI / "arranque.wav"
    mezcla(lista, total, wav)
    salida = AQUI / "arranque.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "24",
           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(total * FPS)
    for f in range(nf):
        tg = f / FPS
        p = next(p for p in reversed(lista) if tg >= p["t0"])
        proc.stdin.write(cuadro(p, tg - p["t0"], f).tobytes())
    proc.stdin.close()
    proc.wait()
    print("listo:", salida, round(total, 2), "s")


if __name__ == "__main__":
    main()
