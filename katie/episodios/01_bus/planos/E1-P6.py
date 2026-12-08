from math import radians

from lib import bloque, material
from lib.camara import camara
from lib.escenarios.bus import cabina
from lib.escenarios.calle import iluminar
from lib.escenarios.transito import barra
from lib.personaje import leer_ficha


def construir(ctx):
    iluminar()
    puesto = cabina()
    raiz = puesto["raiz"]
    palanca = puesto["palanca"]
    suelo = material("Piso de cabina", "#738293")
    tablero = puesto["tablero"].data.materials[0]
    bloque("Piso de cabina", (2.3, 2.1, 0.12), (0, 0, -0.06), suelo, padre=raiz)
    bloque("Consola de la puerta", (0.39, 0.27, 0.36), (0.16, -0.53, 0.18),
           tablero, padre=raiz)
    piel = material("Mano del conductor", leer_ficha("conductor")["colores"]["piel"])
    bloque("Palma del conductor", (0.25, 0.16, 0.12), (0.005, -0.095, 0.54),
           piel, 0.04, (0, 0, radians(-10)), palanca)
    for x in (-0.075, -0.025, 0.025, 0.075):
        bloque("Dedo sobre el pomo", (0.045, 0.13, 0.075), (x, 0.015, 0.564),
               piel, 0.018, padre=palanca)
    bloque("Pulgar en el pomo", (0.07, 0.12, 0.08), (0.1, -0.018, 0.495),
           piel, 0.025, (0, 0, radians(-25)), palanca)
    manga = material("Manga conductor", "#526783")
    barra("Antebrazo desde el asiento", (.39,.38,.36), (.015,-.15,.53), .19, manga, palanca)
    puesto["mover_palanca"](4, ctx["cuadros"] - 3)
    camara("detalle", (-3.13, 2.03, 1.55), desde=(-2.22, 0.76, 2.38))
