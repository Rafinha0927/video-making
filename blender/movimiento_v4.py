"""Vista previa en doses a 30 fps: blender -b -P blender/movimiento_v4.py -- 2 4 5 10 13"""
import json
import runpy
import sys
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
shots = json.loads((root/'work/shots_v4.json').read_text())
for arg in sys.argv[sys.argv.index('--')+1:]:
    shot = shots[int(arg)-1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render = scene.render
    render.resolution_x, render.resolution_y = 360,640
    render.resolution_percentage = 100
    module = runpy.run_path(str(root/'blender/planos'/(shot['id']+'.py')))
    module['build'](scene)
    assert scene.frame_end == shot['b']-shot['a']
    render.use_freestyle = False
    render.use_persistent_data = True
    render.image_settings.file_format = 'JPEG'
    render.image_settings.quality = 95
    scene.cycles.samples = 1
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    folder = root/'blender/render/movimiento'/shot['id']
    folder.mkdir(parents=True,exist_ok=True)
    scene.frame_step = 2
    render.filepath = str(folder/'f####')
    bpy.ops.render.render(animation=True)
