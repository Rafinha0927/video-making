import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from bocas import calcular  # noqa: E402


def tono_con_silencio(tmp_path, voz_s, silencio_s, db):
    """Un tono de 220 Hz de voz_s segundos al volumen db, seguido de silencio_s segundos de silencio."""
    ruta = str(tmp_path / f"voz_{voz_s}_{silencio_s}_{abs(db)}.wav")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=220:duration={voz_s}:sample_rate=48000",
        "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono:d={silencio_s}",
        "-filter_complex", f"[0]aformat=sample_fmts=flt,volume={db}dB[v];[v][1]concat=n=2:v=0:a=1",
        "-c:a", "pcm_s16le", ruta], check=True)
    return ruta


def test_silencio_cierra_y_voz_abre(tmp_path):
    a = tono_con_silencio(tmp_path, voz_s=0.5, silencio_s=0.5, db=-6)  # 30 cuadros
    b = calcular(a)
    assert len(b) == 30 and all(b[:12]) and not any(b[18:])


def test_voz_baja_tambien_abre(tmp_path):
    assert any(calcular(tono_con_silencio(tmp_path, voz_s=0.5, silencio_s=0.5, db=-40)))


def test_bloques_de_paso(tmp_path):
    b = calcular(tono_con_silencio(tmp_path, 0.5, 0.5, -6))
    assert all(b[i] == b[i - i % 3] for i in range(len(b)))
