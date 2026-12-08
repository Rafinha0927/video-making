"""Calle, fachadas y luz exterior para la parada."""
from math import radians
from random import Random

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
    altura = arbol.nodes.new("ShaderNodeMapRange")
    # Incoming apunta hacia la cámara, por lo que la elevación tiene signo opuesto.
    altura.inputs["From Min"].default_value = -0.28
    altura.inputs["From Max"].default_value = 0.14
    altura.inputs["To Min"].default_value = 1
    altura.inputs["To Max"].default_value = 0
    rampa = arbol.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].color = hex_rgba(paleta["cielo_horizonte"])
    rampa.color_ramp.elements[1].color = hex_rgba(paleta["cielo_alto"])
    fondo = arbol.nodes["Background"]
    fondo.inputs["Strength"].default_value = 0.65
    arbol.links.new(coord.outputs["Incoming"], separar.inputs[0])
    arbol.links.new(separar.outputs["Z"], altura.inputs["Value"])
    arbol.links.new(altura.outputs["Result"], rampa.inputs["Fac"])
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
    fachadas = [material("Fachada", color)
                for color in (paleta["muro_claro"], "#AEBFB6", "#C4B1BE")]
    techo = material("Cubierta", paleta["techo"])
    asfalto = material("Asfalto", "#667381")
    vidrio = material("Ventana", "#A6D6EB", 0.23)
    bloque("Calzada", (38, 7, 0.2), (0, 2.4, -0.19), asfalto, 0)
    bloque("Acera", (38, 4, 0.2), (0, -3.1, -0.1), anden, 0.035)
    bloque("Andén opuesto", (38, 1.6, 0.2), (0, 6.7, -0.1), anden, 0.035)
    bloque("Jardín", (38, 10, 0.2), (0, 12.3, -0.15), pasto, 0)
    for x in range(-16, 17, 4):
        bloque("Línea de carril", (1.6, 0.13, 0.012), (x, 3.6, -0.08), anden, 0)
    azar = Random(42)
    toldo = material("Lona verde", "#647F80")
    tinta = material("Letras de tienda", "#3C4D63")
    for i, x in enumerate(range(-21, 22, 6)):
        alto = azar.choice((3.15, 3.55, 4.05))
        bloque("Fachada", (5.45, 3.4, alto), (x, 9.5, alto / 2), fachadas[i % 3])
        bloque("Cubierta", (5.72, 3.7, 0.26), (x, 9.5, alto), techo)
        bloque("Puerta", (0.85, 0.1, 2.02), (x, 7.76, 1.01), techo)
        for dx in (-1.55, 1.55):
            bloque("Marco", (1.48, 0.14, 1.35), (x + dx, 7.74, 1.82), anden)
            bloque("Vidrio", (1.28, 0.08, 1.15), (x + dx, 7.65, 1.82), vidrio)
            bloque("Travesaño", (1.28, 0.05, 0.055), (x + dx, 7.60, 1.82), anden)
        if x in (-3, 3):
            bloque("Toldo", (5.1, 1.02, 0.13), (x, 7.3, 2.63), toldo,
                   rot=(radians(12), 0, 0))
            bloque("Faldón", (5.1, 0.1, 0.19), (x, 6.8, 2.47), toldo)
            bloque("Letrero", (2.35, 0.12, 0.39), (x, 7.69, 2.96), anden)
            texto = bpy.data.curves.new("Nombre de tienda", "FONT")
            texto.body = "LIBRERÍA" if x < 0 else "PANADERÍA"
            texto.align_x = "CENTER"
            texto.align_y = "CENTER"
            texto.size = 0.25
            texto.materials.append(tinta)
            letrero = bpy.data.objects.new(texto.body, texto)
            bpy.context.collection.objects.link(letrero)
            letrero.location = (x, 7.62, 2.96)
            letrero.rotation_euler.x = radians(90)

    tronco = material("Tronco", "#726561")
    hojas = material("Copa de árbol", "#698A73")
    for x, y in ((-13, 6.43), (0, 6.5), (11.6, 6.42), (-5.4, -4.65)):
        alto = azar.uniform(2.0, 2.45)
        bloque("Tronco", (0.25, 0.25, alto), (x, y, alto / 2), tronco)
        bloque("Copa", (1.43, 1.18, 1.21), (x, y, alto + 0.3), hojas, 0.14)
        bloque("Copa lateral", (0.76, 0.91, 0.82), (x + 0.65, y, alto + 0.06), hojas, 0.11)

    x = -6.5
    bloque("Poste de luz", (0.15, 0.15, 3.42), (x, 6.39, 1.71), techo)
    bloque("Brazo del poste", (0.15, 0.85, 0.11), (x, 6.04, 3.39), techo)
    bloque("Luminaria", (0.32, 0.42, 0.13), (x, 5.69, 3.32), anden)

    x, y = 6.15, 6.51
    bloque("Asiento del banco", (1.73, 0.46, 0.14), (x, y, 0.55), tronco)
    bloque("Respaldo del banco", (1.73, 0.13, 0.37), (x, y + 0.23, 0.87), tronco)
    for dx in (-0.66, 0.66):
        bloque("Pata del banco", (0.12, 0.39, 0.52), (x + dx, y, 0.26), techo)
        bloque("Soporte del respaldo", (0.11, 0.1, 0.52), (x + dx, y + 0.27, 0.77), techo)

    maceta = material("Maceta", "#987D82")
    for x, y in ((4.95, 7.12), (-1.65, -3.65)):
        bloque("Maceta", (0.47, 0.43, 0.36), (x, y, 0.18), maceta)
        bloque("Borde de maceta", (0.51, 0.47, 0.09), (x, y, 0.35), maceta)
        bloque("Planta", (0.33, 0.34, 0.43), (x, y, 0.54), hojas)
    punto_charco = (-1.1, -1.75, 0.01)
    if charco:
        agua = material("Agua de lluvia", "#83B5CB", 0.16)
        bloque("Charco", (1.55, 0.93, 0.028), punto_charco, agua, 0.012)
    iluminar()
    return {"inicio_carrera": (6, -2.1, 0), "puerta_bus": PUERTA_BUS,
            "charco": punto_charco}
