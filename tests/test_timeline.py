"""Prueba de B7: la línea de tiempo respeta work/shots.json y la voz.
Uso: python3 tests/test_timeline.py  (requiere `pip install bpy`)"""
import json, subprocess, sys, os, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shots = json.load(open(os.path.join(ROOT, "work/shots.json")))
out = os.path.join(tempfile.mkdtemp(), "timeline.blend")
subprocess.run([sys.executable, "-I", os.path.join(ROOT, "blender/build_timeline.py"), "--out", out], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
import bpy
bpy.ops.wm.open_mainfile(filepath=out, load_ui=False, use_scripts=False)
m = bpy.data.scenes["MONTAJE"]
assert (m.render.resolution_x, m.render.resolution_y, m.render.fps) == (1080, 1920, 30)
assert m.frame_start == 0 and m.frame_end == shots[-1]["b"] - 1, (m.frame_start, m.frame_end)
strips = {s.name: s for s in m.sequence_editor.strips_all}
for sh in shots:
    st = strips["plano_" + sh["id"]]
    assert st.frame_final_start == sh["a"] and st.frame_final_start + st.frame_final_duration == sh["b"], (sh, st.frame_final_start, st.frame_final_duration)
    assert bpy.data.scenes["plano_" + sh["id"]].camera is not None
assert "voz" in strips and strips["voz"].type == "SOUND"
assert [mk.name for mk in sorted(m.timeline_markers, key=lambda k: k.frame)] == [s["id"] for s in shots]
print(f"OK: {len(shots)} planos, {shots[-1]['b']} cuadros")
