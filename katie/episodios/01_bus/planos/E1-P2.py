from math import radians

from lib.camara import camara
from lib.escenarios.calle import calle
from lib.movimientos import claves, pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    x, y, _ = calle(charco=True)["charco"]
    katie = crear_katie()
    katie.rotation_euler.z = radians(-90)
    for lado, angulo in (("L", -12), ("R", 16)):
        cadera = pivote_de(katie, f"cadera_{lado}")
        cadera.rotation_euler.x = radians(angulo)

    for cuadro, avance, altura in ((1, 0.5, 0), (12, 0, 0.10),
                                   (ctx["cuadros"], -0.5, 0)):
        katie.location = (x + avance, y, altura)
        claves(katie, "location", cuadro)
    camara("detalle", (x + 0.09, y, 0.35), desde=(x + 0.28, y - 2.5, 0.52))
