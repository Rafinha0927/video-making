"""Boca abierta (1) o cerrada (0) por cuadro, a partir del volumen de una voz.

Uso: python katie/pipeline/bocas.py <voz.mp3> <salida.json>
El umbral es relativo al pico de ese archivo, así una línea dicha en voz baja también abre la boca.
Cada decisión se mantiene `paso` cuadros (la guía pide cambiar la boca cada 3–4 cuadros).
"""
import array
import json
import math
import subprocess
import sys

TASA = 48000


def calcular(ruta_audio, fps=30, paso=3, umbral_db=-18.0):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta_audio, "-f", "s16le", "-ac", "1", "-ar", str(TASA), "-"],
                           check=True, capture_output=True).stdout
    muestras = array.array("h", crudo)
    por_cuadro = TASA // fps
    cuadros = round(len(muestras) / por_cuadro)
    rms = []
    for c in range(cuadros):
        trozo = muestras[c * por_cuadro:(c + 1) * por_cuadro]
        rms.append(math.sqrt(sum(s * s for s in trozo) / len(trozo)) if trozo else 0.0)
    pico = max(rms, default=0.0)
    if pico == 0:
        return [0] * cuadros
    umbral = pico * 10 ** (umbral_db / 20)
    bocas = []
    for inicio in range(0, cuadros, paso):
        bloque = rms[inicio:inicio + paso]
        bocas.extend([1 if max(bloque) >= umbral else 0] * len(bloque))
    return bocas


if __name__ == "__main__":
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(calcular(sys.argv[1]), f)
