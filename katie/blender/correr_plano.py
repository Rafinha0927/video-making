"""Construye un plano del episodio y renderiza su fija o previa."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import IDENTIDAD
from lib.render import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodio", type=Path)
    parser.add_argument("id_plano")
    parser.add_argument("modo", choices=("fija", "previa"))
    parser.add_argument("--cuadro", type=int, help="Cuadro local para la fija")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    episodio = args.episodio.resolve()
    planos = json.loads((episodio / "planos.json").read_text())["planos"]
    plano = next((p for p in planos if p["id"] == args.id_plano), None)
    if plano is None:
        parser.error(f"Plano ausente en planos.json: {args.id_plano}")

    if args.cuadro is not None and (args.modo != "fija" or not 1 <= args.cuadro <= plano["cuadros"]):
        parser.error("--cuadro debe estar dentro del plano y solo se admite en modo fija")

    fps = IDENTIDAD["formato"]["fps"]
    bocas = {}
    for linea in plano["lineas"]:
        archivo = episodio / "bocas" / f"{linea['id']}.json"
        if archivo.is_file():
            bocas[linea["id"]] = json.loads(archivo.read_text())
    ctx = dict(plano=plano, fps=fps, cuadros=plano["cuadros"], bocas=bocas)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    escena.frame_start = 1
    escena.frame_end = ctx["cuadros"]
    escena.render.fps = fps
    ruta = episodio / "planos" / f"{args.id_plano}.py"
    spec = importlib.util.spec_from_file_location(args.id_plano, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    modulo.construir(ctx)
    salida = episodio / "render" / args.modo / args.id_plano
    render(args.modo, salida / "fija.png" if args.modo == "fija" else salida, frame=args.cuadro)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
