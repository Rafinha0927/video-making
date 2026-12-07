from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets"))
import mapa_radio_v4


def build(scene):
    mapa_radio_v4.build(scene, 14)
