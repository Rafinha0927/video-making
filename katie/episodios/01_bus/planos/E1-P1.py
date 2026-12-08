from math import radians

import bpy

from lib.camara import camara
from lib.escenarios.bus import bus_exterior
from lib.escenarios.calle import calle
from lib.escenarios.transito import ciudad, pov_conduciendo
from lib.movimientos import correr, claves, pivote_de
from lib.personaje import crear_katie


def construir(ctx):
    calle()
    ciudad(ctx["cuadros"])
    apertura = 36
    frontal = pov_conduciendo(apertura)
    bus = bus_exterior()["raiz"]
    bus.scale = (1.24,1.24,1.24)
    bus.location.y = -.55
    for cuadro, x in ((apertura+1, -1.4), (ctx["cuadros"], -4.0)):
        bus.location.x = x
        claves(bus, "location", cuadro)
    katie = crear_katie()
    katie.scale = (.61,)*3
    katie.rotation_euler.z = radians(-90)
    correr(katie, apertura+1, ctx["cuadros"], (5.6, -1.55, 0.04), (3.65, -1.55, 0.04))
    # El brazo del café queda estabilizado mientras el otro marca la zancada.
    hombro = pivote_de(katie, "hombro_R")
    hombro.animation_data_clear()
    hombro.rotation_euler.x = radians(-53)
    bolso = pivote_de(katie, "bolso")
    bolso.location.x = 0.58
    bolso.location.y = 0.02
    correa = pivote_de(katie, "correa")
    correa.location.x *= -1
    correa.rotation_euler.y *= -1
    for cuadro, giro in ((37,-10),(41,12),(46,-10),(50,12),(54,-10)):
        bolso.rotation_euler.y = radians(giro)
        claves(bolso, "rotation_euler", cuadro)
    exterior = camara("general", (1.2, 1.2, 1.55), desde=(10.3, -7.6, 4.35))
    exterior.data.lens = 24
    escena = bpy.context.scene
    escena.timeline_markers.new("POV · volante", frame=1).camera = frontal
    escena.timeline_markers.new("Katie tras el bus", frame=apertura+1).camera = exterior
    escena.camera = frontal
    for obj in [bus,*bus.children_recursive,katie,*katie.children_recursive]:
        obj.hide_render = True
        claves(obj,"hide_render",1,"CONSTANT")
        obj.hide_render = False
        claves(obj,"hide_render",apertura+1,"CONSTANT")
    for obj in frontal.parent.children_recursive:
        if obj.type == "MESH":
            claves(obj,"hide_render",1,"CONSTANT")
            obj.hide_render = True
            claves(obj,"hide_render",apertura+1,"CONSTANT")
