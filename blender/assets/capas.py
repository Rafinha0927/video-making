"""Planos 2.5D: imagen del storyboard + cámara en movimiento + efectos reales (lluvia, ceniza, parpadeo).

Uso desde blender/planos/<id>.py:

    import capas
    def build(scene):
        capas.build(scene, "p07.png", mov="empuje", fx="lluvia")

La duración sale de scene.frame_start/frame_end (los pone build_timeline.py desde work/shots_v4.json).
"""
from pathlib import Path
import math
import random

import bpy

RAIZ = Path(__file__).resolve().parents[2]
REFS = RAIZ / "referencias" / "storyboard_v4"
ASPECTO = 9 / 16


def _material_imagen(nombre, ruta):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ruta), check_existing=True)
    tex.extension = "EXTEND"
    emi = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], emi.inputs["Color"])
    nt.links.new(emi.outputs["Emission"], out.inputs["Surface"])
    return mat, emi


def _material_plano(nombre, rgba, fuerza=1.0):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = rgba
    emi.inputs["Strength"].default_value = fuerza
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix.inputs["Fac"].default_value = rgba[3]
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(emi.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def _rect(nombre, w, h, loc, mat, col):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.scale = (w, h, 1)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def _lineal(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    # Blender 5: las curvas viven en capas/canales; recorremos lo que haya
    curvas = []
    if hasattr(ad.action, "fcurves"):
        curvas = list(ad.action.fcurves)
    else:
        for capa in ad.action.layers:
            for tira in capa.strips:
                for bag in tira.channelbags:
                    curvas += list(bag.fcurves)
    for fc in curvas:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def build(scene, imagen, mov="empuje", fx=None, apagon_en=None, semilla=1):
    """imagen: nombre en referencias/storyboard_v4. mov: empuje | alejar | bajar | subir.
    fx: None | lluvia | ceniza. apagon_en: cuadro (relativo al plano) donde la imagen se oscurece."""
    f0, f1 = scene.frame_start, scene.frame_end
    n = max(1, f1 - f0)
    col = scene.collection

    # Imagen al fondo, con margen para que la cámara se mueva sin ver bordes
    d = 10.0
    cam_data = bpy.data.cameras.new("cam_capas")
    cam_data.lens = 50
    cam_data.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new("cam_capas", cam_data)
    col.objects.link(cam)
    scene.camera = cam
    alto_vis = d * cam_data.sensor_height / cam_data.lens
    alto = alto_vis * 1.18
    mat, emi = _material_imagen("img_" + imagen, REFS / imagen)
    _rect("fondo", alto * ASPECTO, alto, (0, d, 0), mat, col)

    # Movimiento de cámara: siempre algo se mueve (nunca 4+ cuadros quietos)
    m = alto_vis * 0.07
    rutas = {
        "empuje": ((0, 0, 0), (0, d * 0.12, 0)),
        "alejar": ((0, d * 0.12, 0), (0, 0, 0)),
        "bajar": ((0, d * 0.05, m), (0, d * 0.08, -m)),
        "subir": ((0, d * 0.05, -m), (0, d * 0.08, m)),
    }
    a, b = rutas[mov]
    cam.rotation_euler = (math.radians(90), 0, 0)
    for f, p in ((f0, a), (f1, b)):
        cam.location = p
        cam.keyframe_insert("location", frame=f)
    # leve deriva lateral y balanceo para que no se sienta un zoom plano
    cam.rotation_euler = (math.radians(90), math.radians(-0.6), 0)
    cam.keyframe_insert("rotation_euler", frame=f0)
    cam.rotation_euler = (math.radians(90), math.radians(0.6), 0)
    cam.keyframe_insert("rotation_euler", frame=f1)

    if apagon_en is not None:
        k = f0 + apagon_en
        emi.inputs["Strength"].default_value = 1.0
        emi.inputs["Strength"].keyframe_insert("default_value", frame=k - 1)
        emi.inputs["Strength"].default_value = 0.35
        emi.inputs["Strength"].keyframe_insert("default_value", frame=k + 1)

    # Partículas en primer plano, hechas a mano para controlar el estilo
    rnd = random.Random(semilla)
    if fx in ("lluvia", "ceniza"):
        lluvia = fx == "lluvia"
        matp = _material_plano(fx, (0.80, 0.88, 0.92, 0.22) if lluvia else (0.07, 0.068, 0.065, 0.75))
        cuantas = 260 if lluvia else 120
        for i in range(cuantas):
            prof = rnd.uniform(2.5, 7.0)
            vis = prof * cam_data.sensor_height / cam_data.lens
            w = (0.0016 if lluvia else 0.006) * prof
            h = (0.04 if lluvia else 0.006) * prof
            x = rnd.uniform(-0.5, 0.5) * vis * ASPECTO
            ob = _rect(f"{fx}_{i}", w, h, (x, prof, 0), matp, col)
            caida = vis * 1.2
            vel = (rnd.uniform(1.8, 2.6) if lluvia else rnd.uniform(0.15, 0.3)) * caida / 30
            z0 = rnd.uniform(-0.6, 0.6) * vis
            ob.location.z = z0
            ob.keyframe_insert("location", frame=f0)
            ob.location.z = z0 - vel * n
            if not lluvia:
                ob.location.x = x + rnd.uniform(-0.1, 0.1) * vis
            ob.keyframe_insert("location", frame=f1)
            # Se envuelve con un controlador: al salir por abajo reaparece arriba
            if True:
                fc_z = ob.driver_add("location", 2)
                drv = fc_z.driver
                drv.type = "SCRIPTED"
                drv.expression = f"((({z0:.4f} - {vel:.5f}*(frame-{f0})) + {caida/2:.4f}) % {caida:.4f}) - {caida/2:.4f}"
            _lineal(ob)

    w = scene.world or bpy.data.worlds.new("mundo")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    scene.view_settings.view_transform = "Standard"
    return cam
