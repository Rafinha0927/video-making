"""Versión en inglés de Armero v4: misma imagen y efectos, voz en inglés alineada plano a plano.

    python3 work/version_en.py --voz voice/voz_v4_en.mp3 [--out out/Armero-v4-final-EN.mp4]

Necesita out/corte_v4_tmp/mudo.mp4 (el video sin subtítulos que deja work/final_v4.py).
Cada bloque de la voz en inglés se coloca para que su primera palabra caiga donde caía la
del español en ese plano (tiempos de Scribe). En el 09, "out" cae en el apagón (43,60 s).
Por defecto saca solo la pista (voz + efectos, 70 s) para subirla como audio extra en YouTube;
con --con-video monta además el MP4 con subtítulos en inglés.
"""
import argparse, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
# (inicio en la voz inglesa, fin, segundo del video donde empieza)
BLOQUES = [
    (0.00, 6.25, 0.073),    # 01 A volcano...
    (6.30, 14.20, 6.987),   # 02 Armero, three...
    (14.20, 18.25, 15.00),  # 03 The radio keeps saying
    (18.43, 21.40, 19.033), # 04 His dad laughs
    (21.46, 26.75, 22.092), # 05 Nine-oh-nine
    (26.82, 33.70, 28.292), # 06 Up there, fire meets ice
    (33.70, 38.13, 36.18),  # 07 In the canyon
    (38.13, 39.85, 41.161), # 08 And it heads straight for Armero
    (40.15, 43.15, 42.87),  # 09 The power goes out ("out" en 43,60)
    (43.22, 47.45, 45.88),  # 10 Just after eleven
    (47.48, 51.10, 50.36),  # 11 Andrés doesn't ask
    (51.15, 54.20, 54.23),  # 12 Behind them
    (54.25, 59.00, 57.397), # 13 By dawn
    (59.05, 64.30, 62.746), # 14 The map that warned them
]
# subtítulos: (desde, hasta) en la voz inglesa, texto
SUBS = [
    (0.07, 1.76, "A volcano 30 miles away"), (1.84, 3.76, "wiped out an entire town."),
    (4.15, 5.96, "And a map had already warned them."),
    (6.37, 8.24, "Armero, 3:00 PM."), (8.64, 9.60, "Ash is falling."),
    (10.00, 11.60, "Andrés, 16,"), (11.72, 13.76, "brushes it off his sister Sofía's notebook."),
    (14.24, 15.44, "The radio keeps saying:"), (16.04, 17.84, "“Stay calm, stay in your homes.”"),
    (18.46, 19.28, "His dad laughs:"), (19.52, 20.88, "“It's just ash, son.”"),
    (21.49, 22.48, "9:09 PM."), (22.80, 24.24, "The Ruiz erupts."),
    (24.56, 26.24, "Nobody hears it: it's raining."),
    (26.85, 28.72, "Up there, fire meets ice."), (29.04, 30.16, "The glacier melts."),
    (30.40, 33.36, "The water drags ash, rocks, whole trees."),
    (33.76, 36.40, "In the canyon, the wave reaches 30 meters:"), (36.48, 37.88, "a ten-story building."),
    (38.15, 39.76, "And it heads straight for Armero."),
    (40.16, 41.32, "The power goes out."), (41.59, 42.88, "The radio goes silent."),
    (43.28, 44.44, "Just after 11."), (44.64, 45.36, "A roar."),
    (45.76, 47.04, "The neighbors think it's the river."),
    (47.52, 48.56, "Andrés doesn't ask."), (48.80, 50.88, "He grabs Sofía and runs for the hill."),
    (51.20, 53.92, "Behind them, the mud rises to the rooftops."),
    (54.29, 56.00, "By dawn, Armero was gone."), (56.48, 58.72, "More than 20,000 people died."),
    (59.10, 60.32, "The map that warned them"), (60.40, 61.79, "had been published weeks before."),
    (63.38, 64.16, "Nobody listened."),
]


def destino(t):
    for a, b, d in BLOQUES:
        if a - 0.01 <= t <= b + 0.01:
            return d + (t - a)
    raise ValueError(t)


def tc(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


ap = argparse.ArgumentParser()
ap.add_argument("--voz", default=str(R / "voice/voz_v4_en.mp3"))
ap.add_argument("--out", default=str(R / "out/Armero-v4-final-EN.mp4"))
ap.add_argument("--pista", default=str(R / "out/Armero-v4-audio-EN.m4a"))
ap.add_argument("--con-video", action="store_true", help="además monta un MP4 en inglés (necesita mudo.mp4)")
a = ap.parse_args()
TMP = R / "out/corte_v4_tmp"
TMP.mkdir(parents=True, exist_ok=True)

# 1. voz alineada de 70 s, al mismo nivel que la española (-24 LUFS)
fil = []
for i, (s, e, d) in enumerate(BLOQUES):
    ms = int(round(d * 1000))
    fil.append(f"[0]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
               f"afade=t=out:st={max(0, e - s - 0.04):.3f}:d=0.04,adelay={ms}|{ms}[b{i}]")
fil.append("".join(f"[b{i}]" for i in range(len(BLOQUES))) +
           f"amix=inputs={len(BLOQUES)}:normalize=0,apad,atrim=0:70,loudnorm=I=-24:TP=-3[v]")
voz = TMP / "voz_en_70s.wav"
subprocess.run(["ffmpeg", "-y", "-i", a.voz, "-filter_complex", ";".join(fil), "-map", "[v]",
                "-ar", "48000", "-ac", "2", str(voz)], check=True, capture_output=True)

# 2. subtítulos en inglés con los mismos cortes
srt = R / "work/subtitulos_v4_en.srt"
srt.write_text("\n".join(f"{i}\n{tc(destino(s))} --> {tc(destino(e))}\n{t}\n"
                         for i, (s, e, t) in enumerate(SUBS, 1)), encoding="utf-8")

# 3. misma mezcla de efectos, solo cambia la voz
subprocess.run(["python3", str(R / "work/mezcla_v4.py"), "--voz", str(voz), "--srt", str(srt),
                "--out", a.out, "--pista", a.pista] + ([] if a.con_video else ["--sin-video"]), check=True)
