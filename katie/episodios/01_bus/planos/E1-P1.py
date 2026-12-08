from math import radians

from lib.camara import camara
from lib.escenarios.bus import bus_exterior
from lib.escenarios.calle import calle
from lib.movimientos import correr, claves, pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    calle()
    bus = bus_exterior()["raiz"]
    for cuadro, x in ((1, -1.4), (ctx["cuadros"], -5.3)):
        bus.location.x = x
        claves(bus, "location", cuadro)
    katie = crear_katie()
    katie.rotation_euler.z = radians(-90)
    correr(katie, 1, ctx["cuadros"], (5.1, -0.65, 0.12), (2.7, -0.65, 0.12))
    # El brazo del café queda estabilizado mientras el otro marca la zancada.
    hombro = pivote_de(katie, "hombro_R")
    hombro.animation_data_clear()
    hombro.rotation_euler.x = radians(-53)
    bolso = pivote_de(katie, "bolso")
    bolso.location.x = 0.58
    bolso.location.y = 0.02
    correa = pivote_de(katie, "correa")
    correa.location.x *= -1
    correa.rotation_euler.y *= -1
    for cuadro, giro in ((1, -10), (6, 12), (11, -10), (16, 12), (21, -10),
                         (26, 12), (31, -10), (36, 12)):
        bolso.rotation_euler.y = radians(giro)
        claves(bolso, "rotation_euler", cuadro)
    camara("general", (2.8, 1.0, 1.65), desde=(8.8, -10.5, 4.55))
