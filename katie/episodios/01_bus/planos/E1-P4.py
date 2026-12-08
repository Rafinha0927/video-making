from math import radians

from lib.camara import camara
from lib.caras import aplicar_bocas
from lib.escenarios.bus import bus_exterior
from lib.escenarios.calle import calle
from lib.movimientos import pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    calle()
    bus_exterior()
    katie = crear_katie(abierta=True)
    bocas = ctx["bocas"].get("E1-P4-L1", [])
    aplicar_bocas(katie, "apurada", bocas[:ctx["cuadros"]], 1)
    katie.location = (-1.9, -0.65, 0)
    pivote_de(katie, "cuello").rotation_euler.y = radians(-7)
    pivote_de(katie, "hombro_R").rotation_euler.x = radians(-86)
    camara("primer_plano", (-1.82, -0.65, 2.63), desde=(-1.48, -6.03, 2.89))
