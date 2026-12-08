from math import atan2, radians

from mathutils import Vector

from lib.camara import camara
from lib.escenarios.bus import bus_exterior, cabina
from lib.escenarios.calle import calle
from lib.movimientos import correr, pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    calle()
    bus = bus_exterior()
    cabina()
    espejo = bus["espejo"]
    espejo.rotation_euler.z = radians(20)
    bus["soporte_espejo"].location.z -= 0.31

    desde = Vector((-3.23, 1.51, 2.25))
    centro = Vector((-3.58, 0.81, 2.33))
    camara("pov", centro, desde=desde)
    normal = espejo.rotation_euler.to_matrix() @ Vector((1, 0, 0))
    cara_espejo = centro + 0.065 * normal
    reflejo = (cara_espejo - desde).normalized().reflect(normal)
    punto = cara_espejo + 4.6 * reflejo
    katie = crear_katie(abierta=True)
    katie.rotation_euler.z = atan2(-reflejo.x, reflejo.y)
    pivote_de(katie, "cuello").rotation_euler.x = radians(18)
    lejos = Vector((punto.x + 1.4 * reflejo.x, punto.y + 1.4 * reflejo.y, 0.13))
    cerca = Vector((punto.x - reflejo.x, punto.y - reflejo.y, 0.13))
    correr(katie, 1, ctx["cuadros"], lejos, cerca)
