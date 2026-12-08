"""Bus de bloques y controles de la cabina."""
from math import radians

import bpy
from mathutils import Vector

from .. import bloque, material, pivote
from ..movimientos import claves
from .calle import PUERTA_BUS

PUESTO = (-3.35, 2.52, 0.78)


def iluminar_vidrio_desde_cabina():
    x, y, _ = PUERTA_BUS
    datos = bpy.data.lights.new("Rebote de luz en la cabina", "AREA")
    datos.energy = 115
    datos.size = 0.8
    relleno = bpy.data.objects.new(datos.name, datos)
    bpy.context.collection.objects.link(relleno)
    relleno.location = (x + 0.42, y + 1.05, 2.48)
    hacia_vidrio = Vector((x, y, 1.95)) - relleno.location
    relleno.rotation_euler = hacia_vidrio.to_track_quat("-Z", "Y").to_euler()


def bus_exterior(*, vidrio_transparente=False):
    raiz = pivote("Bus", (0, 0, -0.09))
    azul = material("Carrocería", "#2B7E9D")
    claro = material("Panel superior", "#CFE0E8")
    goma = material("Goma", "#293548")
    cristal = material("Cristal", "#87BCD4", 0.19)
    faro = material("Faros", "#F4F1EA")

    def pieza(nombre, tam, pos, mat, bevel=0.06, padre=raiz):
        return bloque(nombre, tam, pos, mat, bevel, padre=padre)

    pieza("Chasis", (7.6, 2.52, 0.61), (0, 2.58, 0.63), goma, 0.12)
    pieza("Carrocería trasera", (5.84, 2.54, 2.33), (0.94, 2.58, 1.87), azul, 0.12)
    pieza("Frente del bus", (0.53, 2.54, 2.33), (-3.595, 2.58, 1.87), azul, 0.1)
    pieza("Costado de la cabina", (1.53, 0.24, 2.33), (-2.64, 3.73, 1.87), azul)
    pieza("Dintel de la puerta", (1.59, 2.53, 0.28), (-2.64, 2.58, 2.9), azul)
    pieza("Techo del bus", (7.66, 2.48, 0.32), (0, 2.58, 3.04), claro, 0.11)
    pieza("Franja lateral", (5.78, 0.11, 0.19), (0.8, 1.31, 1.38), claro)
    pieza("Parabrisas", (0.1, 2.13, 1.02), (-3.84, 2.58, 2.28), cristal)
    pieza("Parachoques", (0.19, 2.45, 0.24), (-3.89, 2.58, 0.56), goma)
    for y in (1.62, 3.54):
        pieza("Faro", (0.1, 0.34, 0.23), (-3.87, y, 1.1), faro)
    traseras = material("Luces traseras", "#B44358")
    pieza("Luneta trasera", (0.08, 1.88, 0.77), (3.89, 2.58, 2.28), cristal)
    for y in (1.62, 3.54):
        pieza("Piloto trasero", (0.09, 0.29, 0.22), (3.89, y, 1.1), traseras)
    for x in (-1.08, 0.33, 1.74, 3.09):
        pieza("Marco lateral", (1.31, 0.085, 1.07), (x, 1.3, 2.24), goma)
        pieza("Ventana lateral", (1.14, 0.08, 0.91), (x, 1.25, 2.24), cristal)

    for x in (-2.45, 2.42):
        for y in (1.32, 3.84):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.52, depth=0.32)
            rueda = bpy.context.object
            rueda.name = "Rueda del bus"
            rueda.parent = raiz
            rueda.location = (x, y, 0.52)
            rueda.rotation_euler.x = radians(90)
            rueda.data.materials.append(goma)
            cara = -1 if y < 2 else 1
            pieza("Tapacubo", (0.4, 0.052, 0.4), (x, y + cara * 0.17, 0.52), claro, 0.085)

    x, y, _ = PUERTA_BUS
    pieza("Escalón de entrada", (1.32, 0.52, 0.2), (x, y + 0.22, 0.68), goma)
    puerta = pivote("Bisagra del bus", (x - 0.62, y - 0.06, 0.73), raiz)
    if vidrio_transparente:
        pieza("Panel inferior de puerta", (1.19, 0.13, 0.79),
              (0.59, 0, 0.395), azul, padre=puerta)
        pieza("Marco superior de puerta", (1.19, 0.13, 0.17),
              (0.59, 0, 1.935), azul, padre=puerta)
        for x_marco in (0.05, 1.13):
            pieza("Montante de puerta", (0.11, 0.13, 1.06),
                  (x_marco, 0, 1.32), azul, padre=puerta)
        vidrio = material("Vidrio claro de puerta", "#CFEAFB", 0.15)
        nodos = vidrio.node_tree
        transparente = nodos.nodes.new("ShaderNodeBsdfTransparent")
        mezcla = nodos.nodes.new("ShaderNodeMixShader")
        mezcla.inputs[0].default_value = 0.08
        nodos.links.new(transparente.outputs[0], mezcla.inputs[1])
        nodos.links.new(nodos.nodes["Principled BSDF"].outputs[0], mezcla.inputs[2])
        nodos.links.new(mezcla.outputs[0], nodos.nodes["Material Output"].inputs["Surface"])
        pieza("Vidrio de puerta", (0.98, 0.025, 1.06),
              (0.59, 0, 1.32), vidrio, padre=puerta)
    else:
        pieza("Hoja de puerta", (1.19, 0.13, 2.02), (0.59, 0, 1.01), azul, padre=puerta)
        pieza("Vidrio de puerta", (0.98, 0.08, 1.06), (0.59, -0.075, 1.32), cristal,
              padre=puerta)
    soporte = pieza("Soporte del espejo", (0.14, 0.64, 0.12), (-3.58, 1.09, 2.52), goma)
    espejo_mat = material("Espejo reflectante", "#CFE0E8", 0.02)
    espejo_mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    espejo = pieza("Espejo lateral", (0.13, 0.34, 0.42), (-3.58, 0.81, 2.42), espejo_mat)

    def abrir_puerta(f0, f1):
        puerta.rotation_euler.z = 0
        claves(puerta, "rotation_euler", f0)
        puerta.rotation_euler.z = radians(-93)
        claves(puerta, "rotation_euler", f1)

    return {"raiz": raiz, "puerta": puerta, "espejo": espejo, "soporte_espejo": soporte,
            "cabina": pivote("Puesto del conductor", PUESTO, raiz),
            "abrir_puerta": abrir_puerta}


def cabina():
    raiz = pivote("Cabina", PUESTO)
    oscuro = material("Tablero", "#293548")
    pantalla = material("Instrumentos", "#8CC6DC")
    tablero = bloque("Tablero", (0.35, 1.4, 0.43), (-0.38, 0, 1.06), oscuro, padre=raiz)
    bloque("Panel de instrumentos", (0.15, 0.62, 0.11), (-0.21, 0, 1.29), pantalla, padre=raiz)
    bloque("Asiento", (0.62, 0.66, 0.2), (0.52, 0, 0.48), oscuro, padre=raiz)
    bloque("Respaldo", (0.18, 0.66, 0.79), (0.8, 0, 0.88), oscuro, padre=raiz)
    bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=10,
                                     major_radius=0.26, minor_radius=0.035)
    volante = bpy.context.object
    volante.name = "Volante"
    volante.parent = raiz
    volante.location = (0.02, 0, 1.27)
    volante.rotation_euler.y = radians(55)
    volante.data.materials.append(oscuro)
    bloque("Radio del volante", (0.09, 0.46, 0.07), (0, 0, 0), oscuro, padre=volante)
    palanca = pivote("Palanca", (0.16, -0.53, 0.38), raiz)
    bloque("Brazo de palanca", (0.06, 0.06, 0.5), (0, 0, 0.25), oscuro, 0.02, padre=palanca)
    bloque("Pomo", (0.13, 0.13, 0.11), (0, 0, 0.49), pantalla, 0.03, padre=palanca)
    acelerador = bloque("Acelerador", (0.19, 0.14, 0.05), (-0.22, 0.22, 0.1), oscuro,
                       rot=(0, radians(30), 0), padre=raiz)

    def mover_palanca(f0, f1):
        palanca.rotation_euler.y = radians(-20)
        claves(palanca, "rotation_euler", f0)
        palanca.rotation_euler.y = radians(25)
        claves(palanca, "rotation_euler", f1)

    return {"raiz": raiz, "volante": volante, "palanca": palanca, "tablero": tablero,
            "acelerador": acelerador, "mover_palanca": mover_palanca}
