"""Geometría y materiales compartidos de Katie."""
import json
from pathlib import Path

import bpy

KATIE = Path(__file__).resolve().parents[2]
IDENTIDAD = json.loads((KATIE / "identidad/identidad.json").read_text())


def hex_rgba(color):
    color = color.lstrip("#")
    rgb = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
              for c in rgb), 1.0)


def material(nombre, color, rugosidad=0.55):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    mat.diffuse_color = hex_rgba(color)
    principled = mat.node_tree.nodes["Principled BSDF"]
    principled.inputs["Base Color"].default_value = mat.diffuse_color
    principled.inputs["Roughness"].default_value = rugosidad
    return mat


def bloque(nombre, tam, pos, mat, bevel=0.06, rot=(0, 0, 0), padre=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = nombre
    obj.scale = tam
    bpy.ops.object.transform_apply(scale=True)
    obj.parent = padre
    obj.location = pos
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.harden_normals = True
    return obj


def pivote(nombre, pos, padre=None):
    obj = bpy.data.objects.new(nombre, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = padre
    obj.location = pos
    return obj
