"""Prueba de estilo de PISO 13: tres imágenes fijas hechas solo con código.

Uso: python3 piso13/prueba/estilo.py
Genera piso13/prueba/01_visor.png, 02_pasillo.png, 03_regla.png y hoja.jpg.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
ID = json.loads((RAIZ / "identidad/identidad.json").read_text())
P = ID["paleta"]
W, H = 1080, 1920
BEBAS = str(RAIZ / "identidad/fuentes/BebasNeue-Regular.ttf")
OSWALD = str(RAIZ / "identidad/fuentes/Oswald.ttf")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


NEGRO, TINTA, GRIS_OSC, GRIS, HUESO = (rgb(P[k]) for k in ("negro", "tinta", "gris_oscuro", "gris_medio", "hueso"))
VERDE, VERDE_S, ROJO = rgb(P["verde_13"]), rgb(P["verde_13_sombra"]), rgb(P["rojo_visor"])


def fuente(ruta, tam, peso=None):
    f = ImageFont.truetype(ruta, tam)
    if peso:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


def semitono(mascara, celda=16, color=NEGRO):
    """Tramas de puntos: más oscuro en la máscara = puntos más grandes."""
    m = np.asarray(mascara.convert("L"), dtype=np.float32) / 255.0
    capa = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(capa)
    for y in range(0, H, celda):
        off = celda // 2 if (y // celda) % 2 else 0
        for x in range(-celda, W, celda):
            cx, cy = x + off, y
            v = m[min(cy, H - 1), min(max(cx, 0), W - 1)]
            r = v * celda * 0.62
            if r > 0.8:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    return capa


def grano(img, fuerza=14, semilla=13):
    rng = np.random.default_rng(semilla)
    a = np.asarray(img, dtype=np.int16)
    n = rng.normal(0, fuerza, (H, W, 1)).astype(np.int16)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def resplandor(img, forma, color, radio=60, fuerza=1.0):
    capa = Image.new("RGB", (W, H), (0, 0, 0))
    capa.paste(Image.new("RGB", (W, H), color), mask=forma)
    capa = capa.filter(ImageFilter.GaussianBlur(radio))
    if fuerza != 1.0:
        capa = Image.eval(capa, lambda v: int(min(255, v * fuerza)))
    return ImageChops.screen(img, capa)


def marca(d, ep="EP 01"):
    f = fuente(BEBAS, 46)
    d.text((60, 70), "PISO 13", font=f, fill=HUESO + (180,))
    d.text((W - 60, 70), ep, font=f, fill=HUESO + (180,), anchor="ra")


def subtitulo(img, texto, clave=None):
    d = ImageDraw.Draw(img)
    f = fuente(OSWALD, 58, 600)
    y = int(H * 0.68)
    palabras = texto.split()
    anchos = [d.textlength(p + " ", font=f) for p in palabras]
    x = (W - sum(anchos)) / 2
    for p, a in zip(palabras, anchos):
        color = VERDE if clave and clave in p else HUESO
        d.text((x, y), p, font=f, fill=color, stroke_width=6, stroke_fill=NEGRO, anchor="lm")
        x += a


def visor():
    img = Image.new("RGB", (W, H), GRIS_OSC)
    d = ImageDraw.Draw(img, "RGBA")
    # placa de acero con rayones
    placa = (170, 260, 910, 1640)
    d.rectangle(placa, fill=(92, 92, 98), outline=NEGRO, width=10)
    rng = np.random.default_rng(3)
    for _ in range(70):
        x0 = rng.integers(placa[0] + 20, placa[2] - 20)
        y0 = rng.integers(placa[1] + 20, placa[3] - 20)
        d.line([(x0, y0), (x0 + rng.integers(-120, 120), y0 + rng.integers(-30, 30))], fill=(150, 150, 156, 90), width=2)
    # visor
    vis = (300, 360, 780, 640)
    d.rectangle(vis, fill=NEGRO, outline=NEGRO, width=10)
    numero = Image.new("L", (W, H), 0)
    fn = fuente(BEBAS, 300)
    ImageDraw.Draw(numero).text(((vis[0] + vis[2]) / 2, (vis[1] + vis[3]) / 2 + 10), "13", font=fn, anchor="mm", fill=255)
    img.paste(Image.new("RGB", (W, H), VERDE), mask=numero)
    img = resplandor(img, numero, VERDE, 45, 1.3)
    d = ImageDraw.Draw(img, "RGBA")
    # botones 1-12 apagados
    fb = fuente(BEBAS, 64)
    for i in range(12):
        n = 12 - i
        col, fila = i % 2, i // 2
        cx, cy = 420 + col * 240, 790 + fila * 135
        d.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=(60, 60, 66), outline=NEGRO, width=8)
        d.text((cx, cy + 3), str(n), font=fb, anchor="mm", fill=(170, 170, 175))
    # luz verde que entra desde arriba y sombras en trama
    luz = Image.linear_gradient("L").resize((W, H))
    img = Image.composite(img, Image.new("RGB", (W, H), VERDE_S), Image.eval(luz, lambda v: 255 - int(v * 0.25)))
    sombra = Image.linear_gradient("L").resize((W, H))
    dots = semitono(Image.eval(sombra, lambda v: max(0, int((v - 120) * 1.5))), 18)
    img.paste(Image.new("RGB", (W, H), NEGRO), mask=dots)
    d = ImageDraw.Draw(img, "RGBA")
    marca(d)
    subtitulo(img, "El ascensor sabe adónde va.")
    return grano(img)


def pasillo(textos=True, silueta=True):
    F, VX, VY = 700, 540, 860
    img = Image.new("RGB", (W, H), NEGRO)
    d = ImageDraw.Draw(img, "RGBA")

    def p(X, Y, Z):
        return (VX + X * F / Z, VY + Y * F / Z)

    A, T, S, FONDO = 1.5, -1.45, 1.45, 9.0  # ancho medio, techo, suelo, profundidad
    cerca = 0.5
    # suelo, techo y paredes
    d.polygon([p(-A, S, cerca), p(A, S, cerca), p(A, S, FONDO), p(-A, S, FONDO)], fill=(40, 38, 36))
    d.polygon([p(-A, T, cerca), p(A, T, cerca), p(A, T, FONDO), p(-A, T, FONDO)], fill=(22, 22, 24))
    d.polygon([p(-A, T, cerca), p(-A, S, cerca), p(-A, S, FONDO), p(-A, T, FONDO)], fill=(70, 72, 70))
    d.polygon([p(A, T, cerca), p(A, S, cerca), p(A, S, FONDO), p(A, T, FONDO)], fill=(58, 60, 58))
    d.polygon([p(-A, T, FONDO), p(A, T, FONDO), p(A, S, FONDO), p(-A, S, FONDO)], fill=(30, 30, 32))
    # alfombra
    d.polygon([p(-0.8, S, cerca), p(0.8, S, cerca), p(0.8, S, FONDO), p(-0.8, S, FONDO)], fill=(52, 30, 30))
    # puertas en las dos paredes
    fp = fuente(BEBAS, 40)
    numero = 1
    for z0 in (1.6, 3.4, 5.2, 7.0):
        for lado in (-1, 1):
            X = lado * A
            z1 = z0 + 0.9
            puerta = [p(X, -0.75, z0), p(X, S, z0), p(X, S, z1), p(X, -0.75, z1)]
            d.polygon(puerta, fill=(26, 24, 24), outline=NEGRO)
            d.line(puerta + [puerta[0]], fill=NEGRO, width=max(3, int(16 / z0)))
            # placa rayada
            pz = z0 + 0.45
            a, b = p(X, -0.55, pz - 0.18), p(X, -0.4, pz + 0.18)
            caja = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
            d.rectangle(caja, fill=(150, 140, 110))
            for k in range(3):
                d.line([(caja[0], caja[1] + k * 4 + 2), (caja[2], caja[3] - k * 4 - 2)], fill=NEGRO, width=2)
            numero += 1
    # rendija verde bajo la puerta del fondo a la izquierda (13-03)
    rendija = Image.new("L", (W, H), 0)
    ImageDraw.Draw(rendija).polygon([p(-A, S - 0.03, 7.0), p(-A, S, 7.0), p(-A, S, 7.9), p(-A, S - 0.03, 7.9)], fill=255)
    # luces del techo
    luces = Image.new("L", (W, H), 0)
    dl = ImageDraw.Draw(luces)
    for z in (1.2, 2.9, 4.6, 6.3, 8.0):
        dl.polygon([p(-0.35, T, z), p(0.35, T, z), p(0.35, T, z + 0.45), p(-0.35, T, z + 0.45)], fill=255)
    # tono verde general, luego luces y resplandor
    img = Image.blend(img, Image.new("RGB", (W, H), VERDE_S), 0.28)
    img.paste(Image.new("RGB", (W, H), VERDE), mask=luces)
    img.paste(Image.new("RGB", (W, H), VERDE), mask=rendija)
    img = resplandor(img, luces, VERDE, 120, 0.9)
    img = resplandor(img, rendija, VERDE, 25, 1.4)
    d = ImageDraw.Draw(img, "RGBA")
    # silueta al fondo del pasillo
    cx, base = p(0, S, 8.6)
    if not silueta:
        esc = 0
    esc = F / 8.6
    d.ellipse([cx - 0.16 * esc, base - 1.95 * esc, cx + 0.16 * esc, base - 1.6 * esc], fill=NEGRO)
    d.polygon([(cx - 0.3 * esc, base), (cx + 0.3 * esc, base), (cx + 0.24 * esc, base - 1.6 * esc), (cx - 0.24 * esc, base - 1.6 * esc)], fill=NEGRO)
    # viñeta en trama hacia los bordes
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - VX) / W) ** 2 + ((yy - VY) / H) ** 2)
    vin = Image.fromarray(np.clip((dist - 0.25) * 420, 0, 255).astype(np.uint8))
    img.paste(Image.new("RGB", (W, H), NEGRO), mask=semitono(vin, 16))
    img = Image.composite(Image.new("RGB", (W, H), NEGRO), img, Image.eval(vin, lambda v: int(v * 0.55)))
    if not textos:
        return img
    d = ImageDraw.Draw(img, "RGBA")
    marca(d)
    subtitulo(img, "Uno no se baja en el 13.", clave="13")
    return grano(img)


def regla():
    img = Image.new("RGB", (W, H), NEGRO)
    d = ImageDraw.Draw(img, "RGBA")
    marca(d)
    fe = fuente(BEBAS, 92)
    x0, y0 = 90, 640
    d.rectangle([x0, y0, x0 + 330, y0 + 112], fill=VERDE)
    d.text((x0 + 22, y0 + 58), "REGLA 1", font=fe, fill=NEGRO, anchor="lm")
    ft = fuente(BEBAS, 150)
    for i, linea in enumerate(["NUNCA DIGAS", "TU NOMBRE EN", "EL PISO 13."]):
        d.text((x0, y0 + 170 + i * 150), linea, font=ft, fill=HUESO)
    # placa rayada abajo
    pl = (x0, 1290, x0 + 520, 1400)
    d.rectangle(pl, fill=(150, 140, 110), outline=HUESO, width=4)
    d.text((pl[0] + 24, (pl[1] + pl[3]) / 2), "13-03", font=fuente(BEBAS, 80), fill=NEGRO, anchor="lm")
    for k in range(7):
        d.line([(pl[0] + 210, pl[1] + 18 + k * 12), (pl[2] - 20, pl[1] + 10 + k * 13 + (k % 2) * 8)], fill=NEGRO, width=4)
    return grano(img, 18)


def hoja(imgs, ruta):
    w, h = 360, 640
    hj = Image.new("RGB", (w * len(imgs) + 20 * (len(imgs) + 1), h + 40), (20, 20, 20))
    for i, im in enumerate(imgs):
        hj.paste(im.resize((w, h), Image.LANCZOS), (20 + i * (w + 20), 20))
    hj.save(ruta, quality=88)


if __name__ == "__main__":
    salidas = {"01_visor.png": visor(), "02_pasillo.png": pasillo(), "03_regla.png": regla()}
    for nombre, im in salidas.items():
        im.save(AQUI / nombre)
    hoja(list(salidas.values()), AQUI / "hoja.jpg")
    print("listo:", ", ".join(salidas))
