from math import radians

import bpy

from lib.camara import camara
from lib.escenarios.calle import calle
from lib.movimientos import claves, pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    x, y, _ = calle(charco=True)["charco"]
    agua = bpy.data.objects["Charco"]
    agua.scale = (1.25, 1.48, .65)
    superficie = agua.active_material.node_tree.nodes["Principled BSDF"]
    superficie.inputs["Roughness"].default_value = .12
    superficie.inputs["Coat Weight"].default_value = .75
    katie = crear_katie()
    katie.rotation_euler.z = radians(-90)
    for lado, angulo in (("L", -12), ("R", 16)):
        cadera = pivote_de(katie, f"cadera_{lado}")
        cadera.rotation_euler.x = radians(angulo)

    for cuadro, avance, altura in ((1, 0.5, 0), (12, 0, 0.10),
                                   (ctx["cuadros"], -0.5, 0)):
        katie.location = (x + avance, y, altura)
        claves(katie, "location", cuadro)
    camara("detalle", (x + .02, y, .29), desde=(x + 1.15, y - 3.45, .30))
