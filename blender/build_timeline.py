"""B7: arma la línea de tiempo del video en Blender a partir de work/shots.json.

Crea:
- una escena por plano ("plano_<id>") con la duración exacta de ese plano.
  Si existe blender/planos/<id>.py con una función build(scene), la ejecuta para armar el plano.
  Si no, deja un plano provisional con cámara 9:16 y un cartel con el id, para ver el ritmo.
- la escena "MONTAJE" (1080x1920, 30 fps) con cada plano como tira en el editor de video,
  la voz como tira de audio y un marcador por plano.

Uso (con Blender instalado o con `pip install bpy`):
  python3 blender/build_timeline.py --out blender/render/timeline.blend [--shots work/shots.json] [--voz voice/voice.mp3]
  blender -b -P blender/build_timeline.py -- --out ...      (con Blender de escritorio)
Para renderizar el montaje: abrir timeline.blend, escena MONTAJE, Render Animation.
"""
import argparse, importlib.util, json, os, sys
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TINTA, MARFIL = (0.129, 0.082, 0.078, 1), (1.0, 0.89, 0.71, 1)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--shots", default=os.path.join(ROOT, "work/shots.json"))
    p.add_argument("--voz", default=os.path.join(ROOT, "voice/voice.mp3"))
    p.add_argument("--out", default=os.path.join(ROOT, "blender/render/timeline.blend"))
    return p.parse_args(argv)


def formato(scene):
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps, r.fps_base = 30, 1.0


def provisional(scene, sid):
    """Plano provisional: cámara y cartel con el id, para revisar el ritmo antes de tener el plano real."""
    cam_data = bpy.data.cameras.new(f"cam_{sid}")
    cam_data.lens = 35
    cam = bpy.data.objects.new(f"cam_{sid}", cam_data)
    cam.location = (0, -6, 0)
    cam.rotation_euler = (1.5708, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    txt = bpy.data.curves.new(f"cartel_{sid}", "FONT")
    txt.body, txt.align_x, txt.align_y, txt.size = sid.upper(), "CENTER", "CENTER", 0.5
    ob = bpy.data.objects.new(f"cartel_{sid}", txt)
    ob.rotation_euler = (1.5708, 0, 0)
    mat = bpy.data.materials.new(f"tinta_{sid}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = TINTA
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    txt.materials.append(mat)
    scene.collection.objects.link(ob)
    world = bpy.data.worlds.new(f"fondo_{sid}")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = MARFIL
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world
    # Cycles con 1 muestra: funciona sin tarjeta gráfica (nube) y tarda una fracción de segundo.
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "Standard"


def armar_plano(scene, sid):
    ruta = os.path.join(ROOT, "blender/planos", f"{sid}.py")
    if os.path.exists(ruta):
        spec = importlib.util.spec_from_file_location(f"plano_{sid}", ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.build(scene)
        if scene.camera is None:
            raise RuntimeError(f"{ruta}: build() no dejó cámara en la escena")
    else:
        provisional(scene, sid)


def main():
    a = args()
    shots = json.load(open(a.shots))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    montaje = bpy.data.scenes[0]
    montaje.name = "MONTAJE"
    formato(montaje)
    montaje.view_settings.view_transform = "Standard"
    total = shots[-1]["b"]
    montaje.frame_start, montaje.frame_end = 0, total - 1
    seq = montaje.sequence_editor_create()
    for ch, sh in enumerate(shots):
        sid, dur = sh["id"], sh["b"] - sh["a"]
        sc = bpy.data.scenes.new(f"plano_{sid}")
        formato(sc)
        sc.frame_start, sc.frame_end = 1, dur
        armar_plano(sc, sid)
        st = seq.strips.new_scene(name=f"plano_{sid}", scene=sc, channel=2 + ch % 2, frame_start=sh["a"])
        st.frame_final_duration = dur
        montaje.timeline_markers.new(sid, frame=sh["a"])
    if os.path.exists(a.voz):
        v = seq.strips.new_sound(name="voz", filepath=a.voz, channel=1, frame_start=0)
        v.show_waveform = True
    else:
        print(f"AVISO: no encontré la voz en {a.voz}")
    # Cuadros PNG numerados; el MP4 final se arma con ffmpeg + work/mix.wav (B12),
    # así un fallo de render no obliga a repetir todo y funciona igual en Blender 4.x y 5.x.
    montaje.render.image_settings.file_format = "PNG"
    montaje.render.filepath = os.path.join(ROOT, "blender/render/cuadros/f")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    print(f"OK {len(shots)} planos, {total} cuadros ({total/30:.2f} s) -> {a.out}")


if __name__ == "__main__":
    main()
