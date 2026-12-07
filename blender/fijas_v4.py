"""Blender -b -t 4 -P blender/fijas_v4.py -- 1 3 9 14"""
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
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    module = runpy.run_path(str(root / "blender/planos" / (shot["id"] + ".py")))
    module["build"](scene)
    assert scene.frame_end - scene.frame_start + 1 == shot["b"] - shot["a"]
    # Momento de máxima lectura para los planos que ya tienen movimiento.
    key_pose = {7: .83, 8: 1, 12: .68}.get(int(number), 0)
    scene.frame_set(1 + round(key_pose * (scene.frame_end - 1)))
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(root / "stills/v4" / (shot["id"] + ".jpg"))
    bpy.ops.render.render(write_still=True)
