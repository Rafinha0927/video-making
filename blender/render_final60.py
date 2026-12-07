"""Render final de Armero v4: 1080x1920 a 60 fps reales.

Cada cuadro de 60 fps evalúa la escena en el subcuadro 0,5 de la línea original
de 30 fps, así que el movimiento es real (no interpolado). Usa la GPU si hay.

    blender -b -P blender/render_final60.py -- 1 2 3 4 5 7 8 9 10 12 13 14

Salida: blender/render/final60/<id>/f0001.jpg ... (2 x cuadros del plano).
Se puede cortar y relanzar: los cuadros ya hechos se saltan.
"""
import json, os, runpy, sys, time
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
SHOTS = json.loads((ROOT / 'work/shots_v4.json').read_text())
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
numeros = [int(a) for a in args] or [1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 14]
PCT = int(os.environ.get('PCT', '100'))
SAMPLES = int(os.environ.get('SAMPLES', '4'))


def gpu(scene):
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type != 'CPU']
            if devs:
                for d in prefs.devices:
                    d.use = True
                scene.cycles.device = 'GPU'
                print('GPU', kind, [d.name for d in devs], flush=True)
                return
    except Exception as e:
        print('Sin GPU:', e, flush=True)
    print('Render en CPU', flush=True)


for num in numeros:
    shot = SHOTS[num - 1]
    n = shot['b'] - shot['a']
    out = ROOT / 'blender/render/final60' / shot['id']
    out.mkdir(parents=True, exist_ok=True)
    if len(list(out.glob('f*.jpg'))) >= 2 * n:
        print('Hecho', shot['id'], flush=True)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.use_scripts_auto_execute = True
    scene = bpy.context.scene
    runpy.run_path(str(ROOT / 'blender/planos' / (shot['id'] + '.py')))['build'](scene)
    assert scene.frame_end == n, (shot['id'], scene.frame_end, n)
    gpu(scene)
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, PCT
    r.use_persistent_data = True
    scene.cycles.samples = SAMPLES
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    r.image_settings.file_format = 'JPEG'
    r.image_settings.quality = 92
    t0 = time.time()
    for k in range(2 * n):
        path = out / f'f{k + 1:04d}.jpg'
        if path.exists():
            continue
        scene.frame_set(1 + k // 2, subframe=0.5 * (k % 2))
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        if k % 20 == 0:
            print(f'{shot["id"]} {k + 1}/{2 * n}  {time.time() - t0:.0f}s', flush=True)
