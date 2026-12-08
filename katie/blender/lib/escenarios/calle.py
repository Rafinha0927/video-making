"""Calle, fachadas y luz exterior para la parada."""
from math import radians

import bpy

from .. import IDENTIDAD, bloque, hex_rgba, material

PUERTA_BUS = (-2.65, 1.25, 0)


def iluminar():
    paleta = IDENTIDAD["paleta"]
    mundo = bpy.data.worlds.new("Cielo de día")
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    arbol = mundo.node_tree
    coord = arbol.nodes.new("ShaderNodeNewGeometry")
    separar = arbol.nodes.new("ShaderNodeSeparateXYZ")
    invertir = arbol.nodes.new("ShaderNodeMath")
    invertir.operation = "MULTIPLY"
    invertir.inputs[1].default_value = -1
    rampa = arbol.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].color = hex_rgba(paleta["cielo_horizonte"])
    rampa.color_ramp.elements[1].position = 0.45
    rampa.color_ramp.elements[1].color = hex_rgba(paleta["cielo_alto"])
    fondo = arbol.nodes["Background"]
    fondo.inputs["Strength"].default_value = 0.65
    arbol.links.new(coord.outputs["Incoming"], separar.inputs[0])
    arbol.links.new(separar.outputs["Z"], invertir.inputs[0])
    arbol.links.new(invertir.outputs[0], rampa.inputs["Fac"])
    arbol.links.new(rampa.outputs["Color"], fondo.inputs["Color"])

    datos = bpy.data.lights.new("Sol cálido", "SUN")
    datos.energy = 3.2
    datos.color = hex_rgba("#FFEDD1")[:3]
    datos.angle = radians(8)
    sol = bpy.data.objects.new("Sol cálido", datos)
    sol.rotation_euler = tuple(map(radians, (50, -10, -35)))
    bpy.context.collection.objects.link(sol)
    datos = bpy.data.lights.new("Relleno frontal", "AREA")
    datos.energy = 160
    datos.size = 5
    relleno = bpy.data.objects.new("Relleno frontal", datos)
    relleno.location = (1, -6, 4)
    relleno.rotation_euler = tuple(map(radians, (68, 0, 12)))
    bpy.context.collection.objects.link(relleno)


def calle(charco=False):
    paleta = IDENTIDAD["paleta"]
    pasto = material("Pasto", paleta["pasto"])
    anden = material("Andén", paleta["anden"])
    muro = material("Fachada", paleta["muro_claro"])
    techo = material("Cubierta", paleta["techo"])
    asfalto = material("Asfalto", "#667381")
    vidrio = material("Ventana", "#A6D6EB", 0.23)
    bloque("Calzada", (38, 7, 0.2), (0, 2.4, -0.19), asfalto, 0)
    bloque("Acera", (38, 4, 0.2), (0, -3.1, -0.1), anden, 0.035)
    bloque("Andén opuesto", (38, 1.6, 0.2), (0, 6.7, -0.1), anden, 0.035)
    bloque("Jardín", (38, 10, 0.2), (0, 12.3, -0.15), pasto, 0)
    for x in range(-16, 17, 4):
        bloque("Línea de carril", (1.6, 0.13, 0.012), (x, 3.6, -0.08), anden, 0)
    for x in (-9, -3, 3, 9):
        bloque("Fachada", (5.45, 3.4, 4.15), (x, 9.5, 2.05), muro)
        bloque("Techo", (5.72, 3.7, 0.32), (x, 9.5, 4.16), techo)
        bloque("Puerta de casa", (0.85, 0.1, 2.15), (x, 7.78, 1.08), techo)
        for dx in (-1.55, 1.55):
            bloque("Marco", (1.3, 0.11, 1.35), (x + dx, 7.77, 2.28), anden)
            bloque("Vidrio", (1.14, 0.08, 1.18), (x + dx, 7.71, 2.28), vidrio)
    punto_charco = (-1.1, -1.75, 0.01)
    if charco:
        agua = material("Agua de lluvia", "#83B5CB", 0.16)
        bloque("Charco", (1.55, 0.93, 0.028), punto_charco, agua, 0.012)
    iluminar()
    return {"inicio_carrera": (6, -2.1, 0), "puerta_bus": PUERTA_BUS,
            "charco": punto_charco}
