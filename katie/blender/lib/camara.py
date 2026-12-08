"""Encuadres verticales para personajes orientados hacia -Y."""
import bpy
from mathutils import Vector

from . import IDENTIDAD

LENTE_GENERAL, LENTE_PRIMER, LENTE_CAOS = (
    int(parte.split(" mm")[0]) for parte in IDENTIDAD["camara"]["lente"].split("; ")
)


def camara(tipo, objetivo, distancia=None, *, desde=None):
    # Cada par fija la distancia de trabajo y la dirección desde el objetivo.
    encuadres = {
        "primer_plano": (9.7, (0, -1, 0.04)),
        "medio": (5.3, (0.14, -1, 0.04)),
        "general": (9.5, (0.16, -1, 0.1)),
        "detalle": (2.7, (0, -1, 0.15)),
        "pov": (1.8, (0, -1, 0)),
        "lateral": (6.6, (1, -0.12, 0.04)),
    }
    distancia_base, direccion = encuadres[tipo]
    bpy.context.view_layer.update()
    punto = objetivo.matrix_world.translation if isinstance(objetivo, bpy.types.Object) else Vector(objetivo)
    datos = bpy.data.cameras.new(tipo)
    datos.lens = LENTE_PRIMER if tipo == "primer_plano" else LENTE_GENERAL
    datos.sensor_fit = "VERTICAL"
    obj = bpy.data.objects.new(tipo, datos)
    bpy.context.collection.objects.link(obj)
    obj.location = punto + Vector(direccion).normalized() * (
        distancia_base if distancia is None else distancia
    )
    if desde is not None:
        obj.location = desde
    obj.rotation_euler = (punto - obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = obj
    return obj
