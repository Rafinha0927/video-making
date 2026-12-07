"""Movimiento de los planos de personajes (02, 04, 05, 10, 13).

Se aplica después de construir la escena: cámara que respira, cabezas y
cuerpos que nunca se congelan, lluvia y ceniza que caen en bucle.
"""
from math import pi
import bpy
from mathutils import Vector


def _find(name):
    for obj in bpy.data.objects:
        if obj.name == name or obj.name.split('.')[0] == name:
            return obj
    return None


def _driver(obj, path, index, expr):
    fc = obj.driver_add(path, index)
    fc.driver.type = 'SCRIPTED'
    fc.driver.expression = expr
    return fc


def camara(scene, mover, lente=None):
    """Desplaza la cámara `mover` (x, y, z) con entrada y salida suaves."""
    cam = scene.camera
    end = scene.frame_end
    cam.keyframe_insert('location', frame=1)
    if lente:
        cam.data.keyframe_insert('lens', frame=1)
    cam.location = cam.location + Vector(mover)
    cam.keyframe_insert('location', frame=end)
    if lente:
        cam.data.lens = lente
        cam.data.keyframe_insert('lens', frame=end)


def respira(nombre, amp=.012, periodo=46, fase=0):
    root = _find(nombre)
    if not root:
        return
    z = root.location.z
    s = root.scale.z
    _driver(root, 'location', 2, f"{z:.4f}+{amp:.4f}*abs(sin(frame*{pi/periodo:.5f}+{fase}))")
    _driver(root, 'scale', 2, f"{s:.4f}*(1+.012*sin(frame*{2*pi/periodo:.5f}+{fase}))")


def cabeza(nombre, amp=.05, periodo=60, fase=0, gira=0, desde=1, hasta=None):
    """Balanceo de cabeza; `gira` suma un giro progresivo entre desde y hasta."""
    head = _find(nombre + ' · cabeza')
    if not head:
        return
    y0 = head.rotation_euler.y
    expr = f"{y0:.4f}+{amp:.4f}*sin(frame*{2*pi/periodo:.5f}+{fase})"
    if gira:
        hasta = hasta or desde + 12
        expr += (f"+{gira:.4f}*min(1,max(0,(frame-{desde})/{hasta-desde}))**2"
                 f"*(3-2*min(1,max(0,(frame-{desde})/{hasta-desde})))")
    _driver(head, 'rotation_euler', 1, expr)


def risa(nombre, desde, amp=.11, periodo=9):
    head = _find(nombre + ' · cabeza')
    root = _find(nombre)
    y0 = head.rotation_euler.y
    z0 = root.location.z
    on = f"min(1,max(0,(frame-{desde})/6))"
    _driver(head, 'rotation_euler', 1, f"{y0:.4f}+{on}*{amp}*sin(frame*{2*pi/periodo:.5f})")
    _driver(root, 'location', 2, f"{z0:.4f}+{on}*.05*abs(sin(frame*{pi/periodo:.5f}))")


def cae(objs, velocidad, alto, piso, deriva=0):
    """Caída en bucle entre piso y piso+alto (cuadros a 30 fps)."""
    for obj in objs:
        z0 = obj.location.z - piso
        _driver(obj, 'location', 2,
                f"{piso:.3f}+({z0:.3f}-frame*{velocidad:.4f})%{alto:.3f}")
        if deriva:
            x0 = obj.location.x
            _driver(obj, 'location', 0, f"{x0:.3f}+{deriva}*sin(frame*.05+{z0:.2f})")


def parpadeo(luz, base, amp, periodo=7):
    _driver(luz.data, 'energy', -1, f"{base}*(1+{amp}*sin(frame*{2*pi/periodo:.4f})*sin(frame*.37))")


def animar(scene, number, stage):
    end = scene.frame_end
    if number == 2:      # Ceniza: Andrés sacude el cuaderno de Sofía
        camara(scene, (0, 1.2, -.2), lente=62)
        respira('Andrés', periodo=50)
        respira('Sofía', periodo=42, fase=1)
        cabeza('Andrés', amp=.06, periodo=24)          # sacude la ceniza
        cabeza('Sofía', amp=.04, periodo=70, fase=2, gira=.14, desde=end*.5, hasta=end*.5+20)
        cae(stage.falling, .018, 6.5, 0, deriva=.05)
    elif number == 4:    # Papá se ríe: "es ceniza, mijo"
        camara(scene, (.25, 1.4, -.2))
        respira('Andrés', periodo=48)
        cabeza('Andrés', amp=.03, periodo=55, gira=-.12, desde=10, hasta=28)
        risa('Papá', desde=24)
    elif number == 5:    # Erupción tras la lluvia
        camara(scene, (0, 1.4, .1), lente=34)
        for obj in scene.objects:
            if obj.type == 'LIGHT' and obj.data.energy >= 2000:
                parpadeo(obj, obj.data.energy, .35)
        cae(stage.falling, .33, 9.84, .16)
    elif number == 10:   # El rugido: los vecinos se giran
        camara(scene, (0, 1.4, -.05), lente=43)
        for i, n in enumerate(('Vecino 1', 'Vecino 2', 'Vecino 3', 'Andrés')):
            respira(n, periodo=40 + i * 5, fase=i)
            cabeza(n, amp=.03, periodo=50 + i * 7, fase=i,
                   gira=(.2 if i % 2 else -.2), desde=35 + i * 6, hasta=50 + i * 6)
        cae(stage.falling, .33, 9.84, .16)
    elif number == 13:   # Amanecer: la cámara se aleja y descubre el lodo
        camara(scene, (0, 1.0, -.15), lente=46)
        respira('Andrés', periodo=70)
        respira('Sofía', periodo=64, fase=1)
        cabeza('Sofía', amp=.02, periodo=80, gira=-.2, desde=end*.45, hasta=end*.45+24)


def animar_mapa(scene, number):
    """Planos del mapa y la radio (01, 03, 09, 14): solo cámara."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'
    if number == 1:      # gancho: empuje lento hacia el mapa
        camara(scene, (-.55, 1.2, -.12), lente=58)
    elif number == 3:    # la radio repite: calma
        camara(scene, (-.22, .5, -.05), lente=60)
    elif number == 9:    # apagón: casi quieta, el corte de luz manda
        camara(scene, (-.1, .25, 0))
    elif number == 14:   # cierre: baja sobre el mapa en el lodo
        camara(scene, (.3, 1.1, -.85), lente=50)
