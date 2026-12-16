"""Corta las tomas largas de ElevenLabs en una voz por línea: voces/<id_linea>.mp3 + .json.

Uso: python katie/pipeline/cortar_voces.py katie/episodios/01_bus [voces/fuente/V4_tomas.json]

Cada toma de `V4_tomas.json` es una sola llamada de ElevenLabs con varias líneas separadas por
[pause]/[long pause]. Las marcas de tiempo por palabra que devolvió ElevenLabs dicen dónde cortar:
cada grupo de palabras entre pausas es una línea, en el orden de `lineas`.

- `tasa` (narrador): asetrate=44100*tasa, el tratamiento "3_fuerte" aprobado; los tiempos se dividen por tasa.
- `pitidos`: tramos (en tiempo de la toma) que se tapan con un pitido de 1 kHz.
- `atempo`: {id_linea: factor} acelera esa línea sin cambiar el tono (para que quepa en su plano).
- `filtro: telefono`: pasa banda 300–3400 Hz, para voces que salen de un teléfono.
- Las voces de personajes en pantalla reciben también bocas/<id_linea>.json (bocas.py).
Al final imprime las líneas que no caben en su plano: las voces mandan, el plano se ajusta.
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import bocas  # noqa: E402

SR = 44100
MARGEN_IN, MARGEN_OUT = 0.04, 0.12
DESFASE = 0.1


def _leer(ruta, tasa=1.0):
    filtro = f"asetrate={SR}*{tasa},aresample={SR}" if tasa != 1.0 else f"aresample={SR}"
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-af", filtro, "-ac", "1", "-f", "f32le", "-"],
                           check=True, capture_output=True).stdout
    return np.frombuffer(crudo, dtype=np.float32).copy()


def _escribir(muestras, ruta, telefono=False, atempo=1.0):
    filtros = ([f"atempo={atempo}"] if atempo != 1.0 else []) + \
              (["highpass=f=300,lowpass=f=3400,highpass=f=300,lowpass=f=3400"] if telefono else [])
    af = ["-af", ",".join(filtros)] if filtros else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", *af,
                    "-c:a", "libmp3lame", "-b:a", "192k", ruta], input=muestras.astype(np.float32).tobytes(), check=True)


def _silencio_antes(audio, t, tope, ventana=0.01, umbral=0.02):
    """Primer instante en o antes de t (hasta tope, y como mucho 0,3 s atrás) cuya ventana está en silencio."""
    pico = float(np.abs(audio).max()) or 1.0
    paso = int(ventana * SR)
    s = int(t * SR)
    limite = max(int(tope * SR), s - int(0.3 * SR))
    while s - paso >= limite:
        if np.abs(audio[s - paso:s]).max() < umbral * pico:
            return max(s / SR - 0.03, tope)  # 30 ms de aire antes del ataque
        s -= paso
    return max(limite, 0) / SR


def grupos(palabras):
    """Palabras habladas agrupadas por pausas; las marcas [..] no son palabras."""
    out, actual, en_marca = [], [], False
    for w, a, b in palabras:
        if w.startswith("[") or en_marca:
            en_marca = not w.endswith("]")
            if not en_marca and w.endswith("pause]"):
                if actual:
                    out.append(actual)
                actual = []
            continue
        actual.append([w, a, b])
    if actual:
        out.append(actual)
    return out


def procesar(dir_ep, ruta_tomas):
    meta = json.load(open(ruta_tomas, encoding="utf-8"))
    planos = json.load(open(os.path.join(dir_ep, "planos.json"), encoding="utf-8"))["planos"]
    linea_plano = {l["id"]: (p, l) for p in planos for l in p["lineas"]}
    dir_voces = os.path.join(dir_ep, "voces")
    os.makedirs(os.path.join(dir_ep, "bocas"), exist_ok=True)
    informe = []
    for t in meta["tomas"]:
        tasa = t.get("tasa", 1.0)
        audio = _leer(os.path.join(dir_voces, "fuente", t["archivo"]), tasa)
        gs = grupos(t["palabras"])
        if len(gs) != len(t["lineas"]):
            raise SystemExit(f"{t['archivo']}: {len(gs)} grupos para {len(t['lineas'])} líneas")
        for i, (lid, g) in enumerate(zip(t["lineas"], gs)):
            # Las marcas de ElevenLabs a veces llegan tarde al inicio: retrocede hasta un punto en silencio,
            # sin pasar del final de la línea anterior.
            tope = (gs[i - 1][-1][2] / tasa + 0.02) if i else 0.0
            ini = _silencio_antes(audio, max(tope, g[0][1] / tasa - MARGEN_IN), tope)
            fin = g[-1][2] / tasa + MARGEN_OUT
            if i + 1 < len(gs):
                fin = min(fin, (g[-1][2] + gs[i + 1][0][1]) / 2 / tasa)
            fin = min(fin, len(audio) / SR)
            trozo = audio[int(ini * SR):int(fin * SR)].copy()
            for a, b in t.get("pitidos", {}).get(lid, []):
                s0 = max(0, int((a / tasa - ini) * SR)); s1 = min(len(trozo), int((b / tasa - ini) * SR))
                tt = np.arange(s1 - s0) / SR
                pit = 0.35 * np.sin(2 * np.pi * 1000 * tt)
                r = min(len(pit) // 2, int(0.005 * SR))
                if r:
                    pit[:r] *= np.linspace(0, 1, r); pit[-r:] *= np.linspace(1, 0, r)
                trozo[s0:s1] = pit
            n = min(len(trozo), int(0.01 * SR))
            trozo[:n] *= np.linspace(0, 1, n)
            trozo[-n:] *= np.linspace(1, 0, n)
            mp3 = os.path.join(dir_voces, f"{lid}.mp3")
            at = t.get("atempo", {}).get(lid, 1.0)
            _escribir(trozo, mp3, t.get("filtro") == "telefono", at)
            dur = round(len(trozo) / SR / at, 3)
            plano, linea = linea_plano[lid]
            dur_plano = round(plano["t1"] - plano["t0"], 3)
            palabras = [[w, round((a / tasa - ini) / at, 3), round((b / tasa - ini) / at, 3)] for w, a, b in g]
            desfase = round(min(DESFASE, max(0.0, dur_plano - palabras[-1][2] - 0.03)), 3)
            prov = {"fecha": meta["fecha"], "modelo": meta["modelo"],
                    "fuente": "ElevenLabs creative_generate_speech (MCP del plugin)",
                    "voz": t["voz"], "voice_id": t["voice_id"], "flow_id": meta["flow_id"],
                    "generation_id": t["generation_id"], "creditos_toma": t["creditos"],
                    "toma": f"voces/fuente/{t['archivo']} ({len(t['lineas'])} líneas en una sola llamada)",
                    "proceso": ("asetrate=44100*1.35 (3_fuerte) y " if tasa != 1.0 else "")
                               + "corte por marcas de tiempo"
                               + (f" + atempo {at}" if at != 1.0 else "")
                               + (" + pitido 1 kHz" if lid in t.get("pitidos", {}) else "")
                               + (" + filtro teléfono 300–3400 Hz" if t.get("filtro") == "telefono" else ""),
                    "linea": lid, "texto": linea["texto_voz"], "desfase_s": desfase, "duracion_s": dur,
                    "palabras": palabras}
            with open(mp3[:-4] + ".json", "w", encoding="utf-8") as f:
                json.dump(prov, f, ensure_ascii=False, indent=1)
            if linea["personaje"] != "NARRADOR":
                with open(os.path.join(dir_ep, "bocas", f"{lid}.json"), "w", encoding="utf-8") as f:
                    json.dump(bocas.calcular(mp3), f)
            sobra = round(desfase + palabras[-1][2] - dur_plano, 3)  # cuenta el habla, no la cola de silencio
            if sobra > 0:
                informe.append(f"{lid} ({linea['personaje']}): voz {dur:.2f} s, plano {plano['id']} {dur_plano:.2f} s, sobra {sobra:.2f} s")
            print(f"{lid:10s} {dur:5.2f} s / plano {dur_plano:4.2f} s  {linea['texto_voz']}")
    print("\nNo caben en su plano:" if informe else "\nTodas las voces caben en su plano.")
    for r in informe:
        print("  " + r)
    return informe


if __name__ == "__main__":
    d = sys.argv[1]
    procesar(d, sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, "voces", "fuente", "V4_tomas.json"))
