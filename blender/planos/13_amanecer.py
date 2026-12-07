from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets"))
import personajes_v4


def build(scene):
    personajes_v4.build(scene, 13)
