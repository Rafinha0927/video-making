"""Salida de pruebas y previsualizaciones de Katie."""
from pathlib import Path

import bpy

from . import IDENTIDAD


def render(modo, salida, frame=None):
    if modo not in ("fija", "previa"):
        raise ValueError(f"Modo de render no disponible: {modo}")
    escena = bpy.context.scene
    escena.render.engine = "CYCLES"
    escena.cycles.device = "CPU"
    escena.cycles.samples = 32 if modo == "fija" else 8
    escena.cycles.use_denoising = True
    escena.render.resolution_x = 540
    escena.render.resolution_y = 960
    escena.render.resolution_percentage = 100
    escena.render.fps = IDENTIDAD["formato"]["fps"]
    escena.render.fps_base = 1
    escena.render.film_transparent = False
    escena.render.image_settings.file_format = "PNG"
    escena.view_settings.view_transform = "AgX"
    escena.view_settings.look = "AgX - Medium High Contrast"
    salida = Path(salida).resolve()
    if modo == "fija":
        salida.parent.mkdir(parents=True, exist_ok=True)
        escena.render.filepath = str(salida)
        centro = (escena.frame_start + escena.frame_end) // 2
        escena.frame_set(centro if frame is None else frame)
        bpy.ops.render.render(write_still=True)
    else:
        salida.mkdir(parents=True, exist_ok=True)
        escena.render.use_persistent_data = True
        escena.render.filepath = str(salida / "####")
        bpy.ops.render.render(animation=True)
