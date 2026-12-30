"""Arma el guion cinematográfico legible desde tomas.json, los tiempos y la ficha.
python3 tilly/guion/guion_md.py   (correr antes tilly/tiempos/tiempos.py)"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TIEMPOS = AQUI.parent / "tiempos"
FPS = 30
VOZ = [l.strip() for l in (AQUI / "v1.txt").read_text().splitlines()]


def seg(cuadros):
    return f"{cuadros / FPS:.1f}".replace(".", ",")


def sin_marcas(linea):
    while "[" in linea:
        a, b = linea.index("["), linea.index("]")
        linea = linea[:a] + linea[b + 1:]
    return " ".join(linea.split())


escenas = json.loads((AQUI / "tomas.json").read_text())["escenas"]
tomas = {t["id"]: t for t in json.loads((TIEMPOS / "tomas.json").read_text())}
total = max(t["b"] for t in tomas.values())
out = ["# Tilly Smith: guion cinematográfico", "",
       f"Short vertical de {seg(total)} segundos en 3D con Blender, en {len(escenas)} escenas y {len(tomas)} tomas. "
       "La voz es la ya grabada, con tres pausas añadidas para que la imagen respire: "
       "el recorrido por la playa, la llegada de la ola y el abrazo.", "",
       "## La idea visual", "",
       "Contamos la historia con los ojos de Tilly. La cámara casi siempre está a su altura y se acerca a ella cada vez que alguien no le cree.", "",
       "- **La espuma** abre y cierra el video. Aparece en el mar, en el vaso, en la pantalla de la clase y en su cuaderno.",
       "- **La concha** guarda su emoción: la recoge, la aprieta y al final la suelta.",
       "- **El color** cuenta el peligro: turquesa cálido, gris verdoso, azul noche y marfil. El coral es solo de Tilly.",
       "- **El silencio** llega justo antes de la ola.", "",
       (AQUI / "ficha_tilly.md").read_text().strip(), "", "## Escenas y tomas", ""]
for e, voz in zip(escenas, VOZ):
    ini, fin = tomas[e["tomas"][0][0]]["a"], tomas[e["tomas"][-1][0]]["b"]
    out += [f"### {e['n']}. {e['titulo']} ({seg(ini)} a {seg(fin)} s)", "",
            f"*{e['lugar']}.* {e['intencion']}", "",
            f"**Voz:** «{sin_marcas(voz)}»", "",
            f"**Luz:** {e['luz']}", "", f"**Sonido:** {e['sonido']}", "",
            "| Toma | Dura | Plano | Qué vemos | Cámara |", "| --- | --- | --- | --- | --- |"]
    out += [f"| {i} | {seg(tomas[i]['b'] - tomas[i]['a'])} s | {tipo} | {accion} | {camara} |"
            for i, _, tipo, accion, camara in e["tomas"]]
    out.append("")
out += ["## Reglas que no se rompen", "",
        "- El agua sube y no baja. Nunca mostramos el mar retirándose.",
        "- No hay víctimas en pantalla. La playa está vacía cuando llega la ola.",
        "- La película de la clase es una recreación nuestra, no material de archivo.", ""]
(AQUI.parent / "GUION_CINEMATOGRAFICO.md").write_text("\n".join(out))
