"""Blender -b --python-exit-code 1 -P blender/preview_lahar.py -- 7 8 12"""
import json
import runpy
import sys
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
shots = json.loads((root / "work/shots_v4.json").read_text())
for number in sys.argv[sys.argv.index("--")+1:]:
    shot = shots[int(number)-1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render = scene.render
    render.resolution_x = 540
    render.resolution_y = 960
    render.resolution_percentage = 100
    module = runpy.run_path(str(root / "blender/planos" / (shot["id"] + ".py")))
    module["build"](scene)
    assert scene.frame_end == shot["b"] - shot["a"]
    render.use_persistent_data = int(number) != 8
    scene.cycles.samples = 2
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    render.image_settings.file_format = "JPEG"
    render.image_settings.quality = 93
    folder = root / "blender/render/v4" / shot["id"]
    folder.mkdir(parents=True,exist_ok=True)
    # Revisar primero inicio, mitad y final. Se reutilizan en la secuencia.
    for f in (1, scene.frame_end//2, scene.frame_end):
        scene.frame_set(f)
        render.filepath = str(folder / f"f{f:04}.jpg")
        bpy.ops.render.render(write_still=True)
    render.filepath = str(folder / "f####")
    # Dos rangos excluyen los tres cuadros de control y sustituyen una prueba anterior.
    middle = scene.frame_end // 2
    last = scene.frame_end
    for start, end in ((2, middle-1), (middle+1, last-1)):
        scene.frame_start = start
        scene.frame_end = end
        bpy.ops.render.render(animation=True)
    scene.frame_start, scene.frame_end = 1, last
