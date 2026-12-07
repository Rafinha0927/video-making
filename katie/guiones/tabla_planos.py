"""Genera las tablas de un guion de Katie a partir de su JSON de planos.

Uso: python3 katie/guiones/tabla_planos.py katie/guiones/01_bus_planos.json > tablas.md
Calcula el tiempo de inicio y fin de cada plano sumando las duraciones, así los tiempos
del guion nunca se descuadran al agregar o quitar planos.
"""
import json
import sys


def fmt(t):
    return f"{t:.1f}".replace(".", ",")


def main(path):
    data = json.load(open(path, encoding="utf-8"))
    t = 0.0
    n = 0
    out = []
    for esc_i, esc in enumerate(data["escenas"], 1):
        inicio = t
        filas = []
        for dur, plano, accion, dialogo, sonido in esc["planos"]:
            n += 1
            filas.append(f"| {n} | {fmt(t)}–{fmt(t + dur)} | {plano} | {accion} | {dialogo} | {sonido} |")
            t = round(t + dur, 3)
        out.append(f"### Escena {esc_i} · {esc['nombre']} ({fmt(inicio)}–{fmt(t)} s)\n")
        out.append("| # | Tiempo | Plano | Acción | Diálogo / texto | Sonido |")
        out.append("| --- | --- | --- | --- | --- | --- |")
        out.extend(filas)
        out.append("")
    resumen = f"{n} planos en {fmt(t)} s, {len(data['escenas'])} escenas, {fmt(t / n)} s por plano en promedio."
    print(resumen + "\n")
    print("\n".join(out).rstrip())
    print(resumen, file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
