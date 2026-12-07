"""Tinta y ámbar, Cycles. Importar apply(scene) o ejecutar con radio-v3.blend."""
import json
from pathlib import Path

import bpy
from mathutils import Color, Vector

ROOT = Path(__file__).resolve().parents[2]
SYSTEM = json.loads((ROOT / "identidad/identidad.json").read_text())["design_system"]


def linear(hex_color):
    rgb = bytes.fromhex(hex_color.lstrip("#"))
    return Color(tuple(c / 255 for c in rgb)).from_srgb_to_scene_linear()


PALETTE = {key: linear(value) for key, value in SYSTEM["paleta_propuesta"].items()}
WIDTH = {"silueta": 8, "rostro": 4, "objeto": 4, "arquitectura": 1.5}


def toon(material, color, direction=(-0.85, -0.32, 0.4)):
    """Tres bandas según la normal mundial y la dirección hacia la luz principal."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if tree.nodes.get("B1 tonos"):
        return
    geometry = tree.nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-850, 300)
    dot = tree.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.location = (-640, 300)
    dot.inputs[1].default_value = Vector(direction).normalized()
    # Normal pintada en el plano XZ de los recortes de radio-v3.
    coords = tree.nodes.new("ShaderNodeTexCoord")
    origin = tree.nodes.new("ShaderNodeVectorMath")
    origin.operation = "SUBTRACT"
    origin.inputs[1].default_value = (0.5, 0.5, 0.5)
    tree.links.new(coords.outputs["Generated"], origin.inputs[0])
    relief = tree.nodes.new("ShaderNodeVectorMath")
    relief.operation = "MULTIPLY"
    relief.inputs[1].default_value = (1.5, 0.0, 1.0)
    tree.links.new(origin.outputs[0], relief.inputs[0])
    normal = tree.nodes.new("ShaderNodeVectorMath")
    normal.operation = "ADD"
    tree.links.new(geometry.outputs["Normal"], normal.inputs[0])
    tree.links.new(relief.outputs[0], normal.inputs[1])
    tree.links.new(normal.outputs[0], dot.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.name = "B1 tonos"
    ramp.location = (-420, 300)
    ramp.color_ramp.interpolation = "CONSTANT"
    stops = ramp.color_ramp.elements
    stops[0].color = (*Vector(color).lerp(Vector(PALETTE["sombra"]), 0.79), 1)
    stops[1].position = 0.28
    stops[1].color = (*color, 1)
    stops.new(0.12).color = (*Vector(color).lerp(Vector(PALETTE["sombra"]), 0.47), 1)
    tree.links.new(dot.outputs["Value"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])


def outline(scene, role, objects):
    """Freestyle para geometría sin tinta modelada. Anchos de referencia a 1080."""
    name = "B1 " + role
    group = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if name not in scene.collection.children:
        scene.collection.children.link(group)
    for obj in objects:
        if obj.name not in group.objects:
            group.objects.link(obj)
    settings = scene.view_layers[0].freestyle_settings
    if not scene.render.use_freestyle and settings.linesets.get("LineSet"):
        settings.linesets["LineSet"].show_render = False
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = scene.render.resolution_x / 1080
    sets = scene.view_layers[0].freestyle_settings.linesets
    lines = sets.get(name) or sets.new(name)
    lines.select_by_collection = True
    lines.collection = group
    lines.select_crease = False
    lines.linestyle.color = PALETTE["tinta"]
    lines.linestyle.thickness = WIDTH[role]


def apply(scene):
    """Corrección compartida y adaptación de los materiales originales de radio-v3."""
    view = scene.view_settings
    view.view_transform = "AgX"
    view.look = "AgX - Medium High Contrast"
    view.exposure = 0.15
    view.gamma = 1
    materials = bpy.data.materials
    if "Tinta" in materials:
        ink = materials["Tinta"].node_tree.nodes["Principled BSDF"]
        ink.inputs["Base Color"].default_value = (*PALETTE["tinta"], 1)
    if "Mostaza" in materials:
        toon(materials["Mostaza"], PALETTE["acento_de_Andres"])
    if "Marfil" in scene.objects:
        face = scene.objects["Marfil"]
        if face.active_material.name == "Marfil":
            face.active_material = face.active_material.copy()
            face.active_material.name = "B1 piel"
        toon(face.active_material, Color((1, 0.65, 0.36)))
    if "Cal" in materials:
        tree = materials["Cal"].node_tree
        plaster = tree.nodes["Principled BSDF"]
        if not tree.nodes.get("B1 cal"):
            pigment = tree.nodes.new("ShaderNodeValToRGB")
            pigment.name = "B1 cal"
            pigment.location = (-260, 320)
            for stop, position, color in zip(pigment.color_ramp.elements,
                                             (0.23, 0.77), ("#869B9F", "#CFDADF")):
                stop.position = position
                stop.color = (*linear(color), 1)
            tree.links.new(tree.nodes["Noise Texture"].outputs[0], pigment.inputs[0])
            tree.links.new(pigment.outputs[0], plaster.inputs["Base Color"])
    for role, names in {
        "objeto": ["Nogal.034"],
        "arquitectura": ["Nogal.018", "Nogal.025", "Nogal.026", "Nogal.027"],
    }.items():
        objects = [scene.objects[n] for n in names if n in scene.objects]
        if objects:
            outline(scene, role, objects)


def proofs(scene):
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    apply(scene)
    camera = scene.camera
    camera.data.dof.use_dof = False
    for label, position, target, lens in [
        ("01-radio", (-0.75, -4.55, 1.32), (1.0, -0.3, 0.56), 54),
        ("02-cal", (0.45, 1.45, 2.5), (0.49, 3.9, 2.62), 32),
        ("03-andres", (-0.64, -6.55, 1.96), (-0.37, 0.85, 1.66), 51),
    ]:
        camera.location = position
        camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera.data.lens = lens
        scene.render.filepath = str(ROOT / "stills" / "B1" / (label + ".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    proofs(bpy.context.scene)
