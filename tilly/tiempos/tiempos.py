"""Cortes y subtítulos a partir de los tiempos por palabra de la voz (transcripción de ElevenLabs).
python3 tilly/tiempos/tiempos.py   (lee tilly/tiempos/palabras.json, escribe planos.json y subtitulos.srt)"""
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FPS = 30
ADELANTO = 3   # el corte cae 3 cuadros antes de la primera palabra, igual que en Armero
COLA = 1.3     # segundos de imagen después de la última palabra
# (id del plano, primeras palabras de su frase)
PLANOS = [
    ("01_espuma", "una niña"), ("02_playa", "veintiséis de|26 de"), ("03_agua_sube", "pero el"),
    ("04_cerveza", "encima flota"), ("05_adultos", "los adultos"), ("06_clase", "dos semanas"),
    ("07_avisa", "tilly avisa"), ("08_insiste", "ella insiste"), ("09_vigilante", "su papá"),
    ("10_evacuan", "vacían la"), ("11_ola", "minutos después"), ("12_indico", "ese día"),
    ("13_balcon", "en la"), ("14_sirenas", "esa mañana"),
]


def limpia(t):
    return re.sub(r"[^\wáéíóúñü]", "", t.lower())


def busca(palabras, frases, desde):
    for i in range(desde, len(palabras) - 1):
        par = limpia(palabras[i]["w"]) + " " + limpia(palabras[i + 1]["w"])
        if par in frases.split("|"):
            return i
    raise SystemExit(f"No encuentro «{frases}» después de la palabra {desde}")


def hms(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


DEBILES = set("de del que la las los el un una su sus a al y en lo ni no se ha con pero sobre más".split())


def grupos(palabras):
    """De una a cuatro palabras, sin cruzar la puntuación ni dejar un artículo o preposición al final."""
    frase = []
    for p in palabras:
        frase.append(p)
        if re.search(r"[.,:;!?]$", p["w"]):
            yield from parte(frase)
            frase = []
    if frase:
        yield from parte(frase)


def parte(frase):
    mejor = {0: (0, [])}
    for fin in range(1, len(frase) + 1):
        opciones = []
        for ini in range(max(0, fin - 4), fin):
            costo = {1: 4, 2: 1, 3: 0, 4: 1}[fin - ini]
            if fin < len(frase) and limpia(frase[fin - 1]["w"]) in DEBILES:
                costo += 6
            opciones.append((mejor[ini][0] + costo, mejor[ini][1] + [frase[ini:fin]]))
        mejor[fin] = min(opciones, key=lambda o: o[0])
    return mejor[len(frase)][1]


palabras = json.loads((AQUI / "palabras.json").read_text())
indices, i = [], 0
for _, frase in PLANOS:
    i = busca(palabras, frase, i)
    indices.append(i)
    i += 1
cortes = [0] + [round(palabras[i]["s"] * FPS) - ADELANTO for i in indices[1:]]
cortes.append(round((palabras[-1]["e"] + COLA) * FPS))
planos = [{"id": id_, "a": a, "b": b, "seg": round((b - a) / FPS, 2)}
          for (id_, _), a, b in zip(PLANOS, cortes, cortes[1:])]
assert all(p["b"] > p["a"] for p in planos)
(AQUI / "planos.json").write_text(json.dumps(planos, ensure_ascii=False, indent=1) + "\n")

subs = []
for a, b in zip(indices, indices[1:] + [len(palabras)]):
    subs += grupos(palabras[a:b])
salida = []
for n, g in enumerate(subs):
    fin = g[-1]["e"] + 0.12
    if n + 1 < len(subs):
        fin = min(fin, subs[n + 1][0]["s"])
    salida.append(f"{n + 1}\n{hms(g[0]['s'])} --> {hms(fin)}\n{' '.join(p['w'] for p in g)}\n")
(AQUI / "subtitulos.srt").write_text("\n".join(salida))
for p in planos:
    print(p["id"], f"{p['a'] / FPS:.1f}–{p['b'] / FPS:.1f}", p["b"] - p["a"])
