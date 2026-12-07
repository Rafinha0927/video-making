"""Prueba de estilo "bloques": un personaje de bloques con cara 2D en un escenario sencillo.

Uso (con el módulo bpy o con Blender):
    python prueba_bloques.py <salida.png> [ancho] [alto] [muestras] [medio|primer]
    blender -b -P prueba_bloques.py -- <salida.png> [ancho] [alto] [muestras] [medio|primer]

Todo se crea por código: personaje, cara (textura PNG dibujada con Pillow), escenario y luz.
Personaje y escenario son propios; no usan avatares ni marcas de terceros.
"""
import math
import os
import sys

import bpy
from PIL import Image, ImageDraw

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "prueba_bloques.png")
W = int(argv[1]) if len(argv) > 1 else 540
H = int(argv[2]) if len(argv) > 2 else 960
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
PLANO = argv[4] if len(argv) > 4 else "medio"  # medio | primer

# Paleta de identidad/identidad.json ("Tinta y ámbar") más colores de día.
TINTA = "#211514"
AMBAR = "#F5A400"
MARFIL = "#FFE3B6"
SOMBRA = "#123544"
PIEL = "#E9B98C"
PELO = "#7A4626"


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


# ---------- cara 2D (textura) ----------
def dibujar_cara(path, s=1024):
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (33, 21, 20, 255)
    # ojos grandes ovalados con brillo
    for cx in (s * 0.29, s * 0.71):
        d.ellipse([cx - 125, s * 0.33, cx + 125, s * 0.66], fill=ink)
        d.ellipse([cx - 80, s * 0.37, cx - 5, s * 0.47], fill=(255, 255, 255, 255))
        d.ellipse([cx + 30, s * 0.53, cx + 70, s * 0.59], fill=(255, 255, 255, 255))
    # cejas preocupadas (suben hacia el centro)
    d.line([(s * 0.14, s * 0.27), (s * 0.42, s * 0.19)], fill=ink, width=44, joint="curve")
    d.line([(s * 0.58, s * 0.19), (s * 0.86, s * 0.27)], fill=ink, width=44, joint="curve")
    # boca pequeña y ondulada
    d.line([(s * 0.38, s * 0.80), (s * 0.45, s * 0.76), (s * 0.52, s * 0.81), (s * 0.60, s * 0.77)],
           fill=ink, width=28, joint="curve")
    # rubor suave
    for cx in (s * 0.18, s * 0.82):
        d.ellipse([cx - 60, s * 0.66, cx + 60, s * 0.72], fill=(225, 120, 95, 90))
    img.save(path)


# ---------- utilidades ----------
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(nombre, color, rough=0.55):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_rgba(color)
    b.inputs["Roughness"].default_value = rough
    return m


def bloque(nombre, tam, pos, mat, bevel=0.06, rot=(0, 0, 0), padre=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.name = nombre
    o.scale = tam
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if padre:
        o.parent = padre
        o.matrix_parent_inverse = padre.matrix_world.inverted()
    return o


def pivote(nombre, pos):
    e = bpy.data.objects.new(nombre, None)
    e.location = pos
    bpy.context.collection.objects.link(e)
    return e


# ---------- personaje ----------
def personaje(cara_png):
    piel = material("piel", PIEL, 0.5)
    camisa = material("camisa", MARFIL, 0.6)
    manga = material("manga", AMBAR, 0.5)
    pant = material("pantalon", SOMBRA, 0.65)
    zap = material("zapato", TINTA, 0.4)
    pelo = material("pelo", PELO, 0.6)

    raiz = pivote("Personaje", (0, 0, 0))
    # piernas
    for x in (-0.24, 0.24):
        bloque("pierna", (0.46, 0.5, 0.95), (x, 0, 0.6), pant, padre=raiz)
        bloque("zapato", (0.48, 0.58, 0.16), (x, -0.03, 0.08), zap, padre=raiz)
    # torso con franja ámbar
    bloque("torso", (1.0, 0.52, 1.0), (0, 0, 1.58), camisa, padre=raiz)
    bloque("franja", (1.01, 0.53, 0.14), (0, 0, 1.38), manga, bevel=0.03, padre=raiz)
    # brazos con pivote en el hombro
    for lado, x in (("izq", -0.73), ("der", 0.73)):
        hombro = pivote("hombro_" + lado, (x, 0, 2.02))
        hombro.parent = raiz
        bloque("manga_" + lado, (0.44, 0.48, 0.42), (x, 0, 1.86), manga, padre=hombro)
        bloque("brazo_" + lado, (0.42, 0.46, 0.62), (x, 0, 1.36), piel, padre=hombro)
        if lado == "der":
            hombro.rotation_euler = (math.radians(-55), 0, math.radians(10))
        else:
            hombro.rotation_euler = (0, math.radians(-6), 0)
    # cabeza (más grande que el cuerpo para que la cara se lea en móvil)
    cuello = pivote("cuello", (0, 0, 2.1))
    cuello.parent = raiz
    cabeza = bloque("cabeza", (1.05, 0.95, 0.95), (0, 0, 2.6), piel, bevel=0.12, padre=cuello)
    # pelo: gorro de bloque y mechones
    bloque("pelo", (1.12, 1.02, 0.32), (0, 0.02, 3.02), pelo, bevel=0.08, padre=cuello)
    for i, (x, y, rz) in enumerate([(-0.38, -0.3, 20), (-0.08, -0.36, -15), (0.25, -0.32, 25),
                                    (0.42, 0.1, -10), (-0.35, 0.2, 35), (0.05, 0.25, 0)]):
        bloque("mechon%d" % i, (0.34, 0.34, 0.34), (x, y, 3.18), pelo, bevel=0.05,
               rot=(math.radians(40), math.radians(15 * (i % 3 - 1)), math.radians(rz)), padre=cuello)
    bloque("patilla_i", (0.08, 0.5, 0.35), (-0.54, 0.1, 2.78), pelo, bevel=0.02, padre=cuello)
    bloque("patilla_d", (0.08, 0.5, 0.35), (0.54, 0.1, 2.78), pelo, bevel=0.02, padre=cuello)

    # cara: plano con textura PNG con transparencia, pegado al frente de la cabeza (-Y)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.481, 2.56), rotation=(math.radians(90), 0, 0))
    cara = bpy.context.object
    cara.name = "cara"
    cara.scale = (0.86, 0.8, 1)
    mc = bpy.data.materials.new("cara")
    mc.use_nodes = True
    nt = mc.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(cara_png)
    tex.extension = "CLIP"
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if hasattr(mc, "surface_render_method"):
        mc.surface_render_method = "BLENDED"
    cara.data.materials.append(mc)
    cara.parent = cuello
    cara.matrix_parent_inverse = cuello.matrix_world.inverted()

    cuello.rotation_euler = (math.radians(-4), 0, math.radians(-8))
    raiz.rotation_euler = (0, 0, math.radians(14))
    return raiz


# ---------- escenario: frente de casa en una calle tranquila ----------
def escenario():
    pasto = material("pasto", "#5DBB4A", 0.8)
    anden = material("anden", "#D9D4CC", 0.7)
    muro = material("muro", "#CFE0E8", 0.7)
    teja = material("teja", "#4F5D7A", 0.6)
    puerta = material("puerta", "#E0A43A", 0.5)
    marco = material("marco", "#FFFFFF", 0.5)
    vidrio = material("vidrio", "#8EC9E8", 0.15)
    tronco = material("tronco", "#8A5A35", 0.7)
    hojas = material("hojas", "#3E9E4A", 0.7)
    cerca = material("cerca", "#F4F1EA", 0.6)

    bloque("pasto", (30, 30, 0.2), (0, 6, -0.1), pasto, bevel=0)
    bloque("anden", (3.0, 30, 0.08), (0, 0, 0.0), anden, bevel=0.02)
    for i in range(-6, 7):
        bloque("junta", (3.02, 0.03, 0.09), (0, i * 1.5, 0.0), material("j", "#BDB7AE"), bevel=0)
    # casa
    bloque("casa", (9, 5, 4.2), (0.5, 9, 2.1), muro, bevel=0.05)
    bloque("techo", (9.8, 5.8, 0.5), (0.5, 9, 4.45), teja, bevel=0.1)
    bloque("techo2", (8.2, 4.6, 0.6), (0.5, 9, 4.95), teja, bevel=0.1)
    bloque("puerta", (1.4, 0.2, 2.5), (-1.6, 6.45, 1.25), puerta, bevel=0.03)
    bloque("marco_p", (1.7, 0.15, 2.75), (-1.6, 6.5, 1.37), marco, bevel=0.02)
    for x in (1.4, 3.6):
        bloque("marco_v", (1.6, 0.15, 1.5), (x, 6.5, 2.3), marco, bevel=0.02)
        bloque("vidrio", (1.3, 0.12, 1.2), (x, 6.45, 2.3), vidrio, bevel=0.01)
        bloque("jardinera", (1.7, 0.4, 0.3), (x, 6.3, 1.4), material("jar", "#B5653A"), bevel=0.03)
    # cerca de bloques
    for x in [-5 + i * 0.7 for i in range(15)]:
        if -2.4 < x < -0.8:
            continue
        bloque("poste", (0.18, 0.18, 0.9), (x, 4.2, 0.45), cerca, bevel=0.03)
    bloque("riel", (10.5, 0.12, 0.12), (0, 4.2, 0.7), cerca, bevel=0.02)
    # árbol de bloques
    bloque("tronco", (0.5, 0.5, 2.6), (-4.8, 5.5, 1.3), tronco, bevel=0.05)
    bloque("copa", (2.6, 2.6, 2.2), (-4.8, 5.5, 3.3), hojas, bevel=0.25)
    bloque("copa2", (1.8, 1.8, 1.4), (-4.6, 5.3, 4.6), hojas, bevel=0.2)
    # arbusto
    bloque("arbusto", (1.4, 1.0, 0.9), (4.2, 5.4, 0.45), hojas, bevel=0.2)


def luz_y_camara():
    w = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    grad = nt.nodes.new("ShaderNodeTexGradient")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_rgba("#CFEAFB")
    ramp.color_ramp.elements[1].position = 0.3
    ramp.color_ramp.elements[1].color = hex_rgba("#5FB2EE")
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.9

    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy = 3.2
    sol.angle = math.radians(8)
    sol.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("sol", sol)
    so.rotation_euler = (math.radians(50), math.radians(-10), math.radians(-35))
    bpy.context.collection.objects.link(so)
    # luz de relleno frontal suave para la cara
    rel = bpy.data.lights.new("relleno", "AREA")
    rel.energy = 120
    rel.size = 4
    ro = bpy.data.objects.new("relleno", rel)
    ro.location = (1.5, -6, 3.5)
    ro.rotation_euler = (math.radians(70), 0, math.radians(12))
    bpy.context.collection.objects.link(ro)

    cam = bpy.data.cameras.new("cam")
    cam.lens = 32
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 4.0
    co = bpy.data.objects.new("cam", cam)
    co.location = (0.5, -2.6, 2.6) if PLANO == "primer" else (1.1, -5.4, 2.05)
    bpy.context.collection.objects.link(co)
    objetivo = pivote("objetivo", (0, 0, 2.45) if PLANO == "primer" else (0, 0, 2.1))
    t = co.constraints.new("TRACK_TO")
    t.target = objetivo
    cam.dof.focus_object = objetivo
    bpy.context.scene.camera = co


def render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    limpiar()
    cara_png = os.path.join(os.path.dirname(OUT), "cara_preocupado.png")
    dibujar_cara(cara_png)
    personaje(cara_png)
    escenario()
    luz_y_camara()
    render()
    print("OK", OUT)
