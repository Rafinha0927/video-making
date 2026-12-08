import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from previa import montar  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EP = os.path.join(RAIZ, "katie", "episodios", "01_bus")


def _plano(id_, t0, t1, lineas=(), textos=()):
    return {"id": id_, "escena": 1, "t0": t0, "t1": t1, "cuadros": round((t1 - t0) * 30),
            "lineas": [{"id": f"{id_}-L1", "personaje": p, "texto_voz": "x"} for p in lineas],
            "textos_pantalla": list(textos)}


def _episodio(tmp_path, voz_s=1.5):
    """Dos planos de 0,8 s con cuadros de color; una voz de `voz_s` segundos en el primero."""
    ep = tmp_path / "ep"
    planos = [_plano("E1-P1", 0.0, 0.8, ["NARRADOR"], ["Título"]), _plano("E1-P2", 0.8, 1.6)]
    (ep / "voces").mkdir(parents=True)
    json.dump({"fps": 30, "planos": planos}, open(ep / "planos.json", "w"))
    for p, color in zip(planos, ("red", "blue")):
        d = ep / "render" / "previa" / p["id"]
        d.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=540x960:d={p['cuadros'] / 30}:r=30",
                        str(d / "f%04d.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=f=300:d={voz_s}", str(ep / "voces" / "E1-P1-L1.mp3")], check=True)
    json.dump({"desfase_s": 0.0, "palabras": [["hola", 0.0, 0.5], ["mundo", 0.6, 1.4]]}, open(ep / "voces" / "E1-P1-L1.json", "w"))
    return str(ep)


def rms_entre(ruta, a, b):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(a), "-t", str(b - a), "-i", ruta, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(out.split("mean_volume:")[1].split("dB")[0])


def test_duracion_y_formato(tmp_path):
    out = str(tmp_path / "e1.mp4")
    assert abs(montar(_episodio(tmp_path), 1, out) - 1.6) < 0.04
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "csv=p=0", out],
                          capture_output=True, text=True).stdout
    assert "video,540,960" in info and "audio" in info


def test_voz_larga_no_se_recorta(tmp_path):
    """Una voz de 1,5 s en un plano de 0,8 s sigue sonando en el plano siguiente."""
    out = str(tmp_path / "e1.mp4")
    montar(_episodio(tmp_path), 1, out)
    assert rms_entre(out, 0.9, 1.4) > -40


@pytest.mark.skipif(not os.path.isdir(os.path.join(EP, "render", "previa", "E1-P6")), reason="faltan los renders de previa")
def test_duracion_escena_1_real(tmp_path):
    assert abs(montar(EP, 1, str(tmp_path / "e1.mp4")) - 9.1) < 0.04


def test_dos_voces_y_ruta_relativa(tmp_path, monkeypatch):
    ep = _episodio(tmp_path)
    datos = json.load(open(os.path.join(ep, "planos.json")))
    datos["planos"][1]["lineas"] = [{"id": "E1-P2-L1", "personaje": "ABUELA", "texto_voz": "x"}]
    json.dump(datos, open(os.path.join(ep, "planos.json"), "w"))
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=500:d=0.5", os.path.join(ep, "voces", "E1-P2-L1.mp3")], check=True)
    monkeypatch.chdir(tmp_path)
    assert abs(montar("ep", 1, "e1.mp4") - 1.6) < 0.04
