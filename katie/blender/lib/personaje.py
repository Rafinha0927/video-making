"""Personajes articulados mediante pivotes y bloques rígidos."""
from math import radians

import bpy

from . import IDENTIDAD, KATIE, bloque, material, pivote


def crear_personaje(ficha, nombre):
    medidas = IDENTIDAD["personajes"]["proporciones_adulto"]
    cx, cy, cz = medidas["cabeza"]
    tx, ty, tz = medidas["torso"]
    ax, ay, az = medidas["brazo"]
    px, py, pz = medidas["pierna"]
    if ficha["proporciones"] == "nino":
        tz *= 0.7
        pz *= 0.7

    mats = {k: material(f"{nombre}.{k}", v)
            for k, v in (ficha["colores"] | ficha["ropa"]).items()}
    raiz = pivote(f"{nombre}.raiz", (0, 0, 0))

    def pieza(etiqueta, tam, pos, color, padre=raiz, bevel=0.06, rot=(0, 0, 0)):
        return bloque(f"{nombre}.{etiqueta}", tam, pos, mats[color], bevel, rot, padre)

    suela = 0.16
    cintura = pz + suela
    coronilla_torso = cintura + tz
    pieza("torso", (tx, ty, tz), (0, 0, cintura + tz / 2), "torso")
    pieza("franja", (tx + 0.01, ty + 0.01, 0.14),
          (0, 0, cintura + tz * 0.3), "detalle", bevel=0.03)
    hombros = {}
    for lado, signo in (("L", -1), ("R", 1)):
        cadera = pivote(f"{nombre}.cadera_{lado}", (signo * px * 0.52, 0, cintura), raiz)
        pieza(f"pierna_{lado}", (px, py, pz), (0, 0, -pz / 2), "pantalon", cadera)
        pieza(f"zapato_{lado}", (px + 0.02, py + 0.08, suela),
              (0, -0.03, -pz - suela / 2), "zapatos", cadera)
        hombro = pivote(f"{nombre}.hombro_{lado}",
                        (signo * (tx + ax) / 2, 0, coronilla_torso - 0.08), raiz)
        hombros[lado] = hombro
        manga = az * 0.4
        pieza(f"manga_{lado}", (ax, ay, manga), (0, 0, -manga / 2), "detalle", hombro)
        pieza(f"brazo_{lado}", (ax, ay, az - manga),
              (0, 0, -(az + manga) / 2), "piel", hombro)

    cuello = pivote(f"{nombre}.cuello", (0, 0, coronilla_torso + 0.03), raiz)
    pieza("cabeza", (cx, cy, cz), (0, 0, cz / 2), "piel", cuello, 0.12)
    pieza("pelo", (cx + 0.06, cy + 0.05, 0.28), (0, 0.03, cz - 0.03), "pelo", cuello)
    pieza("mechon", (0.38, 0.27, 0.24), (-0.26, -0.37, cz - 0.09),
          "pelo", cuello, rot=(0, radians(19), radians(-12)))
    if ficha["pelo"] == "coleta":
        pieza("coleta", (0.43, 0.48, 0.74), (0, 0.54, cz - 0.18),
              "pelo", cuello, rot=(radians(19), 0, 0))
        pieza("liga", (0.31, 0.21, 0.19), (0, 0.46, cz + 0.12), "detalle", cuello)

    if not ficha.get("sin_cara"):
        _crear_cara(nombre, cuello, (0, -cy / 2 - 0.006, cz * 0.47))
    accesorios = ficha["accesorios"]
    if "gafas" in accesorios:
        for x in (-0.23, 0.23):
            pieza("lente", (0.42, 0.07, 0.24), (x, -cy / 2, cz * 0.58),
                  "zapatos", cuello, 0.04)
        pieza("puente", (0.16, 0.07, 0.06), (0, -cy / 2, cz * 0.6), "zapatos", cuello, 0.02)
    if "bolso" in accesorios:
        pieza("bolso", (0.37, 0.27, 0.39), (-0.43, -0.27, cintura + 0.16), "pantalon")
        pieza("correa", (0.08, 0.04, 0.91), (-0.18, -ty / 2, cintura + tz / 2),
              "pantalon", bevel=0.015, rot=(0, radians(31), 0))
    if "cafe" in accesorios:
        hombro = hombros["R"]
        hombro.rotation_euler.x = radians(-65)
        pieza("cafe", (0.24, 0.24, 0.33), (0, -0.29, -az + 0.06), "torso",
              hombro, 0.04, (radians(65), 0, 0))
        pieza("tapa", (0.26, 0.26, 0.06), (0, -0.45, -az + 0.14), "zapatos",
              hombro, 0.02, (radians(65), 0, 0))
    return raiz


def _crear_cara(nombre, cuello, pos):
    bpy.ops.mesh.primitive_plane_add(size=1)
    cara = bpy.context.object
    cara.name = f"{nombre}.cara"
    cara.parent = cuello
    cara.location = pos
    cara.rotation_euler.x = radians(90)
    cara.scale = (0.86, 0.8, 1)
    mat = material(cara.name, IDENTIDAD["paleta"]["tinta"], 0.4)
    cara.data.materials.append(mat)
    nodos = mat.node_tree
    tex = nodos.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(KATIE / "caras/png/katie/neutra_c.png"),
                                     check_existing=True)
    tex.extension = "CLIP"
    principled = nodos.nodes["Principled BSDF"]
    nodos.links.new(tex.outputs["Color"], principled.inputs["Base Color"])
    nodos.links.new(tex.outputs["Alpha"], principled.inputs["Alpha"])
