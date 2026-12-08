"""Claves para poses de cuerpo rígido."""
from math import pi, radians, sin

from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector


def claves(objeto, ruta, cuadro, interpolacion="LINEAR"):
    objeto.keyframe_insert(data_path=ruta, frame=cuadro)
    anim = objeto.animation_data
    canal = action_get_channelbag_for_slot(anim.action, anim.action_slot)
    for curva in canal.fcurves:
        if curva.data_path == ruta:
            for punto in curva.keyframe_points:
                if punto.co.x == cuadro:
                    punto.interpolation = interpolacion


def pivote_de(raiz, parte):
    return next(obj for obj in raiz.children if obj.name.startswith(f"{raiz.name.rsplit('.raiz', 1)[0]}.{parte}"))


def _desplazar(raiz, f0, f1, desde, hasta, ciclo, pierna, brazo, inclinacion, rebote):
    if f1 < f0:
        raise ValueError("El último cuadro debe ser igual o posterior al primero")
    inicio, destino = Vector(desde), Vector(hasta)
    caderas = [pivote_de(raiz, f"cadera_{lado}") for lado in ("L", "R")]
    hombros = [pivote_de(raiz, f"hombro_{lado}") for lado in ("L", "R")]
    for cuadro in range(f0, f1 + 1):
        paso = cuadro - f0
        fase = 2 * pi * paso / ciclo
        balanceo = sin(fase + pi / 2)
        raiz.location = inicio.lerp(destino, paso / max(1, f1 - f0) if f1 > f0 else 1)
        if cuadro not in (f0, f1):
            raiz.location.z += rebote * abs(sin(fase))
        raiz.rotation_euler.x = radians(-inclinacion)
        claves(raiz, "location", cuadro)
        claves(raiz, "rotation_euler", cuadro)
        for cadera, hombro, signo in zip(caderas, hombros, (1, -1)):
            cadera.rotation_euler.x = radians(pierna) * balanceo * signo
            hombro.rotation_euler.x = -radians(brazo) * balanceo * signo
            claves(cadera, "rotation_euler", cuadro)
            claves(hombro, "rotation_euler", cuadro)


def correr(raiz, f0, f1, desde, hasta):
    _desplazar(raiz, f0, f1, desde, hasta, 10, 55, 70, 12, 0)


def caminar(raiz, f0, f1, desde, hasta):
    _desplazar(raiz, f0, f1, desde, hasta, 16, 30, 30, 0, 0.05)


def golpe_palma(raiz, lado, f0, golpes=3):
    hombro = pivote_de(raiz, f"hombro_{lado.upper()}")
    reposo = hombro.rotation_euler.copy()
    for golpe in range(golpes):
        for avance, angulo in ((0, -60), (4, -95), (6, -70), (9, None)):
            hombro.rotation_euler.x = reposo.x if angulo is None else radians(angulo)
            claves(hombro, "rotation_euler", f0 + golpe * 10 + avance)


def parpadeo(raiz, f0, f1):
    from .caras import animar_parpadeo
    animar_parpadeo(raiz, f0, f1)
