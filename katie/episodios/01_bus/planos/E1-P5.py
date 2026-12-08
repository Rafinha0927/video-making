from math import radians

from lib import bloque, material, pivote
from lib.camara import camara
from lib.escenarios.bus import bus_exterior, iluminar_vidrio_desde_cabina
from lib.escenarios.calle import PUERTA_BUS, calle
from lib.movimientos import claves
from lib.personaje import leer_ficha


def construir(ctx):
    calle()
    bus_exterior(vidrio_transparente=True)
    ficha = leer_ficha("katie")
    piel = material("Piel de Katie", ficha["colores"]["piel"], 0.78)
    piel.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22
    crema = material("Manga de Katie", ficha["colores"]["torso"])
    ambar = material("Puño de Katie", ficha["colores"]["detalle"])
    x, y, _ = PUERTA_BUS
    mano = pivote("Mano contra el vidrio", (x, y - 0.14, 1.97))
    bloque("Palma", (0.34, 0.14, 0.28), (0, 0, 0), piel, 0.05, padre=mano)
    for dx, largo in ((-0.126, 0.17), (-0.044, 0.23), (0.044, 0.21), (0.126, 0.15)):
        bloque("Dedo", (0.072, 0.11, largo), (dx, 0.01, 0.125 + largo / 2),
               piel, 0.027, padre=mano)
    bloque("Pulgar", (0.09, 0.12, 0.19), (0.185, 0, 0.015),
           piel, 0.034, (0, radians(48), 0), mano)
    bloque("Muñeca", (0.22, 0.15, 0.16), (0, -0.02, -0.16), piel, padre=mano)
    bloque("Puño", (0.28, 0.23, 0.15), (0, -0.08, -0.26), ambar, padre=mano)
    bloque("Manga", (0.32, 0.30, 0.58), (0, -0.19, -0.56),
           crema, 0.06, (radians(-18), 0, 0), mano)

    intervalo = ctx["cuadros"] // 6
    for golpe in range(3):
        inicio = 1 + golpe * intervalo
        contacto = inicio + intervalo // 2
        retiro = inicio + intervalo - 1
        for cuadro, retroceso in ((inicio, 0.24), (contacto, 0), (retiro, 0.19)):
            mano.location.y = y - 0.14 - retroceso
            claves(mano, "location", cuadro)

    iluminar_vidrio_desde_cabina()
    camara("detalle", (x, y, 1.94), desde=(x + 0.12, y + 1.55, 2.04))
