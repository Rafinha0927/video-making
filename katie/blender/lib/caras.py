"""Cambia texturas de cara con claves constantes en el material."""
from array import array

import bpy

from . import IDENTIDAD, KATIE, hex_rgba
from .movimientos import claves, pivote_de

EMOCIONES = IDENTIDAD["caras"]["banco_minimo"]


def _material_cara(raiz):
    cuello = pivote_de(raiz, "cuello")
    return next(obj.active_material for obj in cuello.children if obj.name.endswith(".cara"))


def _selector(mat):
    arbol = mat.node_tree
    nodos, enlaces = arbol.nodes, arbol.links
    valor = nodos.get("Expresión")
    if valor:
        return valor
    valor = nodos.new("ShaderNodeValue")
    valor.name = "Expresión"
    valor.outputs[0].default_value = EMOCIONES.index("neutra") * 2
    principled = nodos["Principled BSDF"]
    color, alfa = (principled.inputs[k].links[0].from_socket for k in ("Base Color", "Alpha"))
    for indice, emocion in enumerate(EMOCIONES):
        for abierta, sufijo in enumerate(("c", "a")):
            nombre = f"{emocion}_{sufijo}"
            tex = nodos.new("ShaderNodeTexImage")
            tex.name = f"{nombre}.png"
            tex.image = bpy.data.images.load(str(KATIE / f"caras/png/katie/{nombre}.png"),
                                            check_existing=True)
            comparar = nodos.new("ShaderNodeMath")
            comparar.name = nombre
            comparar.operation = "COMPARE"
            comparar.inputs[1].default_value = indice * 2 + abierta
            comparar.inputs[2].default_value = 0.01
            enlaces.new(valor.outputs[0], comparar.inputs[0])
            color = _mezclar(arbol, comparar.outputs[0], color, tex.outputs["Color"])
            alfa = _mezclar(arbol, comparar.outputs[0], alfa, tex.outputs["Alpha"])
    enlaces.new(color, principled.inputs["Base Color"])
    enlaces.new(alfa, principled.inputs["Alpha"])
    return valor


def _mezclar(arbol, factor, antes, despues):
    nodo = arbol.nodes.new("ShaderNodeMixRGB")
    for entrada, salida in zip(nodo.inputs, (factor, antes, despues)):
        arbol.links.new(salida, entrada)
    return nodo.outputs[0]


def _clave_valor(mat, nodo, cuadro, valor):
    salida = nodo.outputs[0]
    salida.default_value = valor
    claves(mat.node_tree, salida.path_from_id("default_value"), cuadro, "CONSTANT")


def poner_cara(raiz, emocion, frame):
    aplicar_bocas(raiz, emocion, [0], frame)


def aplicar_bocas(raiz, emocion, bocas, frame_inicio):
    indice = EMOCIONES.index(emocion) * 2
    mat = _material_cara(raiz)
    selector = _selector(mat)
    for i, abierta in enumerate(bocas):
        _clave_valor(mat, selector, frame_inicio + i, indice + bool(abierta))


def _imagen_parpadeo():
    imagen = bpy.data.images.get("katie.parpadeo")
    if imagen:
        return imagen
    lado = 128
    imagen = bpy.data.images.new("katie.parpadeo", lado, lado, alpha=True)
    pixeles = array("f", [0]) * (lado * lado * 4)
    tinta = array("f", hex_rgba(IDENTIDAD["paleta"]["tinta"]))
    for centro in (37, 91):
        for dx in range(-15, 16):
            y = 61 + dx * dx // 60
            for yy in range(y - 2, y + 2):
                idx = (yy * lado + centro + dx) * 4
                pixeles[idx:idx + 4] = tinta
    imagen.pixels.foreach_set(pixeles)
    imagen.pack()
    return imagen


def animar_parpadeo(raiz, f0, f1):
    mat = _material_cara(raiz)
    _selector(mat)
    arbol = mat.node_tree
    nodos, enlaces = arbol.nodes, arbol.links
    control = nodos.get("Parpadeo")
    if control is None:
        control = nodos.new("ShaderNodeValue")
        control.name = "Parpadeo"
        tex = nodos.new("ShaderNodeTexImage")
        tex.image = _imagen_parpadeo()
        uv = nodos.new("ShaderNodeTexCoord")
        separar = nodos.new("ShaderNodeSeparateXYZ")
        enlaces.new(uv.outputs["UV"], separar.inputs[0])
        mascara = nodos.new("ShaderNodeMath")
        mascara.operation = "GREATER_THAN"
        mascara.inputs[1].default_value = 0.29
        enlaces.new(separar.outputs["Y"], mascara.inputs[0])
        factor = nodos.new("ShaderNodeMath")
        factor.operation = "MULTIPLY"
        enlaces.new(mascara.outputs[0], factor.inputs[0])
        enlaces.new(control.outputs[0], factor.inputs[1])
        principled = nodos["Principled BSDF"]
        for entrada, salida in (("Base Color", "Color"), ("Alpha", "Alpha")):
            socket = principled.inputs[entrada]
            mezcla = _mezclar(arbol, factor.outputs[0], socket.links[0].from_socket,
                              tex.outputs[salida])
            enlaces.new(mezcla, socket)

    fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
    _clave_valor(mat, control, f0, 0)
    for cuadro in range(f0 + round(3 * fps), f1 - 2, round(3 * fps)):
        _clave_valor(mat, control, cuadro, 1)
        _clave_valor(mat, control, cuadro + 3, 0)
