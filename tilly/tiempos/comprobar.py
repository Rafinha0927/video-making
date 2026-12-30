"""Comprueba planos.json, tomas.json, subtitulos.srt y las pausas de tiempos.py.
python3 tilly/tiempos/comprobar.py"""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FPS = 30


def falla(msg):
    sys.exit("FALLA: " + msg)


fuente = (AQUI / "tiempos.py").read_text()
const = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(fuente).body
         if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("PAUSAS", "COLA")}
voz = AQUI.parent / "voz/voz_v3.mp3"
if "voz_v3" not in fuente:
    falla("tiempos.py no usa voz_v3.mp3")

palabras = json.loads((AQUI / "palabras.json").read_text())
planos = json.loads((AQUI / "planos.json").read_text())
tomas = json.loads((AQUI / "tomas.json").read_text())

for nombre, lista in (("planos", planos), ("tomas", tomas)):
    if lista[0]["a"] != 0:
        falla(f"{nombre} no empieza en 0")
    for x, y in zip(lista, lista[1:]):
        if x["b"] != y["a"]:
            falla(f"{nombre}: hueco o cruce entre {x['id']} y {y['id']}")
for t in tomas:
    if t["b"] - t["a"] < 15:
        falla(f"toma {t['id']} de {t['b'] - t['a']} cuadros (mínimo 15)")

pausa_total = sum(d for _, _, d in const["PAUSAS"])
fin = round((palabras[-1]["e"] + pausa_total + const["COLA"]) * FPS)
if planos[-1]["b"] != fin or tomas[-1]["b"] != fin:
    falla(f"el video termina en {planos[-1]['b']}, se esperaba {fin}")

for bloque in (AQUI / "subtitulos.srt").read_text().strip().split("\n\n"):
    texto = " ".join(bloque.split("\n")[2:])
    if not 1 <= len(texto.split()) <= 4:
        falla(f"subtítulo de {len(texto.split())} palabras: «{texto}»")

guion = re.sub(r"\[[^\]]*\]", "", (AQUI.parent / "guion/v3.txt").read_text()).split()
if abs(len(palabras) - len(guion)) > 0.03 * len(guion):
    falla(f"transcripción con {len(palabras)} palabras, guion con {len(guion)}")

log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(voz), "-af", "silencedetect=noise=-40dB:d=0.25",
                      "-f", "null", "-"], capture_output=True, text=True).stderr
inicios = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
finales = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
silencios = list(zip(inicios, finales))
for _, corte, _ in const["PAUSAS"]:
    if not any(a <= corte <= b for a, b in silencios):
        falla(f"la pausa en {corte} s no cae en un silencio de 0,25 s o más")

# El índice de cada pausa es la última palabra antes del corte (si no, subtítulos y audio se desfasan).
for indice, corte, _ in const["PAUSAS"]:
    if not palabras[indice]["s"] < corte < palabras[indice + 1]["s"]:
        falla(f"la pausa en {corte} s no cae entre las palabras {indice} y {indice + 1}")

# Subtítulos en orden, sin solaparse y dentro del video.
def seg(t):
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)

anterior = 0
for bloque in (AQUI / "subtitulos.srt").read_text().strip().split("\n\n"):
    a, b = (seg(x.strip()) for x in bloque.split("\n")[1].split("-->"))
    if not anterior <= a < b <= fin / FPS:
        falla(f"subtítulo fuera de orden, solapado o fuera del video: {bloque.split(chr(10))[1]}")
    anterior = b

# Cada escena empieza en su párrafo de HISTORIA.md.
historia = (AQUI.parent / "HISTORIA.md").read_text().split("---")[1]
parrafos = [p for p in historia.strip().split("\n\n") if not p.startswith("*(")]
if len(parrafos) != len(planos):
    falla(f"{len(parrafos)} párrafos en HISTORIA.md y {len(planos)} escenas")
limpia = lambda t: re.sub(r"[^\wáéíóúñü]", "", t.lower())
desplazadas = []
for i, p in enumerate(palabras):
    desplazadas.append(p["s"] + sum(d for ultima, _, d in const["PAUSAS"] if i > ultima))
for plano, parrafo in zip(planos, parrafos):
    primera = limpia(parrafo.split()[0])
    k = min(range(len(palabras)), key=lambda i: abs(desplazadas[i] * FPS - 3 - plano["a"]))
    if plano["a"] and limpia(palabras[k]["w"]) != primera:
        falla(f"la escena {plano['id']} empieza en «{palabras[k]['w']}», su párrafo en «{primera}»")

# La voz montada existe y dura lo de la original más las pausas.
montada = AQUI.parent / "voz/voz_v3_montada.mp3"
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                               "-of", "csv=p=0", str(f)]))
if not montada.exists() or abs(dur(montada) - dur(voz) - pausa_total) > 0.1:
    falla("voz_v3_montada.mp3 falta o no dura la original más las pausas")

print(f"OK: {len(planos)} escenas, {len(tomas)} tomas, {fin / FPS:.1f} s")
