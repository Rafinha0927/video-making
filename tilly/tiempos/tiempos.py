"""Cortes, tomas y subtítulos a partir de los tiempos por palabra de la voz (transcripción de ElevenLabs).
python3 tilly/tiempos/tiempos.py [--voz]
Lee palabras.json y ../guion/tomas.json; escribe planos.json, tomas.json y subtitulos.srt.
Con --voz monta además ../voz/voz_v3_montada.mp3: la voz original con las pausas añadidas."""
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FPS = 30
ADELANTO = 3   # el corte cae 3 cuadros antes de la primera palabra, igual que en Armero
COLA = 1.3     # segundos de imagen después de la última palabra
# Segundos sin voz para que la imagen respire: (última palabra antes de la pausa, punto de corte en la voz original, duración).
# El corte cae dentro de un silencio de la grabación; la voz no se recorta ni se estira.
PAUSAS = [(243, 84.55, 2.5), (248, 87.15, 3.5), (327, 113.69, 1.0)]
# (id de la escena, primeras palabras de su párrafo en HISTORIA.md)
PLANOS = [
    ("01_gancho", "en esta"), ("02_tilly", "se llama"), ("03_mar_raro", "esa mañana"),
    ("04_adultos", "los adultos"), ("05_clase", "fue dos"), ("06_padres", "tilly se"),
    ("07_dilema", "su papá"), ("08_le_cree", "le cree"), ("09_vigilante", "el vigilante"),
    ("10_playa_vacia", "la playa"), ("11_ola", "minutos después"), ("12_desde_arriba", "desde arriba"),
    ("13_indico", "ese día"), ("14_sin_muertes", "en la"), ("15_sirenas", "esa mañana"),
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


def monta_voz():
    origen = AQUI.parent / "voz/voz_v3.mp3"
    filtros, partes, ini = [], [], 0
    for n, (_, corte, dura) in enumerate(PAUSAS):
        filtros.append(f"[0:a]atrim={ini}:{corte},asetpts=PTS-STARTPTS,apad=pad_dur={dura}[p{n}]")
        partes.append(f"[p{n}]")
        ini = corte
    filtros.append(f"[0:a]atrim=start={ini},asetpts=PTS-STARTPTS[fin]")
    cadena = ";".join(filtros) + ";" + "".join(partes) + f"[fin]concat=n={len(partes) + 1}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(origen), "-filter_complex", cadena, "-map", "[a]",
                    "-b:a", "192k", str(AQUI.parent / "voz/voz_v3_montada.mp3")], check=True)


palabras = json.loads((AQUI / "palabras.json").read_text())
for i, p in enumerate(palabras):
    suma = sum(d for ultima, _, d in PAUSAS if i > ultima)
    p["s"], p["e"] = round(p["s"] + suma, 3), round(p["e"] + suma, 3)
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

# Tomas: empiezan en una palabra (índice) o un tiempo después de que termina ([índice, segundos]).
tomas = []
for escena, plano in zip(json.loads((AQUI.parent / "guion/tomas.json").read_text())["escenas"], planos):
    inicios = []
    for id_, inicio, *_ in escena["tomas"]:
        if isinstance(inicio, list):
            inicios.append(round((palabras[inicio[0]]["e"] + inicio[1]) * FPS))
        else:
            inicios.append(round(palabras[inicio]["s"] * FPS) - ADELANTO)
    inicios[0] = plano["a"]
    for (id_, *_), a, b in zip(escena["tomas"], inicios, inicios[1:] + [plano["b"]]):
        assert b - a >= 15, f"toma {id_} demasiado corta: {b - a} cuadros"
        tomas.append({"id": id_, "plano": plano["id"], "a": a, "b": b, "seg": round((b - a) / FPS, 2)})
assert all(x["b"] == y["a"] for x, y in zip(tomas, tomas[1:]))
(AQUI / "tomas.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in tomas) + "\n]\n")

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
if "--voz" in sys.argv:
    monta_voz()
for x in tomas:
    print(x["id"], f"{x['a'] / FPS:.1f}–{x['b'] / FPS:.1f}", x["seg"])
