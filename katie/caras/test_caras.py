import json
from pathlib import Path

import pytest
from PIL import Image

KATIE = Path(__file__).resolve().parents[1]
BANCO = KATIE / "caras/png/katie"
EMOCIONES = json.loads((KATIE / "identidad/identidad.json").read_text())["caras"]["banco_minimo"]


def test_banco_katie_completo():
    for emocion in EMOCIONES:
        for boca in "ac":
            with Image.open(BANCO / f"{emocion}_{boca}.png") as imagen:
                assert imagen.size == (1024, 1024)
                assert imagen.mode == "RGBA"
                assert imagen.getpixel((0, 0))[3] == 0


@pytest.mark.parametrize("emocion", EMOCIONES)
def test_boca_abierta_distinta_de_cerrada(emocion):
    with (
        Image.open(BANCO / f"{emocion}_a.png") as abierta,
        Image.open(BANCO / f"{emocion}_c.png") as cerrada,
    ):
        assert abierta.tobytes() != cerrada.tobytes()
        assert abierta.crop((0, 0, 1024, 700)).tobytes() == cerrada.crop((0, 0, 1024, 700)).tobytes()
