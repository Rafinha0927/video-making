"""Ilustraciones por código para la prueba animada del episodio 1 (planos 1 a 9).

Cada función devuelve una imagen RGB de 1080 x 1920 en el estilo de identidad.json.
Reutiliza las utilidades de estilo.py.
"""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import estilo as E

W, H = E.W, E.H
NEGRO, HUESO, VERDE, VERDE_S, ROJO = E.NEGRO, E.HUESO, E.VERDE, E.VERDE_S, E.ROJO


def _trama_vertical(img, desde=0.45, fuerza=1.4, celda=16):
    g = Image.linear_gradient("L").resize((W, H))
    m = Image.eval(g, lambda v: max(0, int((v - 255 * desde) * fuerza)))
    img.paste(Image.new("RGB", (W, H), NEGRO), mask=E.semitono(m, celda))
    return img


def _bigote(d, cx, cy, ancho, alto):
    """Bigote blanco poblado: dos lóbulos que caen hacia los lados."""
    pts = []
    for k in range(0, 21):
        t = k / 20
        x = cx - ancho / 2 + t * ancho
        y = cy - alto * 0.35 * np.sin(np.pi * t) + alto * 0.25 * abs(np.cos(np.pi * t))
        pts.append((x, y))
    for k in range(20, -1, -1):
        t = k / 20
        x = cx - ancho / 2 + t * ancho
        caida = alto * (0.9 if abs(t - 0.5) > 0.08 else 0.55)
        pts.append((x, cy + caida * (1 - 0.6 * abs(t - 0.5))))
    d.polygon(pts, fill=HUESO, outline=NEGRO)


def _vineta(img, cx=W / 2, cy=H / 2, inicio=0.3, fuerza=380):
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / H) ** 2)
    v = Image.fromarray(np.clip((dist - inicio) * fuerza, 0, 255).astype(np.uint8))
    img.paste(Image.new("RGB", (W, H), NEGRO), mask=E.semitono(v, 16))
    return Image.composite(Image.new("RGB", (W, H), NEGRO), img, Image.eval(v, lambda x: int(x * 0.5)))


def visor(numero="13", verde=True):
    """Plano 1 y 8: el visor del ascensor. Sin marca ni subtítulo (se ponen al montar)."""
    img = Image.new("RGB", (W, H), (20, 20, 22))
    d = ImageDraw.Draw(img)
    marco = (140, 560, 940, 1140)
    d.rectangle(marco, fill=(88, 88, 94), outline=NEGRO, width=12)
    pant = (230, 640, 850, 1060)
    d.rectangle(pant, fill=NEGRO)
    color = VERDE if verde else E.ROJO
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text(((pant[0] + pant[2]) / 2, (pant[1] + pant[3]) / 2 + 14), numero,
                           font=E.fuente(E.BEBAS, 400), anchor="mm", fill=255)
    img.paste(Image.new("RGB", (W, H), color), mask=m)
    img = E.resplandor(img, m, color, 50, 1.3 if verde else 0.9)
    if verde:
        img = E.resplandor(img, m, VERDE_S, 260, 1.0)
    d = ImageDraw.Draw(img)
    # flecha de subida
    ax = (pant[0] + pant[2]) / 2
    d.polygon([(ax - 40, 520), (ax + 40, 520), (ax, 470)], fill=color)
    img = _trama_vertical(img, 0.55)
    return _vineta(img)


def porteria(ernesto=True, mostrador=True):
    """Plano 3: la portería, don Ernesto tras el mostrador y el reloj en 12:13."""
    img = Image.new("RGB", (W, H), (34, 34, 38))
    d = ImageDraw.Draw(img)
    # pared con zócalo y reloj
    d.rectangle([0, 1180, W, H], fill=(24, 22, 22))
    cx, cy, r = 760, 470, 120
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HUESO, outline=NEGRO, width=12)
    for k in range(12):
        a = np.radians(k * 30)
        d.line([(cx + np.sin(a) * (r - 28), cy - np.cos(a) * (r - 28)), (cx + np.sin(a) * (r - 12), cy - np.cos(a) * (r - 12))], fill=NEGRO, width=6)
    # 12:13
    for ang, largo, ancho in ((np.radians(13 * 6), r - 30, 8), (np.radians(0 + 13 * 0.5), r - 60, 12)):
        d.line([(cx, cy), (cx + np.sin(ang) * largo, cy - np.cos(ang) * largo)], fill=NEGRO, width=ancho)
    if ernesto:
        # don Ernesto: cuerpo, cabeza, gorra con visera, bigote
        ex, ey = 400, 820
        d.polygon([(ex - 230, 1250), (ex + 230, 1250), (ex + 170, ey + 120), (ex - 170, ey + 120)], fill=(40, 52, 78), outline=NEGRO)
        d.rectangle([ex - 60, ey + 60, ex + 60, ey + 140], fill=(150, 112, 88))
        d.ellipse([ex - 105, ey - 120, ex + 105, ey + 110], fill=(160, 120, 92), outline=NEGRO, width=10)
        d.chord([ex - 120, ey - 190, ex + 120, ey + 10], 180, 360, fill=(36, 46, 70), outline=NEGRO, width=10)
        d.polygon([(ex - 140, ey - 82), (ex + 150, ey - 82), (ex + 110, ey - 42), (ex - 120, ey - 42)], fill=NEGRO)
        # sombra de la visera sobre los ojos (trama)
        sombra = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sombra).rectangle([ex - 105, ey - 45, ex + 105, ey + 20], fill=200)
        img.paste(Image.new("RGB", (W, H), NEGRO), mask=E.semitono(sombra, 10))
        d = ImageDraw.Draw(img)
        _bigote(d, ex, ey + 45, 170, 50)
    if mostrador:
        # mostrador de madera con libro de visitantes
        d.rectangle([0, 1180, W, 1600], fill=(70, 52, 40), outline=NEGRO, width=12)
        for y in range(1230, 1600, 70):
            d.line([(0, y), (W, y)], fill=(52, 38, 30), width=4)
        d.polygon([(560, 1180), (900, 1180), (930, 1130), (590, 1130)], fill=HUESO, outline=NEGRO)
        d.line([(745, 1130), (745, 1180)], fill=NEGRO, width=4)
    # lámpara de escritorio: única luz cálida
    luz = Image.new("L", (W, H), 0)
    ImageDraw.Draw(luz).ellipse([520, 1000, 980, 1260], fill=255)
    img = E.resplandor(img, luz, (90, 80, 60), 140, 1.0)
    img = _trama_vertical(img, 0.62)
    return _vineta(img, 560, 900, 0.32)


def entrada():
    """Plano 4: la puerta de vidrio bajo la lluvia y la silueta de Valeria con su maleta."""
    img = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(img)
    # niebla iluminada detrás de la silueta para que se lea
    niebla = Image.new("L", (W, H), 0)
    ImageDraw.Draw(niebla).ellipse([150, 500, 930, 1700], fill=255)
    img = E.resplandor(img, niebla, (120, 124, 130), 160, 1.0)
    d = ImageDraw.Draw(img)
    # calle afuera: farol de moto
    farol = Image.new("L", (W, H), 0)
    ImageDraw.Draw(farol).ellipse([780, 1300, 860, 1360], fill=255)
    img = E.resplandor(img, farol, (220, 220, 200), 90, 1.4)
    d = ImageDraw.Draw(img)
    # silueta con maleta cuadrada
    sx, base = 480, 1640
    d.rectangle([sx - 10, base - 930, sx + 250, base - 620], fill=(46, 46, 50), outline=NEGRO, width=8)  # maleta
    d.ellipse([sx - 75, base - 850, sx + 65, base - 690], fill=NEGRO)
    d.polygon([(sx - 150, base), (sx + 150, base), (sx + 120, base - 700), (sx - 120, base - 700)], fill=NEGRO)
    # lluvia
    rng = np.random.default_rng(7)
    lluvia = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lluvia)
    for _ in range(420):
        x, y = rng.integers(0, W), rng.integers(0, H)
        dl.line([(x, y), (x - 10, y + rng.integers(40, 90))], fill=(200, 205, 210, 90), width=2)
    img.paste(lluvia, (0, 0), lluvia)
    d = ImageDraw.Draw(img)
    # marco de la puerta de vidrio (en primer plano) y letrero
    d.rectangle([60, 180, W - 60, H - 120], outline=(110, 110, 116), width=40)
    d.line([(W / 2, 180), (W / 2, H - 120)], fill=(110, 110, 116), width=30)
    d.text((W / 2, 300), "EDIFICIO ALMAGRO", font=E.fuente(E.BEBAS, 96), anchor="mm", fill=HUESO)
    d.text((W / 2, 380), "1958", font=E.fuente(E.BEBAS, 56), anchor="mm", fill=(150, 150, 150))
    img = _trama_vertical(img, 0.7)
    return _vineta(img, W / 2, 1100)


def celular():
    """Plano 5: la mano de Valeria con el celular y el pedido."""
    img = Image.new("RGB", (W, H), (14, 14, 16))
    d = ImageDraw.Draw(img)
    tel = (250, 420, 830, 1560)
    # mano por detrás
    d.rounded_rectangle([170, 980, 470, 1700], 120, fill=(150, 112, 88), outline=NEGRO, width=10)
    d.rounded_rectangle(tel, 60, fill=NEGRO, outline=(90, 90, 96), width=14)
    pant = (tel[0] + 30, tel[1] + 70, tel[2] - 30, tel[3] - 70)
    d.rectangle(pant, fill=HUESO)
    f1, f2, f3 = E.fuente(E.OSWALD, 44, 600), E.fuente(E.OSWALD, 40, 400), E.fuente(E.BEBAS, 110)
    x = pant[0] + 40
    d.text((x, pant[1] + 60), "Pedido en camino", font=f1, fill=NEGRO)
    d.line([(x, pant[1] + 140), (pant[2] - 40, pant[1] + 140)], fill=E.GRIS, width=3)
    d.text((x, pant[1] + 190), "Entregar en:", font=f2, fill=E.GRIS)
    d.text((x, pant[1] + 250), "APTO 1303", font=f3, fill=NEGRO)
    d.text((x, pant[1] + 390), "Edificio Almagro", font=f2, fill=NEGRO)
    d.text((x, pant[1] + 450), "11:58 p. m.", font=f2, fill=NEGRO)
    d.rectangle([x, pant[3] - 170, pant[2] - 40, pant[3] - 70], fill=NEGRO)
    d.text(((x + pant[2] - 40) / 2, pant[3] - 120), "CONFIRMAR ENTREGA", font=f1, fill=HUESO, anchor="mm")
    # pulgar delante
    d.rounded_rectangle([140, 1150, 360, 1290], 70, fill=(160, 120, 92), outline=NEGRO, width=10)
    luz = Image.new("L", (W, H), 0)
    ImageDraw.Draw(luz).rectangle(pant, fill=255)
    img = E.resplandor(img, luz, (90, 90, 90), 120, 1.0)
    return _vineta(img, W / 2, 990, 0.34)


def ernesto_cerca():
    """Plano 6: primer plano de don Ernesto, la visera le tapa los ojos."""
    img = Image.new("RGB", (W, H), (22, 22, 26))
    d = ImageDraw.Draw(img)
    cx = W / 2
    d.ellipse([cx - 380, 520, cx + 380, 1600], fill=(160, 120, 92), outline=NEGRO, width=14)
    d.chord([cx - 430, 240, cx + 430, 1000], 180, 360, fill=(36, 46, 70), outline=NEGRO, width=14)
    d.chord([cx - 470, 560, cx + 470, 860], 0, 180, fill=NEGRO)
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).ellipse([cx - 378, 620, cx + 378, 1060], fill=225)
    cara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cara).ellipse([cx - 372, 528, cx + 372, 1592], fill=255)
    sombra = ImageChops.multiply(sombra.filter(ImageFilter.GaussianBlur(30)), cara)
    img.paste(Image.new("RGB", (W, H), NEGRO), mask=sombra)
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 40, 1000), (cx + 40, 1000), (cx + 70, 1160), (cx - 70, 1160)], fill=(130, 95, 72), outline=NEGRO)
    _bigote(d, cx, 1190, 560, 150)
    d.line([(cx - 90, 1400), (cx + 90, 1395)], fill=NEGRO, width=8)
    img = _trama_vertical(img, 0.7)
    return _vineta(img, cx, 1000, 0.3)


def ascensor_interior(verde=False, valeria=True):
    """Planos 7 y 8: dentro del ascensor, Valeria de espaldas frente al panel."""
    base_col = (60, 62, 66)
    img = Image.new("RGB", (W, H), base_col)
    d = ImageDraw.Draw(img)
    # pared del fondo (puertas cerradas) y paredes laterales
    d.polygon([(0, 0), (180, 260), (180, 1500), (0, H)], fill=(44, 46, 50))
    d.polygon([(W, 0), (900, 260), (900, 1500), (W, H)], fill=(50, 52, 56))
    d.rectangle([180, 260, 900, 1500], fill=(74, 76, 80), outline=NEGRO, width=10)
    d.line([(540, 300), (540, 1500)], fill=NEGRO, width=10)
    d.polygon([(0, H), (180, 1500), (900, 1500), (W, H)], fill=(30, 30, 32))
    # visor encima de la puerta
    vis = (420, 140, 660, 240)
    d.rectangle(vis, fill=NEGRO)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((540, 194), "13" if verde else "12", font=E.fuente(E.BEBAS, 100), anchor="mm", fill=255)
    col = VERDE if verde else ROJO
    img.paste(Image.new("RGB", (W, H), col), mask=m)
    img = E.resplandor(img, m, col, 30, 1.2)
    d = ImageDraw.Draw(img)
    # panel a la derecha
    d.polygon([(930, 700), (1040, 640), (1040, 1180), (930, 1150)], fill=(96, 96, 102), outline=NEGRO)
    for i in range(6):
        d.ellipse([965, 700 + i * 70, 995, 730 + i * 70], fill=(60, 60, 66), outline=NEGRO, width=3)
    if valeria:
        # Valeria de espaldas: pelo recogido, chaqueta, maleta cuadrada
        vx = 470
        d.polygon([(vx - 250, H), (vx + 250, H), (vx + 190, 1180), (vx - 190, 1180)], fill=(28, 28, 30), outline=NEGRO)
        d.rectangle([vx - 230, 820, vx + 230, 1220], fill=(36, 36, 40), outline=NEGRO, width=10)
        d.ellipse([vx - 110, 760, vx + 110, 990], fill=(20, 16, 14), outline=NEGRO, width=8)
        d.ellipse([vx - 50, 700, vx + 50, 800], fill=(20, 16, 14), outline=NEGRO, width=6)
    if verde:
        img = Image.blend(img, Image.new("RGB", (W, H), VERDE_S), 0.42)
        img = E.resplandor(img, m, VERDE, 300, 0.8)
    img = _trama_vertical(img, 0.6)
    return _vineta(img, W / 2, 900, 0.32)


def pasillo():
    """Plano 9: el pasillo del 13 (el de la prueba de estilo, sin textos)."""
    return E.pasillo(textos=False)
