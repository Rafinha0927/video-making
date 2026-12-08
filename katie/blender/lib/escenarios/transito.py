"""Tránsito y peatones de la apertura del bus."""
from math import radians

import bpy
from mathutils import Vector

from .. import bloque, material, pivote
from ..camara import camara
from ..movimientos import caminar, claves
from ..personaje import crear_personaje
from .bus import cabina


def barra(nombre, desde, hasta, ancho, mat, padre):
    inicio, fin = Vector(desde), Vector(hasta)
    return bloque(nombre, (ancho, ancho, (fin-inicio).length), (inicio+fin)/2,
                  mat, ancho*.2, (fin-inicio).to_track_quat("Z", "Y").to_euler(), padre)


def ciudad(cuadros):
    letrero = bpy.data.objects["LIBRERÍA"]
    letrero.data.body = "SUPERMERCADO"
    for objeto in bpy.data.objects:
        if objeto.name.startswith(("Fachada", "Cubierta", "Puerta", "Marco", "Vidrio", "Travesaño",
                                  "Toldo", "Faldón", "Letrero")) and 0 < objeto.location.y < 12:
            objeto.location.x -= 8
    letrero.location.x -= 8
    bpy.data.objects["PANADERÍA"].location.x -= 8
    hormigon = material("Edificios del fondo", "#9BAFBF")
    panel = material("Cristales del fondo", "#738F9F")
    for i, (x,y,alto) in enumerate([(-23,9,7),(-23,4,9),(-24,-1,8),(-23,-6,10),(-17,-5,5)]):
        bloque("Edificio de ciudad", (3.7,3.6,alto), (x,y,alto/2), hormigon)
        for piso in range(1, int(alto)):
            bloque("Banda de ventanas", (.07,2.8,.40), (x+1.87,y,piso), panel, .02)
    paletas = [("#9F6D74", "#4F5667", "#C59473"), ("#617F75", "#535262", "#8D614A"),
               ("#737A9F", "#4D5B66", "#DAB390")]
    for i, (ropa, pantalon, piel) in enumerate(paletas):
        ficha = dict(proporciones="adulto", pelo="corto", accesorios=[],
                     colores=dict(piel=piel, pelo="#443530", torso=ropa, detalle=ropa, pantalon=pantalon),
                     ropa=dict(zapatos="#393340"))
        persona = crear_personaje(ficha, f"peaton_{i}")
        persona.scale = (.44,)*3
        sentido = -1 if i == 1 else 1
        persona.rotation_euler.z = radians(90*sentido)
        x, y = [(-10, 6.9), (-7.7, 6.4), (1.3, -2.85)][i]
        caminar(persona, 1, cuadros, (x,y,0), (x+sentido*1.05,y,0))
    goma = material("Neumáticos de ciudad", "#293548")
    cristal = material("Cristal de autos", "#9DC6D7")
    luz = material("Pilotos de autos", "#B84B61")
    for i, (x,y,color,vel) in enumerate([(-9,2.45,"#9C5662",-2.6),(-17,4.9,"#758A81",5.2)]):
        raiz = pivote(f"Auto {i+1}", (x,y,0))
        pintura = material("Pintura de auto", color)
        bloque("Carrocería", (3.5,1.58,.58), (0,0,.60), pintura, .14, padre=raiz)
        bloque("Cabina acristalada", (1.8,1.38,.50), (.26,0,1.10), cristal, .08, padre=raiz)
        bloque("Techo", (1.4,1.42,.12), (.26,0,1.37), pintura, .07, padre=raiz)
        for eje in (-1.12,1.12):
            for lado in (-.75,.75):
                bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.3,depth=.19)
                rueda = bpy.context.object
                rueda.parent = raiz
                rueda.location = (eje,lado,.27)
                rueda.rotation_euler.x = radians(90)
                rueda.data.materials.append(goma)
        for lado in (-.53,.53):
            bloque("Piloto", (.09,.27,.14), (1.77,lado,.69), luz, .03, padre=raiz)
        claves(raiz,"location",1)
        raiz.location.x += vel
        claves(raiz,"location",cuadros)


def pov_conduciendo(cuadros):
    puesto = cabina()
    raiz = puesto["raiz"]
    raiz.location = (2.2,2.6,.78)
    oscuro = puesto["tablero"].data.materials[0]
    bloque("Borde inferior del parabrisas", (.16,2.35,.17), (-.72,0,1.31), oscuro, padre=raiz)
    bloque("Dintel del parabrisas", (.19,2.45,.16), (-.72,0,2.19), oscuro, padre=raiz)
    for lado in (-1.14,1.14):
        bloque("Montante del parabrisas", (.16,.10,1), (-.72,lado,1.77), oscuro, padre=raiz)
    manga = material("Manga conductor", "#526783")
    piel = material("Piel conductor", "#BD8765")
    rueda = puesto["volante"]
    for lado in (-1,1):
        mano = (.10,lado*.23,1.30)
        barra("Antebrazo del conductor", (.69,lado*.47,.98), mano, .16, manga, raiz)
        bloque("Mano al volante", (.15,.13,.12), mano, piel, .04, padre=raiz)
    claves(rueda,"rotation_euler",1)
    rueda.rotation_euler.z += radians(9)
    claves(rueda,"rotation_euler",cuadros)
    cam = camara("pov",(-12,6.65,1.50),desde=(3.23,2.60,2.47))
    cam.data.lens = 19
    cam.parent = raiz
    cam.location -= raiz.location
    claves(raiz,"location",1)
    raiz.location.x -= 2.8
    claves(raiz,"location",cuadros)
    return cam
