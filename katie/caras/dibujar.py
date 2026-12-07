"""Genera las texturas de expresión de Katie con Pillow."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

TAMANO = 1024
TINTA = "#211514"

# Centro vertical y semialtura de cada ojo, de izquierda a derecha.
OJOS = {
    "neutra": ((505, 155), (505, 155)),
    "feliz": ((520, 112), (520, 112)),
    "apurada": ((500, 160), (510, 145)),
    "asustada": ((493, 194), (493, 194)),
    "furiosa": ((527, 110), (527, 110)),
    "gritando": ((490, 178), (490, 178)),
    "aturdida": ((522, 139), (477, 173)),
    "ojo_temblando": ((495, 164), (537, 91)),
}

# Alturas de las cejas, de extremo exterior a interior.
CEJAS = {
    "neutra": ((265, 245, 265), (265, 245, 265)),
    "feliz": ((268, 216, 243), (268, 216, 243)),
    "apurada": ((273, 256, 206), (272, 235, 222)),
    "asustada": ((225, 164, 195), (225, 164, 195)),
    "furiosa": ((229, 272, 336), (229, 272, 336)),
    "gritando": ((204, 195, 275), (204, 195, 275)),
    "aturdida": ((290, 263, 281), (254, 198, 174)),
    "ojo_temblando": ((268, 232, 266), (294, 264, 307)),
}

BOCAS_CERRADAS = {
    "neutra": [(427, 800), (512, 810), (597, 800)],
    "feliz": [(348, 760), (420, 825), (512, 850), (604, 825), (676, 760)],
    "apurada": [(403, 812), (471, 770), (539, 820), (607, 783)],
    "asustada": [(415, 832), (460, 800), (512, 786), (564, 800), (609, 832)],
    "furiosa": [(364, 844), (437, 794), (512, 780), (587, 794), (660, 844)],
    "gritando": [(344, 796), (432, 810), (512, 799), (592, 810), (680, 796)],
    "aturdida": [(455, 831), (509, 821), (560, 796)],
    "ojo_temblando": [(394, 808), (485, 802), (575, 825), (630, 800)],
}

BOCAS_ABIERTAS = {
    "neutra": (410, 760, 614, 862),
    "feliz": (348, 754, 676, 892),
    "apurada": (410, 752, 600, 874),
    "asustada": (430, 732, 594, 933),
    "furiosa": (369, 747, 655, 875),
    "gritando": (324, 714, 700, 949),
    "aturdida": (453, 771, 570, 885),
    "ojo_temblando": (408, 764, 616, 865),
}


def dibujar(personaje: str, emocion: str, boca_abierta: bool, ruta: str) -> None:
    """Guarda una cara de Katie en un PNG RGBA de 1024 × 1024."""
    if personaje != "katie":
        raise ValueError(f"Personaje sin banco de caras: {personaje}")
    if emocion not in OJOS:
        raise ValueError(f"Emoción desconocida: {emocion}")

    imagen = Image.new("RGBA", (TAMANO, TAMANO))
    trazo = ImageDraw.Draw(imagen)
    for cx, (cy, alto) in zip((297, 727), OJOS[emocion]):
        trazo.ellipse((cx - 128, cy - alto, cx + 127, cy + alto), fill=TINTA)
        trazo.ellipse((cx - 80, cy - alto * .76, cx - 5, cy - alto * .16), fill="white")
        trazo.ellipse((cx + 30, cy + alto * .22, cx + 70, cy + alto * .57), fill="white")

    for xs, ys in zip(((145, 288, 430), (879, 736, 594)), CEJAS[emocion]):
        trazo.line(list(zip(xs, ys)), fill=TINTA, width=44, joint="curve")

    if emocion == "furiosa":
        for cx in (184, 840):
            trazo.ellipse((cx - 58, 673, cx + 58, 721), fill=(225, 120, 95, 90))

    if emocion == "ojo_temblando":
        trazo.line([(877, 476), (903, 503), (877, 530), (903, 557)],
                   fill=TINTA, width=16, joint="curve")

    if boca_abierta:
        trazo.ellipse(BOCAS_ABIERTAS[emocion], fill=TINTA)
    else:
        trazo.line(BOCAS_CERRADAS[emocion], fill=TINTA, width=28, joint="curve")

    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    imagen.save(destino)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("personaje", choices=("katie",))
    personaje = parser.parse_args().personaje
    banco = Path(__file__).resolve().parent / "png" / personaje
    for emocion in OJOS:
        for sufijo in "ac":
            dibujar(personaje, emocion, sufijo == "a", str(banco / f"{emocion}_{sufijo}.png"))


if __name__ == "__main__":
    main()
