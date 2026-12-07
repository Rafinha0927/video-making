"""Renderiza los planos 2.5D del corte v4 (vista previa 540x960).
python3 blender/render_capas_v4.py [ids...]"""
import json, sys
from pathlib import Path
import bpy
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "blender/assets"))
import capas
PLANOS = {
 "02_ceniza": ("p02.png", "empuje", "ceniza", None),
 "04_papa": ("p03.png", "empuje", None, None),
 "05_erupcion": ("p07.png", "empuje", "lluvia", None),
 "07_escala": ("p08.png", "subir", "lluvia", None),
 "08_hacia_armero": ("p09.png", "bajar", "lluvia", None),
 "10_vecinos": ("p10.png", "empuje", "lluvia", None),
 "12_techos": ("p11.png", "alejar", "lluvia", None),
 "13_amanecer": ("p12.png", "alejar", None, None),
}
shots = {s["id"]: s for s in json.loads((RAIZ / "work/shots_v4.json").read_text())}
ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(PLANOS)
for sid in ids:
    img, mov, fx, ap = PLANOS[sid]
    s = shots[sid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, s["b"] - s["a"] - 1
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 2
    sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.fps = 30
    capas.build(sc, img, mov=mov, fx=fx, apagon_en=ap)
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    sc.render.filepath = str(RAIZ / "blender/render/v4" / sid / "f")
    bpy.ops.render.render(animation=True)
    print("LISTO", sid, flush=True)
